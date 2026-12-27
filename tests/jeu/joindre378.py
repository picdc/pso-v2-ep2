"""Phase 378 (docs/dc/584) : rejoindre une quête en cours, à deux, trois ou quatre consoles.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/joindre378.py IMAGE.gdi NOM --quete 9421 --etage 1 [--nb 4] [--ep1] [--chef-part] [--ta]
        [--part .15] [--fin .7] [--vraie-fin 245,254] [--coeurs 6,7,8,9]

La fiche de la quête, sur le newserv d'essai, porte "Joinable": true. A prend la quête (« $quest N » à la console du serveur) et vide une
part de l'étage ; chaque arrivant rejoint pendant le combat, reçoit la quête, puis va sur l'étage. À chaque pas : accord des consoles
(deux346), registres du script, mémoire (sonde370). Un monstre vu par une seule console : tous vont devant, puis nouvelle comparaison.
--chef-part : A est coupé une fois tout le monde arrivé. --ta : volume du TA (32 Mo de Flycast : la mémoire n'y est pas jugée).
--vraie-fin R,R : les joueurs vont au point de fin ; les registres donnés doivent passer à 1 chez tous, rien n'est forcé."""
import argparse
import contextlib
import inspect
import pathlib
import struct
import sys
import tempfile
import traceback
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import piege  # noqa: E402
import pilote  # noqa: E402
import quatre370 as Q  # noqa: E402
import quete373 as K  # noqa: E402
import temple359 as T  # noqa: E402
import tour416  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from quete390 import EN_QUETE  # noqa: E402
from version import journal  # noqa: E402

ERREURS = r"Error (processing|in client)|Ignored error|not updated|Cannot load Episode 2|FAILED"
CLASSES = next(x.split("default=")[1].split('"')[1] for x in inspect.getsource(K).splitlines() if '"--classes"' in x)


def registres(p):
    b = p.r32(tour416.REGISTRES)
    return struct.unpack("<256I", p.lire(b, 1024)) if 0x8C010000 <= b < 0x8D000000 else None


def lieu(p, o):
    return struct.unpack("<3f", p.lire(o + D.POS, 12))


def accord(k, t, quoi):
    if k.accord(quoi):
        return True
    e = list(k.pas[-1]["ecarts"].values())
    v = [i for x in e for i in x.get("vivants", [])]
    if not v or any(set(x) - {"vivants"} for x in e):
        return False
    q = next((x["pos"] for p in k.ps if (x := D.releve(p)["vivants"].get(int(v[0][0], 16)))), None)
    if not q:
        return False
    print("RÉUNIS devant", v[0][0], [round(x) for x in q], flush=True)
    list(t.map(lambda p: D.aller_sur(p, q[0], q[1] + 2, q[2] + 20, 200), k.ps))
    return k.accord(quoi + ", réunis")


def compare(k, quoi):
    """Registres du script qui diffèrent de ceux de la première console (r250, r251… sont propres à chacune, doc 584 §3)."""
    a, *autres = k.ps
    x = registres(a)
    for p in autres:
        y = registres(p)
        print("REGISTRES", quoi, k.noms[a], k.noms[p], {i: (hex(u), hex(v)) for i, (u, v) in enumerate(zip(x, y)) if u != v} if x and y else "absents", flush=True)


def vraie_fin(k, t, etage, suivis):
    """Chacun va au point de fin (premier objet de l'étage dans les quêtes du Labo), les textes passés à A."""
    list(t.map(lambda p: tour416.avancer(p, 12, "salle", une_sur=12), k.ps))
    for p in reversed(k.ps):
        n = struct.unpack("<18i", p.lire(D.OBJETS, 72))
        c = [o for o in tour416.taches(p, "Computer") if struct.unpack("<H", p.lire(o + D.ID, 2))[0] == 0x4000 + sum(n[:etage])]
        if not c:
            raise Panne("point de fin introuvable")
        x, y, z = lieu(p, c[0])
        D.aller_sur(p, x + 30, y, z, 30)
        D.aller_sur(p, x, y, z, 60)
    for n in range(12):
        list(t.map(lambda p: tour416.avancer(p, 10, "fin", une_sur=10), k.ps))
        v = [[registres(p)[i] for i in suivis] for p in k.ps]
        print("vraie fin", n, suivis, v, flush=True)
        if all(map(all, v)):
            return True
    return False


