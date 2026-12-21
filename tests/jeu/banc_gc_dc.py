"""Banc GC ↔ DC (phase 220, docs/dc/342-banc-gc-dc.md) : même personnage, même étage, mêmes monstres, des deux côtés.

  python3 tests/jeu/banc_gc_dc.py NOM [--etage 8] [--trames 3600] [--ecart 25] [--gdi GDI] [--iso ISO] [--carte DOSSIER]
                                      [--console DOSSIER] [--gc-seul] [--dc-seul]

Côté GC (Dolphin, écran :141-:149) : titre, mode solo, 1er personnage de la carte, épisode 2 ; la fiche du joueur est
copiée (scratch/p220/banc/NOM/fiche-gc.bin) ; puis l'étage demandé est chargé par écriture en mémoire (AreaDispatch +0xC,
variante, demande de changement d'étage), sans passer par la ville. Côté DC (Flycast, écran :151-:159) : menus hors ligne,
épisode 2, fiche GC recopiée (tools/fiche_gc_dc.py) dans char_file_part1, puis partie relancée dans le même étage avec la
même variante de carte et de placements que le GC.

Relevés des deux côtés : stats du joueur (PV, ATP, EVP, DFP, ATA), monstres vivants de la salle de départ (classe, PV
max, ATP, EVP, DFP, ATA, fiche BattleParam), puis le joueur est posé à --ecart unités du monstre choisi (le premier
d'une classe Gibbles / Ul Gibbon, sinon le premier) : chaque coup reçu pendant --trames trames est noté (trame,
dégâts, identifiant de l'attaquant) ; PV max et PV du joueur sont mis à 999 pour qu'aucun coup ne soit tronqué, et rendus après
chaque coup. Une photo de chaque côté, au même endroit. Sorties :
scratch/p220/banc/NOM/resultats.json et photos ; un écart est signalé, jamais corrigé. Un seul émulateur à la fois.
Code de sortie : 0 si les deux côtés ont été relevés."""
import argparse
import json
import pathlib
import signal
import struct
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(ICI.parents[1] / "tools"))
import dolphin  # noqa: E402
import fiche_gc_dc  # noqa: E402

P220 = dolphin.P220
CIBLES = ("TObjEneGibbles", "TObjEneBm5GibonU")
PV_ESSAI = 999                                            # PV max et PV du joueur pendant les coups : un coup n'est pas tronqué

# --- GC (adresses de GPOP8P, mesurées ou tirées de l'export Ghidra ; doc 342 §2) ---
GC_MODE, GC_TRAMES = 0x804FF0E0, 0x805D15E4               # mode de la boucle principale ; compteur de trames
GC_DEMO, GC_TITRE, GC_HORS_LIGNE = 3, 10, 14          # démo, titre et menus, partie hors ligne
GC_AIGUILLAGE, GC_DEMANDE = 0x80516BC0, 0x805D0BF8        # AreaDispatch (+4 étage, +0xC suivant, +0x18 variante) ; demande
GC_ETAGES = 0x80514940                                    # 18 × (zone, variante de carte, variante de placements)
GC_OBJETS, GC_JOUEURS = 0x8050E480, 0x8050FA30           # liste d'objets ; 4 joueurs
GC = dict(vt=0x18, id=0x1C, pos=0x38, pv=0x32C, pvmax=0x2B8, stats=0x2B0, atp=0x2C8, evp=0x2CC, dfp=0x2CE, ata=0x2D0,
          attaquant=0x2D4)
# --- DC (tests/jeu/visite.py, enligne.py ; arch/32-ennemis.md §5.1) ---
DC = dict(vt=0x18, id=0x20, pos=0x3C, pv=0x330, pvmax=0x198, stats=0x184, atp=0x1AA, evp=0x1AE, dfp=0x1B0, ata=0x1B2,
          attaquant=0x1B6)
DC_ENTITES, DC_NB = 0x8C477D40, 0x8C478370
DC_ETAGES, DC_VARIANTES, DC_ACTIF = 0x8C4F2450, 0x8C4F23C0, 0x8C527F44


