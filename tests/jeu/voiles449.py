"""Phase 449 (docs/dc/621-voiles-de-couleur.md) : volume du TA d'une quête servie pendant qu'un voile de couleur (F8F3) est affiché.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/voiles449.py IMAGE.gdi NOM --carte EXT.MAP --quete 232 [--scenes 0:621,0:642] [options de quete453]

Banc quete453 (--pnj 3 --ta : un joueur, trois PNJ, combats), avec en plus, à chaque mesure :
- un voile à moitié opaque posé par l'opcode lui-même (ext449_op_veil, registres rendus aussitôt) et tenu pendant les huit directions ; aux
  trois premiers points de chaque étage, la même mesure est faite aussi sans voile, pour l'écart ;
- la couleur trouvée en arrivant (celle que la quête a posée : nuit de q232).
--scenes ETAGE:ETIQUETTE : à l'arrivée sur l'étage, lance le fil de la quête à cette étiquette (TQuestThread_create), relève les couleurs du
voile et le TA pendant la scène, et prend des photos. Le volume est celui de la vue du moment."""
import argparse
import json
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import appel_local as L  # noqa: E402
import enligne  # noqa: E402
import quatre370 as Q  # noqa: E402
import quete453 as K  # noqa: E402
import ta340 as TA  # noqa: E402
import tour416  # noqa: E402

FIL = 0x8C1739D4                                           # TQuestThread_create(étiquette)
TENU = (0, 0, 32, 128, 0)                                  # nuit de q232 : rouge, vert, bleu, alpha, durée
REG = 240                                                  # cinq registres empruntés le temps de l'appel
NOTES, PRETS, FAITES = [], set(), set()
vues_ta = Q.vues_ta


def symboles(f):
    s = {x.split()[1].lstrip("_"): int(x.split()[0], 16) for x in pathlib.Path(f).read_text().splitlines() if len(x.split()) > 1}
    return s["ext449_op_veil"], s["ext449_color"]


def poser(p, valeurs):
    """Voile posé par le code de l'opcode ; rend la couleur affichée ensuite."""
    if p not in PRETS:
        L.installer(p)
        PRETS.add(p)
    a = p.r32(tour416.REGISTRES) + 4 * REG
    avant = struct.unpack("<5I", p.lire(a, 20))
    for vs in (valeurs, avant):
        p.lua("local m = flycast.memory " + " ".join(f"m.write32({a + 4 * i},{v})" for i, v in enumerate(vs)))
        if vs is valeurs:
            L.appeler(p, OUVRIR, REG)
    p.images(5)
    return p.r32(COULEUR)


def vues(p, x, y, z, rang, plus=""):
    etage, trouvee = p.r32(enligne.ETAGE), p.r32(COULEUR)
    if not plus:                                           # au Labo, volume_ta ne tient pas les PNJ : ici, si
        k = K.Seul(etage, 0)
        k.ps = [p]
        plus = k.tenus(x, y, z)
    n = sum(v["etage"] == etage for v in NOTES)
    sans = None
    if n < 3:
        poser(p, (0, 0, 0, 0, 0))
        sans = max(vues_ta(p, x, y, z, rang, plus))[0]
    mise = poser(p, TENU)
    r = vues_ta(p, x, y, z, rang, plus)
    NOTES.append(dict(etage=etage, trouvee=f"{trouvee:08X}", mise=f"{mise:08X}", a_la_fin=f"{p.r32(COULEUR):08X}", avec=max(r)[0], sans=sans))
    print("     VOILE", NOTES[-1], flush=True)
    return r


