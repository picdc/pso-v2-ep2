"""Phase 359 (docs/dc/549) : une zone du jeu libre de l'épisode 2 vidée à deux, le second arrivant en cours de partie.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/temple359.py IMAGE.gdi NOM [--etage 1] [--seul 0.4] [--ecrans …] [--coeurs 4-5,6-7]

A vide seul une part de l'étage (--seul), B rejoint la partie et vient sur l'étage, puis les deux frappent en même temps, chacun ses
monstres, jusqu'au dernier. Les coups sont ceux du jeu (deux346.frapper). Relevés comparés à l'arrivée de B, tous les cinq arrêts et à
la fin. Le serveur, lui, compare sa propre carte à l'état envoyé par A quand B arrive : ses lignes sont gardées."""
import argparse
import json
import pathlib
import struct
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import piege  # noqa: E402
import scenes  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from tour416 import taches  # noqa: E402
from version import journal  # noqa: E402

o_detail = False
VUS = set()                                                # monstres vus vivants par une des deux consoles
NID = 0x42                                                 # le nid de Mothmants : ses petits (enfants) reviennent tant qu'il vit


def arrets(p, pas=80):
    """Les déclencheurs de vagues (TObjEvtCollision), puis un point par case de « pas » unités où l'étage a un objet."""
    r = {o: struct.unpack("<3f", p.lire(o + D.POS, 12)) for o in taches(p, "EvtCollision")}
    for _q, _v, x, y, z in scenes.entites(p):
        if -1e5 < x < 1e5 and -1e5 < z < 1e5:
            r.setdefault((round(x / pas), round(z / pas)), (x, y + 2, z))
    return list(r.values())


EVENEMENTS = 0x8C4EC6A0                                    # fichiers d'événements, un par étage
SANS_VAGUE = set()                                         # identifiants qu'aucun événement joué ne fait sortir ; vu vivant, un monstre compte de nouveau


def appeles(evt, declencheurs, autres=()):
    """Couples (salle, vague) que le jeu peut faire sortir : les événements des déclencheurs (objet 0x0008), puis ceux que leurs actions
    appellent (0x0C). « autres » : nombres portés par les autres objets de l'étage, comptés comme des appels pour ne rien écarter à tort."""
    actions, _, n = struct.unpack_from("<3I", evt)
    tailles = {8: 4, 9: 4, 10: 2, 11: 2, 12: 4, 13: 4}     # vague, porte ouverte ou fermée, événement ; 1 : fin
    e, suite = {}, {}
    for k in range(n):
        i, _d, _t, salle, vague, _a, _r, ou = struct.unpack_from("<I6HI", evt, 0x10 + 20 * k)
        e.setdefault(i, set()).add((salle, vague))
        q = actions + ou
        while evt[q] != 1:
            if evt[q] not in tailles:
                raise Panne(f"action {evt[q]:#x} inconnue, événement {i:#x}")
            if evt[q] == 12:
                suite.setdefault(i, []).append(struct.unpack_from("<I", evt, q + 1)[0])
            q += 1 + tailles[evt[q]]
    vus, file = set(), [i for i in e if i in declencheurs or i in autres]
    while file:
        i = file.pop()
        if i not in vus:
            vus.add(i)
            file += suite.get(i, [])
    return {c for i in vus & e.keys() for c in e[i]}


def sans_vague(p, etage):
    """Monstres qu'aucun événement joué ne fait sortir : vague sans événement, ou événement que rien n'appelle. Vu dans les fichiers
    GameCube eux-mêmes : map_seabed02_01_00_off (2 monstres), map_jungle01_02_off (3), map_jungle04_01_01_off (4)… (doc 561)."""
    nb = struct.unpack("<18i", p.lire(D.FICHES, 72))
    f = p.lire(p.r32(D.ENNEMIS) + 72 * sum(nb[:etage]), 72 * nb[etage])
    if not any(struct.unpack_from("<H", f, 72 * k + 14)[0] for k in range(nb[etage])):
        return set()                                      # aucune fiche à vague (q127 : des PNJ seuls) : la quête n'a pas de table de vagues
    no = struct.unpack("<18i", p.lire(D.OBJETS, 72))
    o = p.lire(p.r32(D.FICHES_O) + 68 * sum(no[:etage]), 68 * no[etage])
    objets = [(struct.unpack_from("<H", o, 68 * k)[0], struct.unpack_from("<3I", o, 68 * k + 0x34)) for k in range(no[etage])]
    t = p.r32(EVENEMENTS + 4 * etage)
    actions, _, n = struct.unpack("<3I", p.lire(t, 12))
    sortent = appeles(p.lire(t, (actions + 16 * n + 64) & ~3), {x[0] for c, x in objets if c == 8}, {i for c, x in objets if c != 8 for i in x if i > 0x10})
    return {struct.unpack_from("<H", f, 72 * k + 10)[0] for k in range(nb[etage])
            if struct.unpack_from("<H", f, 72 * k + 14)[0] and struct.unpack_from("<2H", f, 72 * k + 12) not in sortent}