def vtables_gc():
    t = {}
    for ligne in (ICI.parents[1] / "analysis/gc-vtables.tsv").read_text().splitlines()[1:]:
        q = ligne.split("\t")
        if len(q) > 1 and q[1]:
            t[int(q[0], 16)] = q[1]
    return t


def releve(b, champs, e):
    """Champs de combat d'un objet (b : ses 0x340 premiers octets)."""
    h = lambda o: struct.unpack_from(e + "H", b, o)[0]
    return dict(id=h(champs["id"]), pos=[round(x, 1) for x in struct.unpack_from(e + "3f", b, champs["pos"])],
                pv=h(champs["pv"]), pvmax=h(champs["pvmax"]), atp=h(champs["atp"]), evp=h(champs["evp"]),
                dfp=h(champs["dfp"]), ata=h(champs["ata"]))


def bp(b, e):
    """Fiche BattleParam (0x24) : atp mst evp hp dfp ata lck esp, niveau, exp."""
    s = struct.unpack_from(e + "8H2f3I", b)
    return dict(atp=s[0], mst=s[1], evp=s[2], hp=s[3], dfp=s[4], ata=s[5], lck=s[6], esp=s[7], niveau=s[10], exp=s[11])


# --- GC -------------------------------------------------------------------------------------------------------------------

def gc_attendre(c, cond, quoi, delai=180):
    fin = time.time() + delai
    while time.time() < fin:
        c.verifier()
        if cond():
            return
        time.sleep(1)
    raise dolphin.Panne(f"GC : {quoi} non atteint")


def gc_ville(c):
    """Titre -> solo -> 1er personnage -> épisode 2 -> partie hors ligne (mode 14)."""
    m = c.mem
    for essai in range(5):
        fin = time.time() + 180                # logos, puis titre ; la démo (mode 3) revient au titre par START
        while m.u32(GC_MODE) != GC_TITRE:
            c.verifier()
            if time.time() > fin:
                raise dolphin.Panne("GC : écran titre non atteint")
            if m.u32(GC_MODE) == GC_DEMO:
                c.bouton("START", apres=1)
            time.sleep(1)
        time.sleep(10)                        # titre : START ignoré pendant son apparition
        c.bouton("START", apres=3)
        c.bouton("D_DOWN", apres=1)
        c.bouton("A", apres=4)                # OFFLINE GAME
        c.bouton("A", apres=4)                # SINGLE MODE
        c.bouton("A", apres=2)                # personnage 1
        c.bouton("A", apres=4)                # Confirm
        c.bouton("D_DOWN", apres=1)
        c.bouton("A", apres=4)                # EPISODE 2
        try:
            gc_attendre(c, lambda: m.u32(GC_MODE) == GC_HORS_LIGNE and m.u32(GC_JOUEURS), "partie hors ligne", 60)
            break
        except dolphin.Panne:
            c.photo(c.d / f"menu-rate-{essai}.png")
            for _ in range(6):                # retour au titre
                c.bouton("B", apres=1)
    else:
        raise dolphin.Panne("GC : partie hors ligne non atteinte")
    for _ in range(30):                       # dialogues d'arrivée
        c.bouton("A", apres=0.6)


def gc_aller(c, etage, variante=None):
    """Change d'étage comme un téléporteur. variante : (carte, placements) imposés, sinon ceux tirés par le jeu."""
    m = c.mem
    if variante is not None:
        m.ecrire(GC_ETAGES + 12 * etage + 4, struct.pack(">2I", *variante))
    v = struct.unpack(">2I", m.lire(GC_ETAGES + 12 * etage + 4, 8))
    m.ecrirev([(GC_AIGUILLAGE + 0xC, struct.pack(">I", etage)), (GC_AIGUILLAGE + 0x18, struct.pack(">I", v[0])),
               (GC_DEMANDE, struct.pack(">I", 1))])
    gc_attendre(c, lambda: m.u32(GC_AIGUILLAGE + 4) == etage and not m.u32(GC_DEMANDE) and m.u32(GC_JOUEURS), f"étage {etage}")
    time.sleep(8)
    return list(v)


