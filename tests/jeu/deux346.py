"""Phase 346 (docs/dc/545) : deux consoles dans la même partie ont-elles les mêmes monstres ?

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/deux346.py IMAGE.gdi NOM [--etages 1] [--ecrans 156,157] [--coeurs 4-5,6-7] [--temoin]

Deux Flycast, un newserv local isolé, partie d'épisode 1 en Hard. A joue d'abord seul, puis B arrive (6x6B à 6x6E), puis chacun
frappe à son tour, puis B passe par la ville pendant que A continue. Les coups sont ceux du jeu : PV des monstres jamais écrits.
B est faible exprès : ses monstres restent blessés, on compare donc aussi les dégâts.
Après chaque pas, relevé des deux consoles (une seule image du jeu chacune) et comparaison, répétée tant que les messages circulent.
--temoin : fausse à la main un état chez B ; la comparaison doit le voir."""
import argparse
import json
import pathlib
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import campagne as C  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import scenes  # noqa: E402
import visite  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from echange427 import MOV2A, VERSION, objet  # noqa: E402
from enligne import ENTITES, NB_ENTITES, POS  # noqa: E402
from pilote import BOUTONS, Panne, Partie  # noqa: E402
from tour416 import taches  # noqa: E402
from version import journal  # noqa: E402

GRAINE, INTERRUPTEURS, VARIANTES, ACTIF = 0x8C428B00, 0x8C473540, 0x8C4F23C0, 0x8C527F44
ENNEMIS, FICHES, ETATS_O, ETATS_E, NB_O, NB_E = 0x8C47F754, 0x8C47F7A0, 0x8C47F80C, 0x8C47F810, 0x8C47F814, 0x8C47F818
ID, SALLE_J, DRAPEAUX, PV, ANGLE, MORT = 0x20, 0x32, 0x34, 0x330, 0x64, 0x800
ETATS = 18


def releve(p):
    """Tout l'état partagé, lu entre deux images : il ne peut pas changer pendant la lecture."""
    v = p.lua(f"""local m = flycast.memory
      local function bloc(a, n) local t = {{}} for i = 0, n - 1 do t[#t + 1] = string.format("%08x", m.read32(a + 4 * i) & 0xFFFFFFFF) end
        return table.concat(t) end
      local ne, no = m.read32({NB_E}), m.read32({NB_O})
      local nf = 0 for i = 0, {ETATS - 1} do nf = nf + m.read32({FICHES} + 4 * i) end
      local ids = {{}} for i = 0, nf - 1 do ids[#ids + 1] = string.format("%08x%08x", m.read32(m.read32({ENNEMIS}) + 72 * i) & 0xFFFF,
        m.read32(m.read32({ENNEMIS}) + 72 * i + 8) >> 16 & 0xFFFF) end
      local vif = {{}}
      for i = 0, math.min(m.read32({NB_ENTITES}), 396) - 1 do
        local o = m.read32({ENTITES} + 4 * i)
        if o >= 0x8C010000 and o < 0x8D000000 and o % 4 == 0 then
          local id = m.read16(o + {ID})
          if id >= 0x1000 and id < 0x4000 then
            local t = {{}} for _, k in ipairs({{0, 4, 8}}) do t[#t + 1] = string.format("%08x", m.read32(o + {POS} + k) & 0xFFFFFFFF) end
            vif[#vif + 1] = string.format("%x %x %x %x %x %x ", o, id, m.read16(o + 0x2C), m.read32(o + 0x18) & 0xFFFFFFFF, m.read16(o + {PV}), m.read32(o + {DRAPEAUX}) & 0xFFFFFFFF)
              .. table.concat(t, " ")
          end
        end
      end
      return table.concat({{bloc({GRAINE}, 1), bloc({visite.ETAGE}, 1), bloc({FICHES}, {ETATS}), table.concat(ids), bloc(m.read32({ETATS_E}), 3 * ne),
        bloc(m.read32({ETATS_O}), no), bloc({INTERRUPTEURS}, 144), table.concat(vif, ";"), bloc({VARIANTES}, 36) .. bloc({ACTIF}, 1)}}, "|")""")
    mots = lambda s: [int(s[i:i + 8], 16) for i in range(0, len(s), 8)]
    g, etage, nf, ids, ee, eo, sw, vif, var = v.split("|")
    e = mots(ee)
    r = dict(graine=mots(g)[0], etage=mots(etage)[0], fiches=mots(nf), ids=mots(ids),
             ennemis=[dict(drapeaux=e[i], objet=e[i + 1] & 0xFFFF, degats=e[i + 1] >> 16, effets=e[i + 2]) for i in range(0, len(e), 3)],
             objets=mots(eo), interrupteurs=mots(sw), variantes=mots(var), vivants={})
    for x in filter(None, vif.split(";")):
        o, i, salle, vt, pv, d, *xyz = x.split()
        r["vivants"][int(i, 16)] = dict(o=int(o, 16), salle=int(salle, 16), vt=int(vt, 16), pv=int(pv, 16), mort=bool(int(d, 16) & MORT),
                                        pos=[struct.unpack("<f", struct.pack("<I", int(k, 16)))[0] for k in xyz])
    return r


