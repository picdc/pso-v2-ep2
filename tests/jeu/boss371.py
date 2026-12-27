"""Phase 371 (docs/dc/569) : un boss de l'épisode 2 à trois ou quatre consoles, arrivées en plein combat, chef éteint avant la fin.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/boss371.py IMAGE.gdi NOM --boss gol|barba|gryphon|olga [--nb 4] [--atp 1300] [--faible 300]
      [--chef eteint|reste] [--coeurs 4,5,6,7] [--forme 2] [--meurt C] [--ta]

Bancs à deux repris : gol365, barba366, gryphon367, olga368 (combat, suite des actions du boss, jugement). A crée la partie et entre. B, C et D
rejoignent la partie puis l'arène, l'un après l'autre, pendant que les autres frappent (attaque « faible »). Tous frappent ensuite ; à mi-combat
A s'éteint. Jugé : la suite des actions de chaque console contre celle de B, les points du boss, le drapeau de fin, la mémoire, le serveur.
Phase 374 (docs/dc/580). --forme 2 : les autres n'arrivent qu'à la seconde forme d'Olga Flow. --meurt X : quand tous sont là, X n'est plus
soigné, le boss le tue ; un autre le ranime (6x33) ; tué encore, il rentre en ville par le menu du jeu, puis revient. --ta : volume du TA au
plus par tour, sur chaque console, caméra laissée au jeu."""
import argparse
import contextlib
import difflib
import importlib
import itertools
import json
import pathlib
import struct
import sys
import tempfile
import threading
import traceback
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import appel_local as L  # noqa: E402
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import gol365 as G  # noqa: E402
import multi  # noqa: E402
import piege  # noqa: E402
import pilote  # noqa: E402
import quatre370 as Q  # noqa: E402
import sonde370 as S  # noqa: E402
import ta340 as TA  # noqa: E402
import visite  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from version import journal  # noqa: E402

BANCS = dict(gol=None, barba="barba366", gryphon="gryphon367", olga="olga368")
ENVOI, REVERSER = 0x8C036BEC, 0x33                         # send_subcommand ; 6x33 : un joueur en ranime un autre


def mort(p):
    return bool(p.r32(enligne.moi(p) + D.DRAPEAUX) & D.MORT)


class Scene:
    """Un joueur tué, ranimé, tué encore, rentré en ville, revenu. Les autres se battent dans leurs propres fils."""

    def __init__(self, x, autres, s, noms, combat):
        self.x, self.autres, self.s, self.noms, self.combat = x, autres, s, noms, combat
        self.demande = threading.Event()                   # à l'aide : le premier des autres ranime x, dans son propre fil
        self.fin = threading.Event()
        self.ids = [p.r32(enligne.EMPLACEMENT) for p in (autres[0], x)]     # lus ici : un seul fil par console ensuite

    def boucle(self, q):
        while not self.fin.is_set():
            if q is self.autres[0] and self.demande.is_set():
                t = L.DONNEES + 0x40
                L.installer(q)
                w = struct.unpack("<2I", struct.pack("<BB3H", REVERSER, 2, *self.ids, 0))
                q.lua(f"local m = flycast.memory return function(k) m.write32({t}, {w[0]}) m.write32({t + 4}, {w[1]}) return true end", 30)
                L.appeler(q, ENVOI, t)
                self.demande.clear()
            self.s[q].extend(self.combat(q, 60))

    def tuer(self, quoi):
        x = self.x
        self.s[x].extend(G.tranche(x, 300))                 # au contact du boss d'abord
        n = len(self.s[x])
        self.s[x].extend(FRAPPE(x, 20000, True, True))
        if not mort(x):
            raise Panne(f"{self.noms[x]} n'est pas mort en 20000 images")
        print(f"   {self.noms[x]} {quoi}, {len(self.s[x]) - n} actions vues", flush=True)
        self.s[x].extend(FRAPPE(x, 150, False))
        x.photo("mort-" + quoi.replace(" ", "-"))

    def jouer(self):
        x = self.x
        self.tuer("tué")
        self.demande.set()
        for _ in range(20):
            self.s[x].extend(FRAPPE(x, 60, False))
            if not mort(x):
                break
        else:
            raise Panne("pas ranimé")
        print("   ranimé par", self.noms[self.autres[0]], flush=True)
        x.photo("ranime")
        self.tuer("tué encore")
        self.coupe = {p: len(self.s[p]) for p in (x, *self.autres)}
        for _ in range(40):                                # « Do you wish to return to Pioneer 2? » : NO est choisi d'abord
            if x.r32(visite.ETAGE) == 0:
                break
            x.bouton("UP", apres=10)
            x.bouton("A", apres=40)
        enligne.attendre(x, lambda: x.r32(visite.ETAGE) == 0 and enligne.moi(x) and not mort(x), "retour en ville", 100)
        x.images(300)
        x.photo("ville")
        enligne.aller(x, G.ARENE, 0)
        print("   revenu dans l'arène", flush=True)


