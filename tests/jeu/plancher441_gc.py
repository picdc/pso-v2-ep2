"""Phase 441 (docs/dc/573 §4) : sur le GameCube, un monstre tué sur un plancher haut lâche-t-il un objet ? Dolphin, écran virtuel.

  python3 tests/jeu/plancher441_gc.py NOM [--etage 4] [--variante C,P] [--difficulte 0] [--minutes 25] [--coeurs 0-3]

Épisode 2 hors ligne. Le joueur va de déclencheur en déclencheur ; chaque monstre vivant est mis à 1 PV puis frappé au bouton X. On note sa hauteur,
et les objets nés dans les secondes qui suivent. Le code du GC (80105728) cherche le sol à partir de 100 avant de demander l'objet : au-dessus,
rien ne devrait tomber. Les monstres tués plus bas, dans la même partie, servent de témoins. Les monstres qui se relèvent ou se
recollent (EXCLUS) sont laissés : leur disparition n'est pas une mort."""
import argparse
import json
import math
import pathlib
import struct
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import banc_gc_dc as B  # noqa: E402
import dolphin  # noqa: E402

P441 = ICI.parents[2] / "scratch" / "p441"
CARTE = ICI.parents[2] / "scratch" / "p220" / "carte-gc"
CHANCES, SORTES = 0x805D16A0, 0x59                           # tables de butin du GC ; +0x1C : chance de lâcher un objet, un octet par sorte de monstre
SANS = ("TItemEff", "TItemDrop", "TItemAttacker", "TItemDisconnect", "TItemShoot")     # effets, pas des objets
EXCLUS = {"TObjEneDubchik", "TObjEnePanarms", "TObjEnePanBARA", "TObjEneRe4Bit"}       # se relève, se sépare et se recolle, accompagne le Chaos Sorcerer
f3 = lambda b: struct.unpack(">3f", b)


def objets(c, vt):
    """{adresse: classe} des objets de jeu : au sol, ou tenus par le joueur."""
    return {o: n for o, n in B.gc_objets(c, vt) if n.startswith("TItem") and not n.startswith(SANS)}


def pv(c, o):
    return struct.unpack(">h", c.mem.lire(o + B.GC["pv"], 2))[0]