def gc_objets(c, vt):
    l = struct.unpack(">600I", c.mem.lire(GC_OBJETS, 4 * 600))
    r = []
    for o in l:
        if 0x80000000 <= o < 0x81800000:
            r.append((o, vt.get(c.mem.u32(o + GC["vt"]), "?")))
    return r


def gc_fiche_objet(c, o, nom):
    b = c.mem.lire(o, 0x340)
    r = dict(classe=nom, **releve(b, GC, ">"))
    st = struct.unpack_from(">I", b, GC["stats"])[0]
    if 0x80000000 <= st < 0x81800000:
        r["bp"] = bp(c.mem.lire(st, 0x24), ">")
    return r


def gc_coups(c, joueur, cible, ecart, trames, pas=0.5, limite=900):
    m = c.mem
    x, y, z = struct.unpack(">3f", m.lire(cible + GC["pos"], 12))
    m.ecrirev([(joueur + GC["pos"], struct.pack(">3f", x + ecart, y, z)), (joueur + GC["pvmax"], struct.pack(">H", PV_ESSAI)),
               (joueur + GC["pv"], struct.pack(">H", PV_ESSAI))])
    t0 = m.u32(GC_TRAMES)
    av = PV_ESSAI
    coups, t, k = [], time.time(), 0
    while time.time() - t < limite and k < trames:
        a, b, n = m.lirev([(joueur + GC["pv"], 2), (joueur + GC["attaquant"], 2), (GC_TRAMES, 4)])
        pv, k = struct.unpack(">H", a)[0], struct.unpack(">I", n)[0] - t0
        if pv < av:
            coups.append([k, av - pv, b.hex()])
            m.ecrire(joueur + GC["pv"], struct.pack(">H", av))
        time.sleep(pas)
    return coups, k


def cote_gc(a, d):
    vt = vtables_gc()
    with dolphin.Console(a.nom, a.carte, a.iso) as c:
        gc_ville(c)
        f = c.mem.u32(fiche_gc_dc.PTR_GC)
        (d / "fiche-gc.bin").write_bytes(c.mem.lire(f, fiche_gc_dc.TAILLE))
        r = dict(variante=gc_aller(c, a.etage, a.variante))
        objs = gc_objets(c, vt)
        j = c.mem.u32(GC_JOUEURS)
        r["joueur"] = gc_fiche_objet(c, j, "TObjPlayer")
        r["monstres"] = [gc_fiche_objet(c, o, n) for o, n in objs if n.startswith(("TObjEne", "TBoss"))]
        c.photo(d / "gc-depart.png")
        cible = next((o for o, n in objs if n in CIBLES), next((o for o, n in objs if n.startswith("TObjEne")), None))
        if cible:
            r["cible"] = gc_fiche_objet(c, cible, dict(objs)[cible])
            r["coups"], r["trames"] = gc_coups(c, j, cible, a.ecart, a.trames)
            c.photo(d / "gc-combat.png")
        return r


# --- DC -------------------------------------------------------------------------------------------------------------------

def dc_fiche_objet(p, o):
    b = p.lire(o, 0x340)
    r = dict(vt=hex(struct.unpack_from("<I", b, DC["vt"])[0]), **releve(b, DC, "<"))
    st = struct.unpack_from("<I", b, DC["stats"])[0]
    if 0x8C010000 <= st < 0x8D000000:
        r["bp"] = bp(p.lire(st, 0x24), "<")
    return r


def dc_ecrire(p, adr, b):
    b = bytes(b) + bytes(-len(b) % 4)
    for k in range(0, len(b), 256):
        p.lua(";".join(f"flycast.memory.write32({adr + k + i},{struct.unpack_from('<I', b, k + i)[0]})"
                       for i in range(0, min(256, len(b) - k), 4)))


def dc_menu_ep2(p, visite):
    """Titre -> hors ligne -> épisode 2 (écran 24 : choix de l'épisode, phase 190) -> ville."""
    visite.titre(p)
    vu = False
    for _ in range(60):
        p.images(60)
        mode, e = p.r32(visite.MODE), p.r32(visite.ECRAN_MENU)
        if mode == visite.EN_LIGNE:
            raise dolphin.Panne("DC : mode en ligne demandé")
        if mode == visite.HORS_LIGNE:
            break
        if e == 4:
            p.bouton("DOWN", apres=20)
        if e == 24 and not vu:
            p.images(60)
            p.bouton("DOWN", apres=30)
            vu = True
        if p.r32(visite.ECRAN_MENU) == e:
            p.bouton("A")
    visite.avance(p, 0)