def manques(sa, sb):
    """Actions vues d'un seul côté au milieu des actions communes : (côté, durée en images, action), de la plus ancienne à la plus récente."""
    u, v = ([x for x in s if x[1] == 0 and x[3] not in G.HORS] for s in (sa, sb))
    k = [[tuple(x[2:4]) for x in s] for s in (u, v)]
    ops = difflib.SequenceMatcher(None, *k, False).get_opcodes()
    communs = [i for i, y in enumerate(ops) if y[0] == "equal"]
    out = []
    for quoi, i1, i2, j1, j2 in ops[communs[0]:communs[-1]] if communs else ():
        for cote, s, m, n in (("premier", u, i1, i2), ("second", v, j1, j2)) if quoi != "equal" else ():
            out += [(cote, s[i + 1][0] - s[i][0], s[i][2], hex(s[i][3]), s[i][0]) for i in range(m, n)]
    return out


def juger_mort(r, sx, sb, cx, cb, ancien=False):
    """Le mort contre un autre : avant sa ville, puis depuis sa dernière démo d'entrée. Les fils ne s'arrêtent pas à la même image : on laisse
    quelques actions de plus d'un côté ou de l'autre à la coupure. ancien : le mort était dans l'arène avant l'autre."""
    k = max((i for i, y in enumerate(sx) if y[1] == 0 and y[3] == G.INTRO and i >= cx), default=cx)     # une démo brève passe entre deux tranches
    if k >= len(sx):
        return (0, "jamais revenu", 0, None, []), (0, "jamais revenu", 0, None, [])
    paires = [(sb[:cb + u], sx[:cx - v]) for v in range(4) for u in range(-4, 5) if cx - v > 0]
    essais = [G.juger("rejoint", r, *(y[::-1] if ancien else y)) for y in paires]          # le plus ancien des deux en premier
    avant = next((y for y in essais if y[1] is None and y[0]), essais[4])
    return avant, G.juger("rejoint", r, sb, sx[k:])