def restants(r, etage):
    """[(identifiant, type, vu)] des fiches de l'étage pas encore mortes. Le bit « mort » de l'état peut manquer (Poison Lily : il date de
    l'avant-dernier coup) : un monstre vu vivant sur l'étage, puis absent, est mort aussi. « vu » faux : sa vague n'est jamais sortie."""
    n = r["fiches"]
    f = list(zip(r["ids"][::2], r["ids"][1::2]))[sum(n[:etage]):sum(n[:etage + 1])]
    viv = {i for i, v in r["vivants"].items() if not v["mort"]} if r["etage"] == etage else set()
    return [(hex(i), hex(t), i in VUS) for t, i in f
            if i not in SANS_VAGUE - VUS and not r["ennemis"][i - 0x1000]["drapeaux"] & D.MORT and (i in viv or i not in VUS)]


def bilan(r, etage):
    """(morts, total) des fiches de l'étage, sans celles qu'aucune vague ne fait sortir."""
    n = r["fiches"][etage] - len(SANS_VAGUE - VUS)
    return n - len(restants(r, etage)), n


def sans_mort_subite(p):
    """Le gaz des Mericarol part toujours, mais ne tue plus : sa puissance (390 à 650) dépasse toute résistance, et un joueur mort arrête l'essai.
    Les réglages sont trouvés par leur forme (Bp167b : +0, +36, +84, +116), rayon du gaz 55. Rend le nombre d'espèces touchées."""
    debut, n = 0x8CFD0000, 0
    m = p.lire(debut, 0x2F000)
    for k in range(0, len(m) - 16, 4):
        a, b, c, d = struct.unpack_from("<4I", m, k)
        if (b - a, c - a, d - a) == (36, 84, 116) and 0x8C010000 < a < 0x8D000000 and struct.unpack("<f", p.lire(d + 0x10, 4))[0] == 55:
            p.w32(d + 4, 0)
            n += 1
    return n


def vider_ici(ps, t, tours=60):
    """Tous les monstres vivants autour des joueurs, vague après vague. Chaque console prend les siens ; rend le nombre de coups."""
    coups = calme = 0
    rates = {}                                             # cible -> coups manqués : un monstre hors d'atteinte laisse sa place
    for _ in range(tours):
        r = D.releve(ps[0])
        VUS.update(i for i, v in r["vivants"].items() if not v["mort"])
        fiches = set(r["ids"][1::2])                       # une fiche (dont le nid) avant les enfants (dont les Mothmants)
        viv = sorted((rates.get(i, 0), v["vt"] == D.MOTHMANT, i not in fiches, i) for i, v in r["vivants"].items() if not v["mort"])
        if not viv:
            calme += 1
            if calme == 2:                                 # la vague suivante met un moment à sortir
                break
            list(t.map(lambda p: p.images(60), ps))
            continue
        calme = 0
        cibles = [viv[k % len(viv)][3] for k in range(len(ps))]
        x = list(t.map(lambda p, i: D.frapper(p, i, 300), ps, cibles))
        coups += sum((n or 0) > 0 for n in x)
        for i, n in zip(cibles, x):
            rates[i] = rates.get(i, 0) + (n == -1)
        if viv[0][0] >= 2:                                 # tous manqués deux fois : au point suivant
            break
        if o_detail:
            print("       ", [(hex(i), hex(r["vivants"][i]["vt"]), r["vivants"][i]["pv"]) for i in cibles], x, len(viv), flush=True)
    return coups


def zone(k, ps, t, etage, points, jusque=1.0):
    faits = 0
    print("     mort subite retirée, espèces :", [sans_mort_subite(p) for p in ps], flush=True)
    while points:
        x, y, z = points.pop(0)
        list(t.map(lambda p: D.aller_sur(p, x, y, z, 40), ps))
        n = vider_ici(ps, t)
        faits += 1
        m, total = bilan(D.releve(ps[0]), etage)
        if n or o_detail:
            print(f"     arrêt {faits}, {len(points)} restent : {n} coups, {m} morts sur {total}", flush=True)
        if len(ps) == 2 and n and faits % 5 == 0:
            if not k.accord(f"étage {etage}, {m} morts"):   # un écart qui dure, ou une console en retard ?
                list(t.map(lambda p: p.images(900), ps))
                k.accord(f"étage {etage}, {m} morts, 30 s plus tard")
        if m >= jusque * total:
            break