def scene(p, etage, etiquette):
    """Fil de la quête lancé à l'étiquette ; couleurs et TA relevés jusqu'à 600 images."""
    if p not in PRETS:
        L.installer(p)
        PRETS.add(p)
    p.photo(f"scene-{etage:02}-{etiquette}-avant")
    if Q.CODE_TA:
        p.lua(f"flycast.memory.write32({TA.ETAT + 0xC}, 1)")
    L.appeler(p, FIL, etiquette)
    vus, photos = [], 0
    for k in range(120):
        p.images(5)
        c = p.r32(COULEUR)
        if not vus or vus[-1][1] != f"{c:08X}":
            vus.append((5 * k, f"{c:08X}"))
            if c >> 24 >= 0x30 and photos < 4:
                p.photo(f"scene-{etage:02}-{etiquette}-{photos}")
                photos += 1
    ta = None
    if Q.CODE_TA:
        v = struct.unpack("<176I", p.lire(TA.ETAT, 0x2C0))
        ta = (round(v[0x268 // 4] / TA.TA, 3), v[0x26C // 4])
    print("     SCENE", json.dumps(dict(etage=etage, etiquette=etiquette, couleurs=vus, ta=ta)), flush=True)


def photo(p, nom):
    """Photo d'arrivée de quete453 (« etageNN », ou fin de l'introduction) : les scènes de l'étage passent juste après."""
    r = photo_(p, nom)
    e = p.r32(enligne.ETAGE)
    if nom.startswith(("etage", "g4-offre-3", "pnj")):
        print("     COULEUR", nom, f"{p.r32(COULEUR):08X}", flush=True)
    if nom == f"etage{e:02}":
        for et, lab in SCENES:
            if et == e and (et, lab) not in FAITES:
                FAITES.add((et, lab))
                scene(p, et, lab)
    return r


def releve(p, nom, quoi, r):
    """Quête commencée, PNJ présents : le Labo (étage 0), que quete453 ne mesure pas avec des PNJ, puis ses scènes."""
    releve_(p, nom, quoi, r)
    if quoi != "quête commencée":
        return
    print("     COULEUR départ", f"{p.r32(COULEUR):08X}", flush=True)
    p.photo("labo")
    if Q.CODE_TA:
        gdi = reste[0]
        tour416.avancer(p, 60, "avant-ta", une_sur=30)     # scène du départ finie
        x = K.volume_ta(p, TA.Image(gdi), DAT(), 0)
        print("     TA Labo", {k: x[k] for k in ("points", "pire", "au_dela", "images_min")}, flush=True)
        releve_(p, nom, "Labo mesuré", r)
    for et, lab in SCENES:
        if et == 0:
            scene(p, et, lab)


def seul(p, t, o, f, r):
    """PNJ manquants recréés (le script de q230 en retire), puis les combats ; étage sans monstre : le volume de la carte."""
    k = K.Seul(f, 0)
    k.ps = [p]
    for i in range(o.pnj):
        if not p.r32(enligne.JOUEUR + 4 * (i + 1)):
            # 6x69 envoyé tel quel : pour $npc, la place d'un PNJ retiré par le script reste occupée
            p.ordre(f"sc 60001000 69030101 0000{i + 1:02X}00 0000{K.PNJ[i]:02X}00", 10)
            p.images(180)
    print("     PNJ avant les mesures", len(k.pnj()), flush=True)
    n = len(NOTES)
    seul_(p, t, o, f, r)
    if o.ta and len(NOTES) == n:
        x = K.volume_ta(p, TA.Image(reste[0]), DAT(), f)
        r["ta_pnj"][f] = [[x["pire"]["ta"], x["pire"]["dir"], x["pire"]["images"], "A"]]
        print("     TA sans monstre", f, {c: x[c] for c in ("points", "pire", "au_dela")}, flush=True)
    return len(k.pnj())


def quetes():
    q = quetes_()
    for n, (d, c, e) in q.items():
        q[n] = (d, c, sorted({*e, *O.plus}))
    return q


def DAT():
    n = int(reste[reste.index("--quete") + 1])
    return next((K.pilote.NEWSERV / "newserv/system/quests").glob(f"*/q{K.SERVI + n}-dc.datd")).read_bytes()


ap = argparse.ArgumentParser(add_help=False)
ap.add_argument("--plus", type=lambda s: [int(x) for x in s.split(",")], default=[], help="étages en plus, sans monstre dans le .dat")
ap.add_argument("--carte", required=True)
ap.add_argument("--scenes", type=lambda s: [tuple(int(x) for x in y.split(":")) for y in s.split(",")], default=[])
O, reste = ap.parse_known_args()
OUVRIR, COULEUR = symboles(O.carte)
SCENES = O.scenes
photo_ = K.Partie.photo
K.Partie.photo = photo
seul_, quetes_ = K.seul, K.quests
K.seul, K.quests = seul, quetes
releve_ = K.releve
K.releve = releve
Q.vues_ta = vues
sys.argv[1:] = reste
r = K.main()
if NOTES:
    e = [x["avec"] - x["sans"] for x in NOTES if x["sans"] is not None]
    print(f"VOILE : {len(NOTES)} mesures, TA au plus {max(x['avec'] for x in NOTES)}, écart avec / sans de {min(e):.3f} à {max(e):.3f}, "
          f"voile tenu partout : {all(int(x['a_la_fin'], 16) >> 24 for x in NOTES)}")
raise SystemExit(r)