def dc_aller(p, visite, etage, variante, diff=0):
    """Relance la partie hors ligne à l'étage, variante de carte et de placements imposées (jeu libre Ep2)."""
    M, N = DC_ETAGES + 12 * etage, DC_VARIANTES + 8 * etage
    a, b = variante
    p.lua(f"""local fm=flycast.memory
      fm.write32({visite.DIFF},{diff}); fm.write32({visite.DIFF2},{diff}); fm.write32({visite.DEPART},{etage})
      fm.write32({visite.TRAMES},0); fm.write32({visite.MODE + 4},{visite.HORS_LIGNE}); fm.write32({visite.MODE + 16},1)
      return function(k) if fm.read32({DC_ACTIF})==3 then fm.write32({M + 4},{a}); fm.write32({N},{a}); fm.write32({N + 4},{b}) end
        return k>5 and fm.read32({visite.DEPART})==0xFFFFFFFF or k>1200 end""", 60)
    visite.avance(p, etage)


def dc_coups(p, joueur, cible, ecart, trames, compteur):
    """Comme gc_coups ; trames du jeu (frame_counter), pas les images de Flycast (deux par trame)."""
    x, y, z = struct.unpack("<3f", p.lire(cible + DC["pos"], 12))
    dc_ecrire(p, joueur + DC["pos"], struct.pack("<3f", x + ecart, y, z))
    r = p.lua(f"""local m=flycast.memory; local t={{}}; local av={PV_ESSAI}
      m.write16({joueur + DC['pvmax']},av); m.write16({joueur + DC['pv']},av)
      local t0=m.read32({compteur})
      return function(_)
        local hp, k = m.read16({joueur + DC['pv']}), m.read32({compteur}) - t0
        if hp<av then t[#t+1]=k..':'..(av-hp)..':'..string.format('%04x',m.read16({joueur + DC['attaquant']})); m.write16({joueur + DC['pv']},av) end
        if k>={trames} then return true, table.concat(t,' ') end
        return false
      end""", 30 + trames // 5)
    return [[int(k), int(v), i] for k, v, i in (x.split(":") for x in r.split())]


def cote_dc(a, d, gc):
    import pilote
    import visite
    if a.console:
        pilote.BASES[1] = pilote.BASE = pathlib.Path(a.console)
    with pilote.Partie(a.gdi, "banc-" + a.nom, a.ecran_dc, "0-2") as p:
        p.images(60)
        p.accelerer()
        dc_menu_ep2(p, visite)
        f = p.r32(fiche_gc_dc.PTR_DC)
        depart = p.lire(f, fiche_gc_dc.TAILLE)
        (d / "fiche-dc-depart.bin").write_bytes(depart)
        fiche, rapport = fiche_gc_dc.convertir((d / "fiche-gc.bin").read_bytes(), depart)
        dc_ecrire(p, f, fiche)
        r = dict(recopie=rapport, variante=list(gc["variante"]) if gc else a.variante or [0, 0])
        dc_aller(p, visite, a.etage, r["variante"])
        j = p.r32(visite.JOUEUR)
        r["joueur"] = dc_fiche_objet(p, j)
        objs = [o for o in (p.r32(DC_ENTITES + 4 * i) for i in range(min(p.r32(DC_NB), 400))) if 0x8C010000 <= o < 0x8D000000]
        monstres = [(o, x) for o, x in ((o, dc_fiche_objet(p, o)) for o in objs if o != j) if "bp" in x and x["pvmax"]]
        r["monstres"] = [x for _o, x in monstres]
        p.photo("dc-depart").replace(d / "dc-depart.png")
        cible = None
        if gc and gc.get("cible") and monstres:          # même monstre : même position de départ
            dist, cible = min((sum((u - v) ** 2 for u, v in zip(gc["cible"]["pos"], x["pos"])), o) for o, x in monstres)
            if dist > 150 ** 2:
                cible = None
        if cible:
            r["cible"] = dc_fiche_objet(p, cible)
            r["coups"] = dc_coups(p, j, cible, a.ecart, a.trames, visite.TRAMES)
            r["trames"] = a.trames
            p.photo("dc-combat").replace(d / "dc-combat.png")
        return r


# --- comparaison -------------------------------------------------------------------------------------------------------

def ecarts(gc, dc):
    """Liste de phrases : ce qui diffère entre les deux relevés."""
    out = []
    for k in ("pvmax", "atp", "evp", "dfp", "ata"):
        if gc["joueur"][k] != dc["joueur"][k]:
            out.append(f"joueur {k} : GC {gc['joueur'][k]}, DC {dc['joueur'][k]}")
    restant = list(dc["monstres"])
    for m in gc["monstres"]:
        if not restant:
            out.append(f"{m['classe']} {m['pos']} : absent côté DC")
            continue
        n = min(restant, key=lambda x: sum((u - v) ** 2 for u, v in zip(m["pos"], x["pos"])))
        restant.remove(n)
        for k in ("pvmax", "atp", "evp", "dfp", "ata"):
            if m[k] != n[k]:
                out.append(f"{m['classe']} {m['pos']} {k} : GC {m[k]}, DC {n[k]}")
        if m.get("bp") != n.get("bp"):
            out.append(f"{m['classe']} BattleParam : GC {m.get('bp')}, DC {n.get('bp')}")
    out += [f"monstre {x['vt']} {x['pos']} : absent côté GC" for x in restant]
    dg, dd = sorted({c[1] for c in gc.get("coups", [])}), sorted({c[1] for c in dc.get("coups", [])})
    if dg and dd and (min(dg) > max(dd) or min(dd) > max(dg)):
        out.append(f"dégâts reçus : GC {dg}, DC {dd}")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("nom")
    ap.add_argument("--etage", type=int, default=8)
    ap.add_argument("--variante", type=lambda s: [int(x) for x in s.split(",")], help="carte,placements (défaut : tirage du GC)")
    ap.add_argument("--trames", type=int, default=3600)
    ap.add_argument("--ecart", type=float, default=25.0)
    ap.add_argument("--gdi", default=str(P220 / "gdi/disc.gdi"))
    ap.add_argument("--iso", default=str(dolphin.ISO))
    ap.add_argument("--carte", default=str(P220 / "carte-gc"))
    ap.add_argument("--console", default=str(P220 / "flycast-base"), help="console Flycast inventée (jamais p160/flycast/base)")
    ap.add_argument("--ecran-dc", type=int, default=151)
    ap.add_argument("--gc-seul", action="store_true")
    ap.add_argument("--dc-seul", action="store_true")
    a = ap.parse_args()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))     # arrêt propre : les consoles ferment leurs processus
    if not 151 <= a.ecran_dc <= 159:
        ap.error("écran Flycast : :151 à :159")
    if pathlib.Path(a.console).resolve() == (P220.parent / "p160/flycast/base").resolve():
        ap.error("console personnelle refusée")
    d = P220 / "banc" / a.nom
    d.mkdir(parents=True, exist_ok=True)
    res = json.loads((d / "resultats.json").read_text()) if (d / "resultats.json").exists() else {}
    if not a.dc_seul:
        res["gc"] = cote_gc(a, d)
        (d / "resultats.json").write_text(json.dumps(res, indent=1))
    if not a.gc_seul:
        res["dc"] = cote_dc(a, d, res.get("gc"))
    if "gc" in res and "dc" in res:
        res["ecarts"] = ecarts(res["gc"], res["dc"])
        print(f"{len(res['ecarts'])} écart(s)")
        print(*res["ecarts"], sep="\n")
    (d / "resultats.json").write_text(json.dumps(res, indent=1))
    print("résultats :", d / "resultats.json")
    return 0 if "gc" in res and "dc" in res else 1


if __name__ == "__main__":
    sys.exit(main())
