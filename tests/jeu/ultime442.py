"""Phase 442 (docs/dc/574) : les bancs à deux consoles, en Ultimate.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/ultime442.py BANC IMAGE.gdi NOM [options du banc] [--diff 3] [--sans-butin]

BANC : gol365, barba366, gryphon367, olga368 ou butin438, sans les modifier. Ajouts :
- la partie de l'épisode 2 est créée en Ultimate ; la difficulté est relue dans le jeu des deux consoles ;
- la sonde de charge343 suit les deux tas de chaque console (lignes CREUX, et le plus bas à la fin) ; un refus est une faute ;
- boss : chaque monstre lâche toujours quelque chose et chaque rare est au plus probable (tables en mémoire). Après la victoire, les objets au sol
  sont comparés chez A, chez B et au serveur, puis A et B les ramassent chacun à leur tour, et les sacs sont comparés."""
import difflib
import json
import pathlib
import struct
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import butin438 as B  # noqa: E402
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import ep2_enligne  # noqa: E402
import multi  # noqa: E402
import visite  # noqa: E402

SONDE, ETAT, JOURNAL, FIN = 0x8C003000, 0x8C003800, 0x8C003900, 0x8C003D10       # mémoire basse libre
ALLOC, ALLOC_N, SYMALLOC, TABLE = 0x8C122AC8, 0x44, 0x8C379C6A, 0x8C379CC4          # voir charge343.py
CONSOLES, BAS, BILAN = [], {}, dict(refus=0, butin=[], difficulte=[], morts=[])
DFP, PV_MAX, REPIT = 3000, 0x198, 0x5C8
_boutons = ep2_enligne.boutons


# --- Ultimate ---------------------------------------------------------------------------------------------------------------------------

def boutons(p, *t):
    """Dernier menu avant la création : « DOWN, A » choisit Hard ; une ligne de plus par difficulté."""
    if t == ("DOWN", "A") and not getattr(p, "difficulte_choisie", False):
        p.difficulte_choisie = True
        t = ("DOWN",) * DIFF + ("A",)
    _boutons(p, *t)


# --- Mémoire ----------------------------------------------------------------------------------------------------------------------------

def ecrire(p, a, b):
    b += bytes(-len(b) % 4)
    p.lua("local m=flycast.memory " + " ".join(f"m.write32({a + k},{struct.unpack_from('<I', b, k)[0]})" for k in range(0, len(b), 4)))


def zero(p):
    ecrire(p, ETAT, struct.pack("<8I", 0, 0, 0, 0, 0xFFFFFFFF, 0xFFFFFFFF, 0, 0) * 2 + bytes(0x40))


def sonder(p):
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "c.s").write_text((ICI / "charge343.s").read_text().replace("0x8DF41000", hex(ETAT)).replace("0x8DF41100", hex(JOURNAL)))
        subprocess.run(["sh-elf-as", "--isa=sh4", "-little", "-o", d / "c.o", d / "c.s"], check=True)
        subprocess.run(["sh-elf-objcopy", "-O", "binary", "-j", ".text", d / "c.o", d / "c.bin"], check=True)
        nm = subprocess.run(["sh-elf-nm", d / "c.o"], check=True, capture_output=True, text=True).stdout
        sym = {x.split()[2]: int(x.split()[0], 16) for x in nm.splitlines()}
        code = (d / "c.bin").read_bytes()[:sym["copie"]]
    avant = p.lire(ALLOC, ALLOC_N)
    if struct.unpack_from("<H", avant)[0] != 0x5142:
        raise B.Panne("THeap_heap_alloc : code inattendu")
    b = code.ljust(sym["copie"], b"\0") + avant
    assert len(b) < ETAT - SONDE
    ecrire(p, SONDE, b)
    ecrire(p, JOURNAL, bytes(FIN - JOURNAL))
    zero(p)
    ecrire(p, ALLOC, struct.pack("<4HI", 0xD001, 0x402B, 9, 9, SONDE + sym["ob"]))
    t = p.r32(p.r32(TABLE))
    if p.r32(t) != SYMALLOC:
        raise B.Panne(f"table de syMalloc : {p.r32(t):08X}")
    p.w32(t, SONDE + sym["sy"])


def creux(p, quoi):
    q = "AB"[CONSOLES.index(p)]
    w = struct.unpack("<17I", p.lire(ETAT, 68))
    zero(p)
    BILAN["refus"] += w[0] + w[8]
    if w[3]:
        tas, bloc = w[4] * 32, w[5] * 32
        x = BAS.setdefault(q, [1 << 30, 1 << 30, "", ""])
        if tas < x[0]:
            x[0], x[2] = tas, quoi
        if bloc < x[1]:
            x[1], x[3] = bloc, quoi
        if w[0] or w[8] or tas < 200 << 10:
            print("CREUX", q, quoi, dict(refus=w[0], refus_objets=w[8], tas=tas, bloc=bloc), flush=True)