def tuer(c, vt, j, o, ecart=22):
    """Rend la hauteur du monstre à sa mort, ou None s'il résiste ou s'en va."""
    m, debut, vu = c.mem, time.time(), None
    while time.time() - debut < 20:
        if (o, True) not in {(q, n.startswith(("TObjEne", "TBoss"))) for q, n in B.gc_objets(c, vt)}:
            return vu                                      # frappé à 1 PV puis disparu : mort
        x, y, z = f3(m.lire(o + B.GC["pos"], 12))
        m.ecrirev([(j + B.GC["pos"], struct.pack(">3f", x + ecart, y + 1, z)), (j + B.GC["salle_joueur"], m.lire(o + B.GC["salle"], 2)),
                   (j + B.GC["angle"], struct.pack(">I", B.ANGLE_VERS_CIBLE)), (o + B.GC["pv"], struct.pack(">h", 1)),
                   (j + B.GC["pvmax"], struct.pack(">H", 999)), (j + B.GC["pv"], struct.pack(">H", 999))])
        for _ in range(3):
            c.bouton(B.BOUTON_ATTAQUE, tenu=0.1, apres=0.15)
        vu = x, y, z
        if pv(c, o) <= 0:
            return vu
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("nom")
    ap.add_argument("--etage", type=int, default=4)
    ap.add_argument("--variante", type=lambda s: tuple(map(int, s.split(","))))
    ap.add_argument("--difficulte", type=int, default=0)
    ap.add_argument("--minutes", type=float, default=25)
    ap.add_argument("--points", default=str(P441 / "points.json"), help="déclencheurs par variante de carte, tirés des placements de l'image (mêmes places qu'au GC)")
    ap.add_argument("--forcer", action="store_true", help="chaque monstre a 100 chances sur 100 de lâcher un objet, en mémoire seulement")
    ap.add_argument("--bas", action="store_true", help="les planchers bas seulement (témoins)")
    ap.add_argument("--coeurs", default="0-3")
    a = ap.parse_args()
    d = P441 / a.nom
    d.mkdir(parents=True, exist_ok=True)
    vt, r = B.vtables_gc(), dict(tues=[])
    with dolphin.Console(a.nom, CARTE, coeurs=a.coeurs, dossier=P441 / "dolphin") as c:
        B.gc_ville(c, 2)
        c.mem.w32(B.GC_DIFFICULTE, a.difficulte)
        r["variante"] = B.gc_aller(c, a.etage, a.variante)
        j, fin = c.mem.u32(B.GC_JOUEURS), time.time() + 60 * a.minutes
        B.gc_forcer(c, j, 3000, 1500)
        table = c.mem.u32(c.mem.u32(CHANCES) + 0x1C)
        r["chances"] = c.mem.lire(table, SORTES).hex()
        if a.forcer:
            c.mem.ecrire(table, bytes([100]) * SORTES)
            c.mem.ecrire(c.mem.u32(c.mem.u32(CHANCES) + 0x20), bytes([5]) * SORTES)          # genre propre au monstre : des mésètas, jamais « rien »
            print("chances forcées", set(c.mem.lire(table, SORTES)), flush=True)
        c.photo(d / "arrivee.png")
        dec = json.loads(pathlib.Path(a.points).read_text())[str(r["variante"][0])]["dec"]
        dec = sorted(dec, key=lambda q: -q[1])
        print("variante", r["variante"], "déclencheurs", len(dec), "dont hauts", sum(q[1] > 100 for q in dec), flush=True)
        ordre = [q for k in range(len(dec)) for q in (dec[k], dec[-1 - k])][:len(dec)]          # un haut, un bas
        if a.bas:
            ordre = [q for q in dec if q[1] <= 100]
        for q in ordre:
            if time.time() > fin:
                break
            c.mem.ecrire(j + B.GC["pos"], struct.pack(">3f", *q))
            time.sleep(4)
            rates = set()
            while time.time() < fin:
                mons = [(math.dist(q, f3(c.mem.lire(o + B.GC["pos"], 12))), o, n) for o, n in B.gc_monstres(c, vt) if o not in rates and n not in EXCLUS and pv(c, o) > 0]
                mons = [x for x in mons if x[0] < 400]
                if not mons:
                    break
                _d, o, n = min(mons)
                avant = objets(c, vt)
                ou = tuer(c, vt, j, o)
                if ou is None:
                    rates.add(o)
                    print("raté", n, flush=True)
                    continue
                fin_attente, neufs = time.time() + 10, []
                while not neufs and time.time() < fin_attente:                # l'objet peut naître à la fin de la mort
                    time.sleep(1)
                    neufs = [(w, [round(v, 1) for v in f3(c.mem.lire(x + B.GC["pos"], 12))]) for x, w in objets(c, vt).items() if x not in avant]
                r["tues"].append(dict(classe=n, place=[round(v, 1) for v in ou], objets=neufs))
                print(r["tues"][-1], flush=True)
                if len(r["tues"]) in (1, 5, 15) or neufs and ou[1] > 100:
                    c.photo(d / f"tue-{len(r['tues'])}.png")
                (d / "gc.json").write_text(json.dumps(r, indent=1))
    for nom, l in (("au-dessus de 100", [x for x in r["tues"] if x["place"][1] > 100]), ("plus bas", [x for x in r["tues"] if x["place"][1] <= 100])):
        print(nom, ":", len(l), "tués,", sum(bool(x["objets"]) for x in l), "avec un objet", flush=True)


if __name__ == "__main__":
    sys.exit(main())