def jouer(o):
    e, c = ([int(x) for x in o.ecrans.split(",")] if o.ecrans else [None] * 2), o.coeurs.split(",")
    r = {}
    with Partie(o.gdi, o.nom + "-a", e[0], c[0], serveur=True) as a, Partie(o.gdi, o.nom + "-b", e[1], c[1], chez=a, console=2) as b, \
            ThreadPoolExecutor(2) as t:
        k = D.Banc(a, b)
        try:
            D.preparer(a, True, o.atp)
            (enligne.creer_partie if o.ep1 else creer_ep2)(a)
            enligne.aller(a, o.etage)
            SANS_VAGUE.update(sans_vague(a, o.etage))
            print("     sans vague", sorted(map(hex, SANS_VAGUE)), flush=True)
            points = arrets(a)
            print("     arrêts", len(points), flush=True)
            zone(k, [a], t, o.etage, points, o.seul)
            r["seul"] = bilan(D.releve(a), o.etage)
            D.preparer(b, True, o.atp)                            # maintenant seulement : le salon renvoie une console inactive
            multi.rejoindre(b)
            k.accord("B arrive en cours de partie")
            r["import"] = journal(a, r"MapState.*(do not match|does not match)|Ignored error")
            enligne.aller(b, o.etage)
            k.accord("B sur l'étage")
            zone(k, [a, b], t, o.etage, points)
            for i in range(2):                             # une salle quittée avec un monstre hors d'atteinte : ses vagues suivantes attendent
                reste = restants(D.releve(a), o.etage)
                if not reste:
                    break
                print(f"     reprise {i + 1} :", reste, flush=True)
                zone(k, [a, b], t, o.etage, arrets(a))
            x, y = (D.releve(p) for p in (a, b))
            VUS.update(i for z in (x, y) for i, v in z["vivants"].items() if not v["mort"])
            r["fin"], r["restants"] = [bilan(x, o.etage), bilan(y, o.etage)], [restants(x, o.etage), restants(y, o.etage)]
            print("     fin", r["fin"], r["restants"], flush=True)
            k.accord("zone vidée")
            for p, q in ((a, "a"), (b, "b")):
                p.photo(f"fin-{q}")
        except Exception as x:  # noqa: BLE001 — l'état des deux consoles est utile
            r["panne"] = repr(x)
            print("PANNE", repr(x), traceback.format_exc()[-900:], flush=True)
            for p in (a, b):
                if p.p.poll() is None and p.x.poll() is None:
                    p.photo("panne")
                    x = piege.lu(p)
                    if x:
                        r.setdefault("exception", []).append(x)
                        print("EXCEPTION", "A" if p is a else "B", x, flush=True)
                        piege.memoire(p, p.d / "memoire.bin")
        r["pas"] = k.r
        r["serveur"] = journal(a, r"Error (processing|in client)|Ignored error|not updated|Cannot load Episode 2|do not match|does not match")[:60]
        print(*r["serveur"], sep="\n")
        (a.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    ok = "panne" not in r and not any(x["ecarts"] for x in k.r) and r["fin"][0] == r["fin"][1] and not any(
        x[1] != hex(NID) for y in r["restants"] for x in y) and not any("Ignored" in x or "Error" in x for x in r["serveur"])
    print("RÉUSSI" if ok else "RATÉ", len(k.r), "comparaisons,", r.get("fin"))
    return not ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--etage", type=int, default=1)
    ap.add_argument("--seul", type=float, default=0.4, help="part des monstres que A tue avant l'arrivée de B")
    ap.add_argument("--atp", type=int, default=6000, help="attaque : un coup par monstre ; 1300 pour un combat ordinaire (bien plus long)")
    ap.add_argument("--ep1", action="store_true", help="témoin : partie ordinaire de l'épisode 1")
    ap.add_argument("--detail", action="store_true", help="une ligne par coup")
    ap.add_argument("--ecrans")
    ap.add_argument("--coeurs", default="4-5,6-7")
    o = ap.parse_args()
    global o_detail
    o_detail = o.detail
    return jouer(o)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Panne as x:
        sys.exit(f"PANNE {x}")