def comparer(a, b):
    """{quoi: [écarts]}, vide si les deux consoles s'accordent ; puis, pour information : plus grande distance entre les deux copies d'un
    monstre, et numéros d'objet différents sur des monstres morts ou des caisses (le jeu d'origine ne les met pas à jour chez un joueur d'un autre étage)."""
    f, butin = {}, 0
    if len(a["ennemis"]) == len(b["ennemis"]):
        for x, y in zip(a["ennemis"], b["ennemis"]):
            if x["objet"] != y["objet"] and x["drapeaux"] & y["drapeaux"] & MORT:
                butin += 1
                y["objet"] = x["objet"]
    if len(a["objets"]) == len(b["objets"]):                  # caisses : numéro d'objet dans la moitié haute, 0xFFFF une fois donné
        for i, (x, y) in enumerate(zip(a["objets"], b["objets"])):
            if x != y and (x ^ y) & 0xFFFF == 0 and 0xFFFF in (x >> 16, y >> 16):
                butin += 1
                b["objets"][i] = x
    for k in ("graine", "variantes", "fiches", "ids"):
        if a[k] != b[k]:
            f[k] = [a[k], b[k]] if k == "graine" else [i for i, (x, y) in enumerate(zip(a[k], b[k])) if x != y][:8] or [len(a[k]), len(b[k])]
    for k in ("ennemis", "objets", "interrupteurs"):
        if len(a[k]) != len(b[k]):
            f[k] = [len(a[k]), len(b[k])]
        elif a[k] != b[k]:
            f[k] = [(i, x, y) for i, (x, y) in enumerate(zip(a[k], b[k])) if x != y][:8]
    place = 0
    if a["etage"] == b["etage"]:
        va, vb = ({i: x for i, x in r["vivants"].items() if not x["mort"]} for r in (a, b))
        d = [(hex(i), "A" if i in va else "B") for i in sorted(va.keys() ^ vb.keys())]
        d += [(hex(i), [va[i][k], vb[i][k]]) for i in sorted(va.keys() & vb.keys()) for k in ("vt", "pv") if va[i][k] != vb[i][k]]
        if d:
            f["vivants"] = d[:8]
        place = max((sum((x - y) ** 2 for x, y in zip(va[i]["pos"], vb[i]["pos"])) ** 0.5 for i in va.keys() & vb.keys()), default=0)
    return f, round(place), butin


def frapper(p, cible, images=900):
    """Le joueur de cette console est tenu devant le monstre « cible » (identifiant) et frappe. Rend les dégâts vus sur cette console."""
    j = enligne.moi(p)
    v = releve(p)["vivants"].get(cible)
    if not v or v["mort"]:
        return None
    o, a = v["o"], 1 << BOUTONS["A"]
    r = p.lua(f"""local m = flycast.memory
      local function f32(a) return string.unpack('<f', string.pack('<I4', m.read32(a) & 0xFFFFFFFF)) end
      local function w32f(a, x) m.write32(a, string.unpack('<I4', string.pack('<f', x))) end
      return function(k)
        local la = m.read16({o + ID}) == {cible}
        local pv = la and m.read16({o + PV}) or 0
        if not la or pv < {v['pv']} or m.read32({o + DRAPEAUX}) & {MORT} ~= 0 or k >= {images} then
          flycast.input.releaseButtons(1, {a}); return true, tostring(k < {images} and {v['pv']} - pv or -1) end
        m.write16({j + PV}, m.read16({j + 0x198}))
        m.write16({j + SALLE_J}, m.read16({o + 0x2C}))
        local x, y, z = f32({o + POS}), f32({o + POS + 4}), f32({o + POS + 8})
        if (x - f32({j + POS})) ^ 2 + (z + 12 - f32({j + POS + 8})) ^ 2 > 9 then
          w32f({j + POS}, x); w32f({j + POS + 4}, y); w32f({j + POS + 8}, z + 12)
        end
        m.write32({j + ANGLE}, 0x8000)
        if k % 24 == 0 then flycast.input.pressButtons(1, {a}) elseif k % 24 == 6 then flycast.input.releaseButtons(1, {a}) end
        return false
      end""", 120)
    p.images(30)
    return int(r)


