#!/usr/bin/env python3
"""Suite de la phase 379 (docs/dc/585 §5) : les terminaux du GC à plusieurs, après de vrais combats.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/terminaux2_379.py IMAGE.gdi NOM --quete 421 --etage 1 [--vraie-fin 245,254]
  … --quete 425 --etage 14 --boss barba [--nb 4] [--ta]

A prend la quête « Joinable », les autres le rejoignent. Étage : une part des monstres est vaincue ensemble, tous ouvrent le même
terminal en même temps, puis A choisit « Disconnect VR link ». Pendant que A est au Labo, les autres continuent de vaincre des monstres ;
A revient, et les consoles doivent être d'accord. Puis B fait de même (phase 380 : au GC, seul le premier joueur peut partir). Arène (--boss) : le boss est vaincu pour de vrai (barba366, gryphon367) ; ensuite
seulement le terminal apparaît. --fois 4 : C et D partent aussi. --diff 3 : partie en Ultimate, où « Enemy data » (photo « donnees-menu1 »)
doit donner les autres noms des monstres (phase 466, docs/dc/610). --ta : volume du TA pendant le combat et devant le terminal (32 Mo : mémoire non jugée)."""
import argparse
import contextlib
import importlib
import json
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
import gol365 as G  # noqa: E402
import joindre378 as J  # noqa: E402
import ep2_enligne  # noqa: E402
import multi  # noqa: E402
import pilote  # noqa: E402
import quatre370 as Q  # noqa: E402
import ta340 as TA  # noqa: E402
import temple359 as T  # noqa: E402
import terminal377 as T7  # noqa: E402
import terminaux379 as X  # noqa: E402
import tour416  # noqa: E402
import ultime442 as U  # noqa: E402
import visite  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from quete390 import EN_QUETE  # noqa: E402
from version import journal  # noqa: E402

BANCS = dict(gol="gol365", barba="barba366", gryphon="gryphon367")


def arriver(p, e):
    enligne.aller(p, e)
    T.sans_mort_subite(p)
    for _ in range(40):
        if T7.libre(p) >= 5:
            return
        p.bouton("A", apres=60)


def vaincus(p, e):
    return T.bilan(D.releve(p), e)


def ta_combat(k, quoi):
    for p in k.ps:
        v = struct.unpack("<I", p.lire(TA.ETAT + 0x268, 4))[0]
        p.w32(TA.ETAT + 0xC, 1)
        k.ta.append((round(v / TA.TA, 3), quoi, k.noms[p]))


def combattre(k, t, o, images):
    vide = 0
    for n in range(120):
        list(t.map(lambda p: images(p, 300), k.ps))
        d = [G.dragons(p) for p in k.ps]
        if o.ta:
            ta_combat(k, "combat")
        if n % 5 == 0:
            print("  combat", n, d, flush=True)
        vide = 0 if any(d) else vide + 1
        if n > 1 and vide >= 2:
            print("  boss vaincu au tour", n, flush=True)
            return
    raise Panne("boss toujours là")


def terminal(k, t, e):
    """Étiquette d'un terminal sans interrupteur, présent sur toutes les consoles."""
    for _ in range(30):
        v = [X.terminaux(p, e)[0] for p in k.ps]
        for lab in v[0]:
            if X.code(k.ps[0], lab) is None and all(lab in x for x in v):
                return lab
        list(t.map(lambda p: p.images(60), k.ps))
    raise Panne("pas de terminal commun")


def proteger(ps):
    """Ceux qui attendent ne sont soignés par personne ; en Ultimate, un Hildelt tue en quelques coups (doc 610)."""
    for p in ps:
        j = enligne.moi(p)
        p.lua(f"""local m = flycast.memory
          m.write16({j + U.PV_MAX}, 30000) m.write16({j + D.PV}, 30000) m.write16({j + D.EDK}, 100) m.write16({j + D.EDK_BONUS}, 100)""")