def jouer(o):
    c, classes, ok = o.coeurs.split(","), o.classes.split(","), True
    k = Q.Banc(o.etage, o.atp)
    k.nb = o.nb
    if o.ta:
        with tempfile.TemporaryDirectory() as d:
            Q.CODE_TA = Q.TA.construire(pathlib.Path(d))
        pilote.CFG = pilote.CFG.replace("[config]\n", "[config]\nDreamcast.RamMod32MB = yes\n")
    with contextlib.ExitStack() as pile, ThreadPoolExecutor(4) as t:
        b = pile.enter_context(Partie(o.gdi, o.nom + "-b", None, c[1], serveur=True, console=1))
        a = pile.enter_context(Partie(o.gdi, o.nom + "-a", None, c[0], chez=b, console=2))
        autres = [b] + [pile.enter_context(Partie(o.gdi, f"{o.nom}-{n}", None, c[i], chez=b, console=i + 1)) for i, n in ((2, "c"), (3, "d"))[:o.nb - 2]]
        k.noms = dict(zip([a, *autres], "ABCD"))
        try:
            Q.preparer(a, classes[0], o.atp)
            (enligne.creer_partie if o.ep1 else creer_ep2)(a)
            b.ordre(f"cc $quest {o.quete}")                # A est seul connecté
            enligne.attendre(a, lambda: a.r32(EN_QUETE) and enligne.moi(a), "quête")
            a.images(500)
            tour416.avancer(a, 14, "intro", une_sur=6)
            enligne.aller(a, o.etage)
            a.images(200)
            k.ps = [a]
            T.SANS_VAGUE.update(T.sans_vague(a, o.etage))
            points = K.arrets(a, o.etage)
            k.releves("A")
            k.vider(t, points, o.part)
            for i, p in enumerate(autres, 1):
                n = k.noms[p]
                Q.preparer(p, classes[i], o.atp)
                with k.combat(f"{n} rejoint"):
                    multi.rejoindre(p)
                    enligne.attendre(p, lambda: p.r32(EN_QUETE) and enligne.moi(p), f"{n} reçoit la quête")
                    p.images(300)
                    with contextlib.suppress(Panne):
                        tour416.avancer(p, 14, "intro", une_sur=6)
                    enligne.aller(p, o.etage)
                T.sans_mort_subite(p)
                k.releves(f"{n} arrive")
                k.ps.append(p)
                D.aller_sur(p, *lieu(a, enligne.moi(a)), 200)
                ok &= accord(k, t, f"{n} sur l'étage")
                compare(k, f"{n} arrivé")
                p.photo("etage")
                k.vider(t, points, min(1, o.part * (i + 1)))
                ok &= accord(k, t, f"{len(k.ps)} consoles")
            if o.chef_part:
                a.p.kill()
                a.p.wait()
                k.ps.remove(a)
                list(t.map(lambda p: p.images(2400), k.ps))
                ok &= accord(k, t, "chef parti")
            k.vider(t, points, o.fin)
            ok &= accord(k, t, "fin")
            compare(k, "fin")
            if o.vraie_fin:
                ok &= vraie_fin(k, t, o.etage, o.vraie_fin)
        except Exception as x:  # noqa: BLE001 — l'état des consoles est utile
            ok = False
            print("PANNE", repr(x), traceback.format_exc()[-1000:], flush=True)
            for p, n in k.noms.items():
                with contextlib.suppress(Exception):
                    p.photo("panne")
                    print(n, piege.lu(p), flush=True)
        serveur = journal(b, ERREURS)
    m = [x for x in k.memoire if x["tas"] is not None]
    pire = dict(refus=sum(x["refus"] for x in k.memoire), tas=min((x["tas"] for x in m), default=0), bloc=min((x["bloc"] for x in m), default=0))
    ta = max((x["pire"] for x in k.ta), default=None)
    print(*serveur[:8], sep="\n")
    print("mémoire", pire, "TA", ta, len(k.ta), "points")
    ok &= bool(ta) and ta[0] <= 0.9 if o.ta else not pire["refus"] and pire["tas"] >= Q.CREUX and pire["bloc"] >= Q.BLOC
    ok &= not serveur
    print("RÉUSSI" if ok else "RATÉ", f"quête {o.quete}, étage {o.etage}, {o.nb} consoles")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--quete", type=int, required=True)
    ap.add_argument("--etage", type=int, required=True)
    ap.add_argument("--nb", type=int, default=2, choices=(2, 3, 4))
    ap.add_argument("--atp", type=int, default=3000)
    ap.add_argument("--classes", default=CLASSES)
    ap.add_argument("--coeurs", default="6,7,8,9")
    ap.add_argument("--part", type=float, default=0.15, help="part des monstres vaincue avant chaque arrivée")
    ap.add_argument("--fin", type=float, default=1.0)
    ap.add_argument("--vraie-fin", type=lambda x: [int(i) for i in x.split(",")], default=[])
    for x in ("--ep1", "--chef-part", "--ta"):
        ap.add_argument(x, action="store_true")
    return jouer(ap.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