def chercher(p, visites=60):
    """Marche d'objet en objet jusqu'à ce que des monstres vivent sur cette console."""
    vus = set()
    for _q, _v, x, y, z in scenes.entites(p):
        if [i for i, v in releve(p)["vivants"].items() if not v["mort"]]:
            return True
        cle = (round(x / 80), round(z / 80))
        if cle in vus or not -1e5 < x < 1e5 or len(vus) > visites:
            continue
        vus.add(cle)
        aller_sur(p, x, y + 2, z)
    return False


def aller_sur(p, x, y, z, n=90):
    j = enligne.moi(p)
    for k, f in enumerate((x, y, z)):
        p.w32(j + POS + 4 * k, struct.unpack("<I", struct.pack("<f", f))[0])
    p.images(n)


def boutons(p, n, saut=0):
    """Se place sur des boutons de l'étage (TOKey et dérivés) et appuie sur A ; rend le nombre d'interrupteurs posés en plus."""
    compte = lambda: sum(bin(w).count("1") for w in releve(p)["interrupteurs"])
    avant = compte()
    for o in taches(p, "Key")[saut:]:
        if compte() - avant >= n:
            break
        aller_sur(p, *struct.unpack("<3f", p.lire(o + POS, 12)))
        p.bouton("A", apres=60)
    return compte() - avant


def preparer(p, fort):
    p.images(60)
    p.accelerer()
    enligne.menu_mode(p)
    p.accelerer(False)
    p.lua(f"flycast.memory.write16({VERSION}, {MOV2A})")
    f = C.fiche(p)
    C.classe(f, "HUmar")
    C.niveau_exp(p, f, 200 if fort else 60)
    C.niveau(f, 200 if fort else 60, atp=1300 if fort else 330, ata=1900, hp=1500, dfp=500)
    C.objets(f, [(objet("000100"), b"", True), objet("030000", 5)])
    C.poser_fiche(p, f)
    enligne.connexion(p, aide=True)


class Banc:
    def __init__(self, a, b):
        self.a, self.b, self.r = a, b, []

    def accord(self, quoi, essais=15):
        """Compare jusqu'à l'accord : un message met quelques images à passer. Un écart qui reste est une faute."""
        for k in range(essais):
            with ThreadPoolExecutor(2) as t:
                x, y = t.map(releve, (self.a, self.b))
            f, place, butin = comparer(x, y)
            if not f:
                break
            self.a.images(20)
            self.b.images(20)
        n = [sum(1 for e in r["ennemis"] if e["drapeaux"] & MORT) for r in (x, y)]
        d = [sum(1 for e in r["ennemis"] if e["degats"]) for r in (x, y)]
        s = [sum(bin(w).count("1") for w in r["interrupteurs"]) for r in (x, y)]
        vif = [sum(not v["mort"] for v in r["vivants"].values()) for r in (x, y)]
        self.r.append(dict(quoi=quoi, etages=[x["etage"], y["etage"]], attente=k * 20, morts=n, blesses=d, interrupteurs=s, vivants=vif, place=place, butin=butin, ecarts=f))
        print("FAUTE" if f else "OK   ", {k: v for k, v in self.r[-1].items() if k != "ecarts" or v}, flush=True)
        return not f

    def coups(self, p, n):
        """n monstres frappés par la console p (une touche chacun)."""
        t = []
        for _ in range(n * 3):
            if len(t) == n:
                break
            if not chercher(p):
                break
            c = [i for i, v in releve(p)["vivants"].items() if not v["mort"]]
            if c:
                d = frapper(p, c[len(t) % len(c)])
                if d is not None and d >= 0:
                    t.append((hex(c[len(t) % len(c)]), d))
        print("     coups", "A" if p is self.a else "B", t, flush=True)
        return t