def jouer(o):
    if BANCS[o.boss]:
        importlib.import_module(BANCS[o.boss])                # change l'arène, le combat et le jugement de gol365
    global FRAPPE
    FRAPPE = sys.modules["barba366"].images if BANCS[o.boss] else G.tranche    # (console, images, frappe, vulnérable)
    if o.ta:
        with tempfile.TemporaryDirectory() as d:
            Q.CODE_TA = TA.construire(pathlib.Path(d))
        pilote.CFG = pilote.CFG.replace("[config]\n", "[config]\nDreamcast.RamMod32MB = yes\n")
    c, classes, r = o.coeurs.split(","), o.classes.split(","), dict(boss=o.boss, nb=o.nb, memoire=[], ecarts=[], ta=[])
    with contextlib.ExitStack() as pile, ThreadPoolExecutor(4) as t:
        b = pile.enter_context(Partie(o.gdi, o.nom + "-b", None, c[1], serveur=True, console=1))
        a = pile.enter_context(Partie(o.gdi, o.nom + "-a", None, c[0], chez=b, console=2))
        autres = [b] + [pile.enter_context(Partie(o.gdi, f"{o.nom}-{n}", None, c[i], chez=b, console=i + 1)) for i, n in ((2, "c"), (3, "d"))[:o.nb - 2]]
        noms = dict(zip([a, *autres], "ABCD"))
        s, ps, coupe = {p: [] for p in noms}, [a], None

        def memoire(quoi, qui):
            for p in qui:
                r["memoire"].append(dict(quoi=quoi, qui=noms[p], **S.creux(p)))
                print("     mémoire", r["memoire"][-1], flush=True)

        def ta(quoi):
            """Le plus grand volume depuis le dernier relevé, par console, et la phase du boss à cet instant-là (la dernière vue)."""
            for p in ps if o.ta else ():
                v = struct.unpack("<2I", p.lire(TA.ETAT + 0x268, 8))
                p.w32(TA.ETAT + 0xC, 1)
                r["ta"].append((round(v[0] / TA.TA, 3), v[1], noms[p], quoi, s[p][-1][3] if s[p] else None))

        def tour(n, k):
            for p, y in zip(ps, t.map(lambda p: G.tranche(p, 300), ps)):
                s[p].extend(y)
            d = [G.dragons(p) for p in ps]
            ta(k)
            r["ecarts"].append(max(G.ecart_pv(d[0], x) if G.ecart_pv(d[0], x) >= 0 else 9999 for x in d))
            print(f"  {k} {n:3}", d, "écart", r["ecarts"][-1], flush=True)
            return d
        try:
            Q.preparer(a, classes[0], o.atp)
            creer_ep2(a)
            enligne.aller(a, G.ARENE, 0)
            for i in range(3):
                tour(i, "A seul")
            while o.forme == 2 and 2 not in G.dragons(a):    # Olga Flow : A bat seul la première forme
                i += 1
                tour(i, "A seul")
                if i > 80:
                    raise Panne("seconde forme jamais vue")
            for i, p in enumerate(autres, 1):
                fin = threading.Event()

                def boucle(q):
                    while not fin.is_set():
                        s[q].extend(G.tranche(q, 120))
                for q in ps:
                    Q.force(q, o.faible)
                fils = [t.submit(boucle, q) for q in ps]
                try:
                    Q.preparer(p, classes[i], o.atp)
                    multi.rejoindre(p)
                    memoire(f"{noms[p]} rejoint la partie", [p])
                    enligne.aller(p, G.ARENE, 0)
                finally:
                    fin.set()
                    for f in fils:
                        f.result()
                memoire(f"{noms[p]} arrive", ps)
                r.setdefault("arrivees", {})[noms[p]] = {noms[q]: (len(s[q]), s[q][-1][0]) for q in ps if s[q]}      # où en était chaque suite
                ps.append(p)
                if not any(tour(i, f"{noms[p]} arrivé")):
                    raise Panne("boss vaincu avant que tous soient là : baisser --faible")
            memoire("tous là", ps)
            for p in ps:
                p.photo("ensemble")
            if o.meurt:
                x = next(p for p, n in noms.items() if n == o.meurt)
                scene = Scene(x, [p for p in ps if p is not x], s, noms, G.tranche)
                for q in ps:
                    Q.force(q, o.faible_scene)
                fils = [t.submit(scene.boucle, q) for q in scene.autres]
                try:
                    scene.jouer()
                finally:
                    scene.fin.set()
                    for f in fils:
                        f.result()
                memoire(f"{o.meurt} revenu", ps)
                ta("scène")
                x.photo("revenu")
            for p in ps:
                Q.force(p, o.faible if o.court else o.atp)
            vide = 0
            for n in range(o.court or o.tours):
                d = tour(n, "ensemble")
                if o.chef == "eteint" and coupe is None and (G.mi_combat(s[b]) or n >= o.avant):
                    coupe = {p: len(s[p]) for p in ps}
                    a.p.kill()
                    a.p.wait()
                    ps.remove(a)
                    print("   A s'éteint", flush=True)
                    continue
                vide = vide + 1 if not any(d) else 0
                if n > 1 and vide >= 2:
                    break
            r["fini"], r["tours"] = vide >= 2 or bool(o.court), n
            r["drapeau"] = [bool(o.court) or G.DRAPEAU in G.drapeaux(p) for p in ps]
            for p in ps:
                p.photo("fin")
            memoire("fin", ps)
            list(t.map(lambda p: enligne.aller(p, 0), ps))
        except Exception as x:  # noqa: BLE001 — l'état des consoles est utile
            r["panne"] = repr(x)
            print("PANNE", repr(x), traceback.format_exc()[-900:], flush=True)
            for p, n in noms.items():
                if p.p.poll() is None and p.x.poll() is None:
                    with contextlib.suppress(Exception):
                        p.photo("panne")
                        if (piege.lu(p) or {}).get("spc", "ffffffff") != "ffffffff":
                            print("EXCEPTION", n, piege.lu(p), flush=True)
                            piege.memoire(p, p.d / "memoire.bin")
        r["serveur"] = journal(b, r"Error (processing|in client)|Ignored error")[:40]
        r["suites"], r["coupe"] = {noms[p]: x for p, x in s.items()}, coupe and {noms[p]: n for p, n in coupe.items()}
        if o.meurt and "panne" not in r:
            r["coupe_mort"] = {noms[p]: n for p, n in scene.coupe.items()}
        (b.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    r["comparaison"] = {}
    if "panne" not in r:                                      # chaque arrivant contre B ; A contre B jusqu'à l'extinction
        r["comparaison"]["AB"] = G.juger("rejoint", r, s[a], s[b][:coupe[b]] if coupe else s[b])
        for p in autres[1:]:
            r["comparaison"]["B" + noms[p]] = G.juger("rejoint", r, s[b], s[p])
        if o.meurt:
            q = scene.autres[0]
            r["comparaison"].pop("AB" if o.meurt == "A" else "B" + o.meurt, None)
            for k, y in zip(("avant la ville", "au retour"), juger_mort(r, s[x], s[q], scene.coupe[x], scene.coupe[q], o.meurt == "A")):
                r["comparaison"][f"{noms[q]}{o.meurt}, {k}"] = y
    print("comparaison", *r["comparaison"].items(), sep="\n   ")
    for u, v in itertools.combinations(r["suites"], 2):
        for x in manques(r["suites"][u], r["suites"][v]):
            print(f"   manque entre {u} et {v} :", *x)
    m, e = [x for x in r["memoire"] if x["tas"] is not None], r["ecarts"]
    pire = dict(refus=sum(x["refus"] for x in r["memoire"]), tas=min((x["tas"] for x in m), default=None), bloc=min((x["bloc"] for x in m), default=None),
                tampon=max((x["tampon"] for x in r["memoire"]), default=None))
    r["pv_faux"] = [k for k in range(2, len(e)) if all(x > 600 for x in e[k - 2:k + 1])]
    if r["ta"]:
        for k in dict.fromkeys(x[3] for x in r["ta"]):
            print("TA au plus,", k, max(x for x in r["ta"] if x[3] == k), "sur", sum(x[3] == k for x in r["ta"]), "relevés")
    print("mémoire au pire", pire, "; écarts de points qui durent, aux tours", r["pv_faux"])
    print(*r["serveur"][:10], sep="\n")
    ok = ("panne" not in r and r["fini"] and all(r["drapeau"]) and not r["serveur"] and not r["pv_faux"] and all(x[1] is None and x[0] for x in r["comparaison"].values())
          and not pire["refus"] and pire["tas"] >= Q.CREUX and pire["bloc"] >= Q.BLOC and pire["tampon"] < S.TAILLE_TAMPON
          and (not o.ta or max(r["ta"])[0] <= 0.9))
    print("RÉUSSI" if ok else "RATÉ", o.boss, f"{o.nb} consoles, chef : {o.chef}, tours", r.get("tours"), "drapeau", r.get("drapeau"))
    return not ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--boss", choices=tuple(BANCS), required=True)
    ap.add_argument("--nb", type=int, default=4, choices=(2, 3, 4))
    ap.add_argument("--atp", type=int, default=1300)
    ap.add_argument("--faible", type=int, default=300, help="attaque pendant les arrivées")
    ap.add_argument("--avant", type=int, default=12, help="A s'éteint au plus tard à ce tour")
    ap.add_argument("--tours", type=int, default=90)
    ap.add_argument("--chef", choices=("eteint", "reste"), default="eteint")
    ap.add_argument("--forme", type=int, default=1, choices=(1, 2), help="Olga Flow : forme pendant laquelle les autres arrivent")
    ap.add_argument("--meurt", choices=tuple("ACD"), help="ce joueur est tué, ranimé, tué, puis revient de la ville")
    ap.add_argument("--court", type=int, default=0, help="les arrivées, puis tant de tours seulement : pour répéter un essai")
    ap.add_argument("--faible-scene", type=int, default=100, help="attaque pendant cette scène")
    ap.add_argument("--ta", action="store_true")
    ap.add_argument("--classes", default="RAcaseal,FOnewm,RAcaseal,FOmar")
    ap.add_argument("--coeurs", default="6,7,8,9")
    return jouer(ap.parse_args())


if __name__ == "__main__":
    sys.exit(main())