def ecrire_pv(p):
    """Olga Flow : le joueur est gardé intouchable (doc 574 §3 : l'onde de sabre tue en une fraction de seconde). PV au plus : le banc ne soigne pas entre deux tranches, et les rafales d'Ultimate (350 par coup) vident les 3 398 PV du niveau 200."""
    j, o = enligne.moi(p), sys.modules.get("olga368")
    repit = ""
    if o:                                                          # intouchable : non visable aussi, et l'âme entre les deux formes doit le toucher
        combat = o.dragons(p).get(0, (0,))[0] in (2, 6)
        repit = f" flycast.memory.write32({j + REPIT}, {3000 if combat else 0})"
    p.lua(f"flycast.memory.write16({j + PV_MAX}, 30000)" + repit)


# --- Butin du boss ------------------------------------------------------------------------------------------------------------------------

def butin():
    """Objets au sol après la victoire : mêmes chez A, B et au serveur ; puis chacun en ramasse un sur deux."""
    a, b = CONSOLES[0], CONSOLES[1]
    if any(p.p.poll() is not None or p.r32(enligne.ETAGE) != a.r32(enligne.ETAGE) for p in (a, b)):
        print("BUTIN pas comparé : les deux joueurs ne sont pas dans l'arène", flush=True)
        return
    for p in (a, b):
        B.L.installer(p)
        p.images(300)                                              # l'objet du boss naît à la fin de sa mort
    with ThreadPoolExecutor(2) as t:
        k = B.Banc(a, b, t)
        k.a_deux = True
        k.accord("butin du boss")
        n = [(x, c) for _o, x, c in B.au_sol(a)]
        print("BUTIN", [(hex(x), c) for x, c in n], flush=True)
        pris = []
        for i, (x, c) in enumerate(n):
            pris.append(B.prendre((a, b)[i % 2], x, 5))
        k.accord("butin ramassé", avec_sacs=True)
        BILAN["butin"].append(dict(objets=[c for _x, c in n], pris=pris, ecarts=[x["ecarts"] for x in k.r if x["ecarts"]]))
        print("BUTIN pris", pris, flush=True)


def juger_large(G, strict):
    """Le jugement du banc, puis, s'il échoue, le même sans les actions brèves des deux côtés, pour le boss seul. Le banc ne pardonne une action
    brève que devant une action commune ; un arrivant qui en voit une de plus que A y échoue. Les autres fiches vues d'un seul côté sont écrites."""
    def juger(cas, r, sa, sb):
        c = strict(cas, r, sa, sb)
        if c[1] is None or cas not in ("ensemble", "tard", "rejoint"):
            return c
        u, v = ([x for x in s if x[1] == 0 and x[3] not in G.HORS] for s in (sa, sb))
        cle = [[tuple(x[2:4]) for x in s] for s in (u, v)]
        communes, faute, loin = 0, None, 0
        for op, i, i2, k, k2 in difflib.SequenceMatcher(None, *cle, False).get_opcodes():
            if op == "equal":
                communes += i2 - i
                loin = max([loin] + [abs(x[5] - y[5]) + abs(x[6] - y[6]) for x, y in zip(u[i:i2], v[k:k2])])
            elif not (cas != "ensemble" and communes == 0 and k == k2):      # avant l'arrivée de B, A joue seul
                longues = [x for s, m, m2 in ((u, i, i2), (v, k, k2)) for x in s[m:m2] if m2 == len(s) or s[m2][0] - s[m][0] > G.BREF]
                faute = faute or longues[:3] or None
        n = {i: [sum(x[1] == i for x in s) for s in (sa, sb)] for i in {x[1] for x in sa + sb} - {0}}
        print("JUGE LARGE", communes, "faute", faute, "premier jugement", str(c[1])[:200], "autres fiches", {i: x for i, x in n.items() if x[0] != x[1]} if cas == "ensemble" else "")
        if communes and not faute:
            return communes, None, round(loin, 1), None, []
        return c
    return juger