def jouer(o):
    c, classes, r = o.coeurs.split(","), o.classes.split(","), dict(quete=o.quete, etage=o.etage, nb=o.nb)
    m = importlib.import_module(BANCS[o.boss]) if o.boss else None
    images = getattr(m, "images", None) or getattr(m, "tranche", None)
    U.DIFF = enligne.HARD = multi.HARD = o.diff
    ep2_enligne.boutons = U.boutons
    k = Q.Banc(o.etage, o.atp)
    if o.ta:
        with tempfile.TemporaryDirectory() as d:
            Q.CODE_TA = TA.construire(pathlib.Path(d))
        pilote.CFG = pilote.CFG.replace("[config]\n", "[config]\nDreamcast.RamMod32MB = yes\n")
    verif = {}

    def dire(quoi, bon):
        verif[quoi] = bool(bon)
        print("BON  " if bon else "FAUX ", quoi, flush=True)
    with contextlib.ExitStack() as pile, ThreadPoolExecutor(4) as t:
        b = pile.enter_context(Partie(o.gdi, o.nom + "-b", None, c[1], serveur=True, console=1))
        a = pile.enter_context(Partie(o.gdi, o.nom + "-a", None, c[0], chez=b, console=2))
        autres = [b] + [pile.enter_context(Partie(o.gdi, f"{o.nom}-{n}", None, c[i], chez=b, console=i + 1)) for i, n in ((2, "c"), (3, "d"))[:o.nb - 2]]
        k.noms, k.serveur = dict(zip([a, *autres], "ABCD")), b.d
        try:
            Q.preparer(a, classes[0], o.atp)
            creer_ep2(a)
            b.ordre(f"cc $quest {9000 + o.quete}")         # A est seul connecté
            enligne.attendre(a, lambda: a.r32(EN_QUETE) and enligne.moi(a), "quête")
            a.images(500)
            tour416.avancer(a, 14, "intro", une_sur=14)
            for i, p in enumerate(autres, 1):
                Q.preparer(p, classes[i], o.atp)
                multi.rejoindre(p)
                enligne.attendre(p, lambda p=p: p.r32(EN_QUETE) and enligne.moi(p), "l'arrivant reçoit la quête")
                p.images(300)
                with contextlib.suppress(Panne):
                    tour416.avancer(p, 14, "intro", une_sur=14)
            k.ps = [a, *autres]
            points = None
            if o.boss:
                list(t.map(lambda p: enligne.aller(p, o.etage, 0), k.ps))
                combattre(k, t, o, images)
                list(t.map(lambda p: p.images(900), k.ps))  # fin du combat, quai d'arrivée
            else:
                list(t.map(lambda p: arriver(p, o.etage), k.ps))
                T.SANS_VAGUE.update(T.sans_vague(a, o.etage))
                points = T.arrets(a)
                proteger(k.ps)
                k.vider(t, points, 0.3)
            k.releves("après le combat")
            dire("accord après le combat", k.accord("après le combat"))
            r["vaincus"] = [vaincus(p, o.etage) for p in k.ps]
            print("  vaincus", r["vaincus"], "registres", [T7.registres(p) for p in k.ps], flush=True)
            lab = terminal(k, t, o.etage)
            vus = list(t.map(lambda p: X.utiliser(p, lab, "ensemble", lambda _k: 0), k.ps))
            dire(f"terminal {lab} ouvert et fini sur chaque console", all(x[0] for x in vus))
            dire(f"difficulté {o.diff} partout", all(p.r32(visite.DIFF) == o.diff for p in k.ps))
            if not o.ta:                                   # « Enemy data », photo du menu, premier monstre, puis « Cancel »
                X.utiliser(a, lab, "donnees", lambda m: 1 if m in (0, 1) else 0)
            dire("tous remarchent", all(v >= 5 for v in t.map(X.marche, k.ps)))
            if o.ta:
                q = X.terminaux(a, o.etage)[0][lab][0]
                x, y, z = struct.unpack("<3f", a.lire(q + D.POS, 12))
                list(t.map(lambda p: D.aller_sur(p, x, y + 1, z + 25, 60), k.ps))
                for p, v in zip(k.ps, t.map(lambda u: Q.vues_ta(u[1], x, y + 1, z + 25, u[0]), enumerate(k.ps))):
                    k.ta += [(w[0], "terminal", k.noms[p]) for w in v]
                a.photo("ta-terminal")
            else:
                for x in range(o.fois):
                    qui = k.ps[x % len(k.ps)]              # A d'abord, puis B
                    reste, n = [p for p in k.ps if p is not qui], k.noms[qui]
                    avant = vaincus(qui, o.etage)
                    proteger(reste)
                    X.utiliser(qui, lab, f"coupe{x}", lambda m: 3 if m == 0 else 1)
                    for p in k.ps:
                        p.photo(f"depart-{n}")
                    enligne.attendre(qui, lambda: qui.r32(enligne.ETAGE) == 0 and enligne.moi(qui), "retour au Labo", 30)
                    for _ in range(20):
                        qui.images(120)
                        if T7.libre(qui) >= 5:
                            break
                    qui.photo("labo")
                    proteger(reste)
                    dire(f"{n} au Labo, en quête, libre", qui.r32(EN_QUETE) and T7.libre(qui) >= 5)
                    dire(f"les autres restent à l'étage quand {n} part", all(p.r32(enligne.ETAGE) == o.etage and p.r32(EN_QUETE) and X.marche(p) >= 5 for p in reste))
                    if points:
                        k.ps = reste
                        k.vider(t, points, 0.3 + 0.2 * (x + 1))
                        for p in reste:                    # étage vidé : « All target area enemies destroyed… » attend un appui (doc 610)
                            p.bouton("A", apres=60)
                            p.bouton("A", apres=60)
                        k.ps = [p for p in k.noms if p in (qui, *reste)]
                    proteger(reste)
                    arriver(qui, o.etage)
                    proteger([qui])
                    D.aller_sur(qui, *struct.unpack("<3f", reste[0].lire(enligne.moi(reste[0]) + D.POS, 12)), 200)
                    dire(f"accord au retour de {n}", k.accord(f"{n} revenu"))
                    apres = vaincus(qui, o.etage)
                    dire(f"{n} : monstres vaincus gardés, et ceux des autres reçus {avant} -> {apres}", apres[0] >= avant[0] and apres == vaincus(reste[0], o.etage))
                    for y in range(3):                     # un appui peut se perdre : le joueur arrive d'à côté d'un combat
                        vu = X.utiliser(qui, lab, f"retour{x}", lambda _k: 0)[0]
                        if vu:
                            break
                        print("    ", n, ": pas de réponse au passage", y + 1, flush=True)
                    dire(f"{n} : le terminal répond encore", vu)
                # B part alors que le premier joueur n'est plus à l'étage : l'effet de départ vise celui-ci, en dur dans le script
                proteger(k.ps)
                X.utiliser(a, lab, "seul-a", lambda m: 3 if m == 0 else 1)
                enligne.attendre(a, lambda: a.r32(enligne.ETAGE) == 0 and enligne.moi(a), "A au Labo", 30)
                X.utiliser(b, lab, "seul-b", lambda m: 3 if m == 0 else 1)
                enligne.attendre(b, lambda: b.r32(enligne.ETAGE) == 0 and enligne.moi(b), "B au Labo, A absent", 30)
                list(t.map(lambda p: p.images(900), (a, b)))
                dire("A et B au Labo ensemble, libres", all(T7.libre(p) >= 5 and p.r32(EN_QUETE) for p in (a, b)))
                a.photo("labo-ensemble")
                list(t.map(lambda p: arriver(p, o.etage), (a, b)))
                dire("accord, tous revenus", k.accord("tous revenus"))
                if points is not None:
                    k.vider(t, T.arrets(a), 1.0)
                    dire("accord, étage vidé", k.accord("étage vidé"))
                if o.vraie_fin:
                    dire(f"vraie fin, registres {o.vraie_fin}", J.vraie_fin(k, t, o.etage, o.vraie_fin))
        except Exception as x:  # noqa: BLE001 — l'état des consoles est utile
            r["panne"] = repr(x)
            print("PANNE", repr(x), traceback.format_exc()[-1000:], flush=True)
            for p in k.noms:
                with contextlib.suppress(Exception):
                    p.photo("panne")
        r["serveur"] = journal(b, J.ERREURS)
    m = [x for x in k.memoire if x["tas"] is not None]
    pire = dict(refus=sum(x["refus"] for x in k.memoire), tas=min((x["tas"] for x in m), default=0), bloc=min((x["bloc"] for x in m), default=0))
    for q in dict.fromkeys(x[1] for x in k.ta):
        print("TA au plus,", q, max(x for x in k.ta if x[1] == q), "sur", sum(x[1] == q for x in k.ta), "relevés")
    print(*r["serveur"][:8], sep="\n")
    print("mémoire", pire, "non jugée" if o.ta else "")
    r.update(verif=verif, ta=k.ta, memoire=pire)
    (b.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str))
    ok = "panne" not in r and verif and all(verif.values()) and not r["serveur"]
    ok = ok and (max(k.ta)[0] <= 0.9 if o.ta else not pire["refus"] and pire["tas"] >= Q.CREUX and pire["bloc"] >= Q.BLOC)
    print("RÉUSSI" if ok else "RATÉ", o.quete, f"étage {o.etage}, {o.nb} consoles", [q for q, v in verif.items() if not v])
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--quete", type=int, required=True)
    ap.add_argument("--etage", type=int, required=True)
    ap.add_argument("--boss", choices=tuple(BANCS))
    ap.add_argument("--nb", type=int, default=2, choices=(2, 3, 4))
    ap.add_argument("--fois", type=int, default=2, help="déconnexions, A puis B")
    ap.add_argument("--diff", type=int, default=1, choices=(0, 1, 2, 3))
    ap.add_argument("--atp", type=int, default=3000)
    ap.add_argument("--classes", default="RAcaseal,FOnewm,RAcaseal,FOmar")
    ap.add_argument("--coeurs", default="6,7,8,9")
    ap.add_argument("--vraie-fin", type=lambda x: [int(i) for i in x.split(",")], default=[])
    ap.add_argument("--ta", action="store_true")
    return jouer(ap.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