def jouer(o):
    e, c = ([int(x) for x in o.ecrans.split(",")] if o.ecrans else [None] * 2), o.coeurs.split(",")
    r, loin = {}, []
    with Partie(o.gdi, o.nom + "-a", e[0], c[0], serveur=True) as a, Partie(o.gdi, o.nom + "-b", e[1], c[1], chez=a, console=2) as b, \
            ThreadPoolExecutor(2) as t:
        k = Banc(a, b)
        try:
            for x in [t.submit(preparer, a, True), t.submit(preparer, b, False)]:
                x.result()
            (creer_ep2 if o.ep2 else enligne.creer_partie)(a)
            enligne.aller(a, o.etages[0])
            r["seul"] = k.coups(a, 4)
            multi.rejoindre(b)
            for p, q in ((a, "a"), (b, "b")):
                p.photo(f"arrivee-{q}")
            r["actif"] = [p.r32(ACTIF) for p in (a, b)]
            print("     épisode 2 actif", r["actif"], flush=True)
            k.accord("B arrive en cours de partie")
            for et in o.etages:
                for p in (a, b):
                    enligne.aller(p, et)
                k.accord(f"étage {et}, ensemble")
                for tour in range(o.tours):
                    r[f"{et}-{tour}"] = [k.coups(a, 3), k.coups(b, 3)]
                    k.accord(f"étage {et}, tour {tour + 1}")
                r[f"{et}-boutons"] = [boutons(a, 2), boutons(b, 2)]
                print("     boutons", r[f"{et}-boutons"], flush=True)
                k.accord(f"étage {et}, boutons")
                for p, q in ((a, "a"), (b, "b")):
                    p.photo(f"etage{et}-{q}")
                enligne.aller(b, 0)
                r[f"{et}-sans-B"] = k.coups(a, 3)
                k.accord(f"étage {et}, B en ville")
                enligne.aller(b, et)
                if not k.accord(f"étage {et}, B revenu") and set(k.r[-1]["ecarts"]) == {"vivants"}:
                    # B n'est pas dans la salle de A : le jeu ne crée une vague que près d'un joueur. Il le rejoint, puis on compare
                    r[f"{et}-salles"] = [dict(o=[(hex(i), v["salle"], hex(v["vt"])) for i, v in releve(p)["vivants"].items() if not v["mort"]],
                                              joueur=[p.lire(enligne.moi(p) + SALLE_J, 2).hex(), p.lire(enligne.moi(p) + POS, 12).hex()])
                                         for p in (a, b)]
                    print("     salles", r[f"{et}-salles"], flush=True)
                    aller_sur(b, *struct.unpack("<3f", a.lire(enligne.moi(a) + POS, 12)), n=300)
                    k.r[-1]["quoi"] += " (loin de A)"
                    loin.append(k.r.pop())
                    k.accord(f"étage {et}, B a rejoint A")
            if o.temoin:
                i = next(i for i, x in enumerate(releve(b)["ennemis"]) if not x["degats"])
                b.w32(b.r32(ETATS_E) + 12 * i + 4, b.r32(b.r32(ETATS_E) + 12 * i + 4) | 0x70000)
                r["temoin_vu"] = not k.accord("témoin : 7 dégâts ajoutés à la main chez B", 3)
                k.r.pop()
        except Exception as x:  # noqa: BLE001 — l'état des deux consoles est utile
            r["panne"] = repr(x)
            print("PANNE", repr(x), flush=True)
            for p in (a, b):
                if p.p.poll() is None and p.x.poll() is None:
                    p.photo("panne")
        r["pas"], r["loin"] = k.r, loin
        r["serveur"] = journal(a, r"Error (processing|in client)|Ignored error|not updated")[:30]
        print(*r["serveur"], sep="\n")
        (a.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    ok = "panne" not in r and not any(x["ecarts"] for x in k.r) and r.get("temoin_vu", True)
    print("ACCORD" if ok else "DÉSACCORD", len(k.r), "comparaisons", len(r["serveur"]), "erreurs du serveur")
    return not ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--etages", type=lambda s: [int(x) for x in s.split(",")], default=[1])
    ap.add_argument("--tours", type=int, default=3)
    ap.add_argument("--ecrans", help="par défaut : écrans libres")
    ap.add_argument("--coeurs", default="4-5,6-7")
    ap.add_argument("--temoin", action="store_true")
    ap.add_argument("--ep2", action="store_true", help="partie « Ver.2 Episode 2 » (phase 347)")
    return jouer(ap.parse_args())


if __name__ == "__main__":
    sys.exit(main())