def installer(boss, avec_butin):
    enligne.HARD = multi.HARD = DIFF
    ep2_enligne.boutons = boutons
    prep = (D if boss else B).preparer

    def preparer(p, *a, **k):
        prep(p, *a, **k)
        CONSOLES.append(p)
        CONSOLES.sort(key=lambda x: str(x.d))                      # A, puis B
        sonder(p)
    (D if boss else B).preparer = preparer
    niveau = D.C.niveau

    def fiche(f, n, **k):
        niveau(f, n, **dict(k, dfp=DFP))                              # la fiche des bancs (500) est faite pour le Hard
        print("BOURSE", struct.unpack_from("<I", f, D.C.F.STATS + 0x20)[0], "-> 5000", flush=True)
        D.C.meseta(f, 5000)                                        # les bancs des boss gardent la bourse de la carte mémoire
    D.C.niveau = fiche
    aller = enligne.aller

    def aller_mesure(p, e, n=240):
        creux(p, f"avant l'étage {e}")
        r = aller(p, e, n)
        creux(p, f"chargement de l'étage {e}")
        d = p.r32(visite.DIFF)
        if ("AB"[CONSOLES.index(p)], d) not in BILAN["difficulte"]:
            BILAN["difficulte"].append(("AB"[CONSOLES.index(p)], d))
        return r
    enligne.aller = aller_mesure
    rejoindre = multi.rejoindre

    def rejoindre_mesure(p):
        rejoindre(p)                                               # A joue peut-être dans un autre fil : ne pas lui parler d'ici
        creux(p, "arrivée dans la partie")
    multi.rejoindre = rejoindre_mesure
    photo = B.Partie.photo

    def photo_butin(p, nom, *a, **k):
        r = photo(p, nom, *a, **k)
        if p in CONSOLES:
            creux(p, f"jusqu'à la photo {nom}")
        if boss and nom == "fin" and avec_butin and not BILAN["butin"] and len(CONSOLES) == 2:
            butin()
        return r
    B.Partie.photo = photo_butin


def main():
    global DIFF
    v = sys.argv[1:]
    DIFF, avec_butin = 3, "--sans-butin" not in v
    if "--diff" in v:
        i = v.index("--diff")
        DIFF = int(v[i + 1])
        del v[i:i + 2]
    v = [x for x in v if x != "--sans-butin"]
    nom, boss = v[0], v[0] != "butin438"
    installer(boss, avec_butin)
    module = __import__(nom)
    if boss:
        import gol365 as G
        tranche, forces = G.tranche, set()

        def tranche_mesuree(p, *a, **k):
            if p in CONSOLES and avec_butin and p not in forces and p.r32(enligne.ETAGE) == G.ARENE:
                forces.add(p)
                B.forcer_rares(p)
            if p in CONSOLES and enligne.moi(p) and "meurt" not in sys.argv:
                ecrire_pv(p)
            r = tranche(p, *a, **k)
            if p in CONSOLES:
                creux(p, "combat")
                j = enligne.moi(p)
                if j and p.r32(j + D.DRAPEAUX) & D.MORT and "meurt" not in sys.argv:
                    BILAN["morts"].append("AB"[CONSOLES.index(p)])
                    print("JOUEUR MORT", BILAN["morts"][-1], "derniers pas", r[-3:],
                          p.lua("return GOL and GOL.j and table.concat(GOL.j, ' | ') or ''"), flush=True)
                    if len(BILAN["morts"]) > 6:
                        raise B.Panne("joueurs morts : la fiche d'essai ne tient pas")
            return r
        G.tranche, G.juger = tranche_mesuree, juger_large(G, G.juger)
        for m in (module, G, sys.modules.get("barba366")):       # noms déjà importés par les bancs
            if m and hasattr(m, "creer_ep2"):
                m.creer_ep2 = ep2_enligne.creer_ep2
    sys.argv = [nom, *v[1:]]
    if nom == "olga368" and "--forme" in sys.argv:
        i = sys.argv.index("--forme")
        module.FORME[0] = int(sys.argv[i + 1])
        del sys.argv[i:i + 2]
    if "meurt" in sys.argv and nom != "gol365":
        prep = D.preparer

        def preparer(p, *a, **k):
            prep(p, *a, **k)
            if p.d.name.endswith("-a"):
                sys.modules["barba366"].SCENE["demande"] = p
        D.preparer = preparer
    faute = (G if boss else module).main()
    ok = {q: x[0] >= 64 << 10 and x[1] >= 32 << 10 for q, x in BAS.items()}
    print("DIFFICULTÉ", BILAN["difficulte"], "MÉMOIRE", BAS, "refus", BILAN["refus"], "MORTS", BILAN["morts"], "BUTIN", json.dumps(BILAN["butin"], ensure_ascii=False)[:600])
    faute = faute or BILAN["refus"] or not all(ok.values()) or {d for _q, d in BILAN["difficulte"]} != {DIFF} or any(x["ecarts"] for x in BILAN["butin"])
    print("ULTIME RÉUSSI" if not faute else "ULTIME RATÉ")
    return bool(faute)


if __name__ == "__main__":
    sys.exit(main())
