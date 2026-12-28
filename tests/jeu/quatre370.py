"""Phase 370 (docs/dc/568) : une zone de l'épisode 2 vidée à trois ou quatre consoles, arrivées en plein combat, chef éteint en route.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/quatre370.py IMAGE.gdi NOM [--etage 1] [--nb 4] [--atp 6000] [--chef eteint|part|reste]
      [--classes RAcaseal,FOnewm,RAcaseal,FOmar] [--coeurs 4,5,6,7]

A crée la partie et vide une part de l'étage. B, C et D rejoignent l'un après l'autre, puis viennent sur l'étage, pendant que ceux qui y
sont se battent. À 70 % des monstres, le chef (A) s'éteint, ou va en ville ; les autres finissent. Tous les coups sont ceux du jeu.
Comparées à chaque étape : toutes les consoles à la première (deux346.comparer). Mémoire et tampon des paquets : sonde370.
Le serveur vit avec la console B, qui ne s'éteint jamais."""
import argparse
import contextlib
import json
import math
import pathlib
import re
import struct
import sys
import tempfile
import threading
import traceback
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import campagne as C  # noqa: E402
import croises463  # noqa: E402
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import piege  # noqa: E402
import pilote  # noqa: E402
import sonde370 as S  # noqa: E402
import ta340 as TA  # noqa: E402
import temple359 as T  # noqa: E402
from echange427 import MOV2A, VERSION, objet  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from version import journal  # noqa: E402

C.DRAPEAUX.setdefault("FOmar", 0x85)
TAMPON_KO, TAMPON_MOTS = 0, (0x8C09CE88, 0x8C09CEDC, 0x8C09CF24, 0x8C09CF7C)
CODE_TA = None                                             # (code, entrée) de la sonde du TA avec --ta
CREUX, BLOC = 0x10000, 0x8000                              # règle du doc 542
BLOC_PERMIS = (11, 21)                                     # Fonds marins à quatre : bloc plus petit accepté, sans refus (doc 542 §5)


def preparer(p, classe, atp):
    """deux346.preparer, avec la classe voulue."""
    p.images(60)
    p.accelerer()
    enligne.menu_mode(p)
    p.accelerer(False)
    p.lua(f"flycast.memory.write16({VERSION}, {MOV2A})")
    for a in TAMPON_MOTS if TAMPON_KO else ():             # essai d'une autre taille, en mémoire seulement, avant la connexion qui le réserve
        assert p.r32(a) == S.TAILLE_TAMPON, f"tampon : {a:#x} = {p.r32(a):#x}"
        p.w32(a, TAMPON_KO << 10)
    f = C.fiche(p)
    C.classe(f, "FOmarl" if classe == "FOmar" else classe)  # la table d'EXP du jeu n'a que neuf classes
    C.niveau_exp(p, f, 200)
    C.classe(f, classe)
    C.niveau(f, 200, atp=atp, ata=1900, hp=1500, dfp=500)
    C.objets(f, [(objet("000100"), b"", True), objet("030000", 5)])
    C.poser_fiche(p, f)
    enligne.connexion(p, aide=True)
    piege.poser(p)
    S.poser(p)
    if CODE_TA:
        poser_ta(p)


def force(p, atp):
    """Attaque du joueur : celle de base, et celle que le jeu a calculée (+0x1AA), refaite seulement quand l'équipement change."""
    j = enligne.moi(p)
    p.lua(f"local m = flycast.memory m.write16({p.r32(j + 0x184)}, {atp}) m.write16({j + 0x1AA}, {atp})")


def poser_ta(p):
    """Sonde de volume du TA de ta340 (32 Mo de Flycast)."""
    for x, y in TA.EMISSION.items():
        p.w32(x, y)
    TA.poser_sonde(p, *CODE_TA)


def vues_ta(p, x, y, z, rang, plus=""):
    """Volume au plus du TA dans huit directions, joueur tenu devant (x, y, z), caméra derrière lui. [(part, direction, images)]
    plus : Lua joué aussi à chaque image (les PNJ tenus à côté, quete453)."""
    j, cam, r = enligne.moi(p), p.r32(TA.CAMERA_OBJ), []
    f = lambda v: struct.unpack("<I", struct.pack("<f", v))[0]  # noqa: E731
    for k in range(8):
        ang = k * 0x2000
        w = (f"m.write32({j + D.ANGLE},{ang}) m.write32({cam + 0x34},{ang + 0x8000 & 0xFFFF}) m.write32({j + D.POS},{f(x + 9 * rang - 13)}) "
             f"m.write32({j + D.POS + 8},{f(z)}) m.write16({j + D.PV}, m.read16({j + 0x198})) {plus}")
        p.lua(f"local m = flycast.memory; return function(k) {w} if k == {60 if not k else 30} then m.write32({TA.ETAT + 0xC}, 1) end "
              f"return k >= {75 if not k else 45} end", 60)
        v = struct.unpack("<176I", p.lire(TA.ETAT, 0x2C0))
        r.append((round(v[0x268 // 4] / TA.TA, 3), k, v[0x26C // 4]))
    return r


def coups_serveur(f):
    """{identifiant: [(total, drapeaux)]} des 6x0A reçus par le serveur, dans l'ordre. Le 6x0A porte aussi les drapeaux du monstre (+8)."""
    vus = {}
    for t in re.split(r"(?m)^(?=[A-Z] \d+ 20)", pathlib.Path(f).read_text(errors="replace")):
        if not re.match(r".*\[Commands\] Received from C-\d+.*command=(?:60|62|6C|6D|C9|CB) ", t):
            continue
        b = b"".join(bytes.fromhex(x.replace(" ", "")) for x in re.findall(r"(?m)^[0-9A-F]{4,8} \| ((?:[0-9A-F]{2} ){1,16})", t))
        i = 4
        while i + 4 <= len(b) and b[i + 1]:
            if b[i] == 0x0A and i + 12 <= len(b):
                e, _n, d, dr = struct.unpack_from("<HHHI", b, i + 2)
                vus.setdefault(e, []).append((d, dr))
            i += 4 * b[i + 1]
    return vus


def memes_drapeaux(ecarts, journal_serveur):
    """Coups croisés dont les drapeaux diffèrent aussi : si chaque côté a exactement le total et les drapeaux d'un des deux derniers 6x0A, seul
    le total reste à juger par la règle de quatre370."""
    lire, vus = lambda x: isinstance(x, tuple) and x[2]["degats"] != x[3]["degats"] and x[2]["drapeaux"] != x[3]["drapeaux"], None
    r = {}
    for paire, e in ecarts.items():
        l = []
        for x in e.get("ennemis", []):
            if lire(x):
                vus = coups_serveur(journal_serveur) if vus is None else vus
                if {(y["degats"], y["drapeaux"]) for y in x[2:4]} == set(vus.get(0x1000 + x[0], [])[-2:]):
                    x = (*x[:3], {**x[3], "drapeaux": x[2]["drapeaux"]}, *x[4:])
            l.append(x)
        r[paire] = {**e, "ennemis": l} if "ennemis" in e else e
    return r


def croises_simples(ecarts, releves, journal_serveur):
    """Ôte les coups croisés (doc 603) : même monstre, seuls les dégâts et les PV diffèrent, et les derniers 6x0A du serveur donnent
    exactement ces totaux. Rend les écarts qui restent et {identifiant: totaux} de ceux ôtés."""
    idx = {x[0] for e in ecarts.values() for x in e.get("ennemis", []) if isinstance(x, tuple) and {**x[2], "degats": 0} == {**x[3], "degats": 0}}
    env, vus = croises463.messages(journal_serveur, 0)[0] if idx else [], {}
    for i in idx:
        v = [r["ennemis"][i]["degats"] for r in releves]
        if croises463.croises(v, [(c, d) for c, e, d in env if e == 0x1000 + i]):
            vus[hex(0x1000 + i)] = v
    reste = {}
    for paire, e in ecarts.items():
        e = dict(e)
        if "ennemis" in e:
            e["ennemis"] = [x for x in e["ennemis"] if not (isinstance(x, tuple) and hex(0x1000 + x[0]) in vus)]
        if "vivants" in e:
            e["vivants"] = [x for x in e["vivants"] if not (x[1] == "pv" and x[0] in vus)]
        e = {k: v for k, v in e.items() if v}
        if e:
            reste[paire] = e
    return reste, vus


def sans_croises(ecarts, releves, journal_serveur):
    """croises_simples, avec deux cas de plus (phases 444 et 446, doc 576 §5) : drapeaux croisés avec le total (memes_drapeaux), et arrivant (le
    dernier de la liste) qui a copié l'état du chef, dont le total est l'avant-dernier. Pour lui : même règle sans l'arrivant, s'il a le total
    du chef et n'a encore jamais frappé ce monstre."""
    reste, vus = croises_simples(memes_drapeaux(ecarts, journal_serveur) if ecarts else ecarts, releves, journal_serveur)
    if not reste or len(releves) < 3:
        return reste, vus
    r2, v2 = croises_simples(reste, releves[:-1], journal_serveur)
    env = {(c, e) for c, e, _d in croises463.messages(journal_serveur, 0)[0]} if v2 else set()
    for i in v2:
        n = int(i, 16)
        if releves[-1]["ennemis"][n - 0x1000]["degats"] != releves[0]["ennemis"][n - 0x1000]["degats"] or (len(releves), n) in env:
            return reste, vus
    return r2, {**vus, **{i: [*x, "copié du chef"] for i, x in v2.items()}}


class Banc:
    def __init__(self, etage, atp):
        self.atp = atp
        self.ps, self.noms, self.etage = [], {}, etage     # consoles dans la partie
        self.pas, self.memoire, self.ta, self.nb = [], [], [], 0
        self.serveur = None                                # dossier de la console qui porte le serveur

    def releves(self, quoi):
        for p in self.ps:
            x = S.creux(p)
            self.memoire.append(dict(quoi=quoi, qui=self.noms[p], **x))
            print("     mémoire", self.memoire[-1], flush=True)

    def accord(self, quoi, essais=15):
        for k in range(essais):
            with ThreadPoolExecutor(4) as t:
                r = list(t.map(D.releve, self.ps))
            f = {}
            for p, x in zip(self.ps[1:], r[1:]):
                e, info = D.comparer(r[0], x)
                if e:
                    f[self.noms[self.ps[0]] + self.noms[p]] = e
            if not f:
                break
            list(map(lambda p: p.images(20), self.ps))
        f, vus = sans_croises(f, r, self.serveur / "serveur/newserv.log") if f and self.serveur else (f, {})
        x = dict(quoi=quoi, consoles=len(self.ps), attente=20 * k, bilans=[T.bilan(y, self.etage) for y in r], ecarts=f, **(dict(croises=vus) if vus else {}))
        self.pas.append(x)
        print("FAUTE" if f else "OK   ", {a: b for a, b in x.items() if a != "ecarts" or b}, flush=True)
        for i in {int(v[0], 16) for e in f.values() for v in e.get("vivants", [])}:
            for p, y in zip(self.ps, r):
                v = y["vivants"].get(i)
                print("       ", hex(i), self.noms[p], v and {**v, "drapeaux": hex(p.r32(v["o"] + D.DRAPEAUX)), "salle_j": p.lire(enligne.moi(p) + D.SALLE_J, 2).hex()},
                      y["ennemis"][i - 0x1000] if i - 0x1000 < len(y["ennemis"]) else None, i in y["vaincus"], flush=True)
        self.releves(quoi)
        return not f

    @contextlib.contextmanager
    def combat(self, quoi):
        """Ceux qui sont sur l'étage se battent sans arrêt pendant qu'un autre charge ; faibles, pour qu'il reste des monstres ensuite."""
        fin, faits = threading.Event(), {}

        def boucle(n, p):
            y = faits[self.noms[p]] = dict(coups=0, degats=0, arrets=0)
            try:
                points = T.arrets(p)[n::3]
                while not fin.is_set():
                    v = [i for i, x in D.releve(p)["vivants"].items() if not x["mort"]]
                    T.VUS.update(v)
                    if v:
                        d = D.frapper(p, v[n % len(v)], 200) or 0
                        y["coups"] += d > 0
                        y["degats"] += max(d, 0)
                    else:
                        points = points or T.arrets(p)
                        D.aller_sur(p, *points.pop(0), 20)
                        p.images(60)
                        y["arrets"] += 1
            except Exception as x:  # noqa: BLE001
                y["panne"] = repr(x)
        ts = [threading.Thread(target=boucle, args=x) for x in enumerate([p for p in self.ps if p.r32(enligne.ETAGE) == self.etage])]
        for p in self.ps:
            force(p, 400)
        for x in ts:
            x.start()
        try:
            yield
        finally:
            fin.set()
            for x in ts:
                x.join()
            for p in self.ps:
                force(p, self.atp)
            print(f"     combat pendant « {quoi} » :", faits, flush=True)
        if any("panne" in y for y in faits.values()):
            raise Panne(f"combat : {faits}")

    def tenus(self, x, y, z):
        return ""

    def mesurer_ta(self, t, ici):
        """Toutes les consoles au même endroit : devant le monstre le plus proche de l'arrêt, s'il y en a."""
        v = [x["pos"] for x in D.releve(self.ps[0])["vivants"].values() if not x["mort"]]
        if not v:
            return
        q = min(v, key=lambda c: math.dist(c, ici))
        list(t.map(lambda p: D.aller_sur(p, q[0], q[1] + 1, q[2] + 25, 60), self.ps))
        r = list(t.map(lambda x: vues_ta(x[1], q[0], q[1] + 1, q[2] + 25, x[0], self.tenus(q[0], q[1] + 1, q[2] + 25)), enumerate(self.ps)))
        pire = max((*max(y), self.noms[p]) for p, y in zip(self.ps, r))
        self.ta.append(dict(pt=q, monstres=len(v), pire=pire, vues=r))
        print("     TA", pire, len(v), "monstres ; au plus jusqu'ici", max(x["pire"] for x in self.ta), flush=True)

    def vider(self, t, points, jusque):
        """Tous ensemble, d'arrêt en arrêt, jusqu'à cette part des monstres."""
        for p in self.ps:
            T.sans_mort_subite(p)
        n = 0
        while points:
            x = points.pop(0)
            list(t.map(lambda p: D.aller_sur(p, *x, 40), self.ps))
            if CODE_TA and len(self.ps) == self.nb:
                self.mesurer_ta(t, x)
            coups = T.vider_ici(self.ps, t)
            m, total = T.bilan(D.releve(self.ps[0]), self.etage)
            n += 1
            if coups:
                print(f"     {len(self.ps)} consoles, {len(points)} arrêts restent : {coups} coups, {m} morts sur {total}", flush=True)
            if m >= jusque * total:
                break
            if coups and n % 8 == 0:
                self.accord(f"{m} morts")


def jouer(o):
    c, k, r = o.coeurs.split(","), Banc(o.etage, o.atp), dict(etage=o.etage, nb=o.nb, atp=o.atp, chef=o.chef, classes=o.classes)
    classes, k.nb = o.classes.split(","), o.nb
    global CODE_TA, TAMPON_KO
    TAMPON_KO = o.tampon
    if o.ta:
        with tempfile.TemporaryDirectory() as d:
            CODE_TA = TA.construire(pathlib.Path(d))
        pilote.CFG = pilote.CFG.replace("[config]\n", "[config]\nDreamcast.RamMod32MB = yes\n")
    with contextlib.ExitStack() as pile, ThreadPoolExecutor(4) as t:
        b = pile.enter_context(Partie(o.gdi, o.nom + "-b", None, c[1], serveur=True, console=1))
        a = pile.enter_context(Partie(o.gdi, o.nom + "-a", None, c[0], chez=b, console=2))
        autres = [b] + [pile.enter_context(Partie(o.gdi, f"{o.nom}-{n}", None, c[i], chez=b, console=i + 1)) for i, n in ((2, "c"), (3, "d"))[:o.nb - 2]]
        k.noms = dict(zip([a, *autres], "ABCD"))
        k.serveur = b.d
        try:
            preparer(a, classes[0], o.atp)
            (enligne.creer_partie if o.ep1 else creer_ep2)(a)
            r["carte"] = a.r32(D.VARIANTES + 8 * o.etage)
            print("     carte", r["carte"], flush=True)
            if o.carte is not None and r["carte"] != o.carte:  # le serveur la tire au sort : à relancer
                print("AUTRE CARTE", r["carte"])
                return 3
            enligne.aller(a, o.etage)
            k.ps = [a]
            T.SANS_VAGUE.update(T.sans_vague(a, o.etage))
            points = T.arrets(a)
            print("     arrêts", len(points), "sans vague", len(T.SANS_VAGUE), flush=True)
            k.vider(t, points, 0.1)
            for i, p in enumerate(autres, 1):
                n = k.noms[p]
                with k.combat(f"{n} rejoint la partie"):
                    preparer(p, classes[i], o.atp)
                    multi.rejoindre(p)
                    print("     tampon à l'arrivée", p.r32(S.TAMPON), flush=True)
                    k.memoire.append(dict(quoi=f"{n} rejoint la partie", qui=n, **S.creux(p)))
                    enligne.aller(p, o.etage)
                k.releves(f"{n} arrive")                    # ceux qui se battaient : l'arrivée et le changement d'étage
                k.ps.append(p)
                # le jeu ne crée une vague que près d'un joueur (doc 545) : l'arrivant rejoint les autres, puis on compare
                D.aller_sur(p, *struct.unpack("<3f", a.lire(enligne.moi(a) + D.POS, 12)), 200)
                k.accord(f"{n} sur l'étage")
                k.vider(t, points, 0.1 + 0.15 * i)
                k.accord(f"{len(k.ps)} consoles")
            for p in k.ps:
                p.photo("ensemble")
            k.vider(t, points, 0.7)
            k.accord("avant le départ du chef")
            if o.chef == "eteint":
                a.p.kill()
                a.p.wait()
                k.ps.remove(a)
                for _ in range(90):                        # le serveur met un moment à voir la coupure
                    if all(sum(bool(p.r32(D.visite.JOUEUR + 4 * n)) for n in range(4)) == o.nb - 1 for p in k.ps):
                        break
                    list(t.map(lambda p: p.images(60), k.ps))
                else:
                    raise Panne("départ du chef pas vu")
            elif o.chef == "part":
                enligne.aller(a, 0)
                k.ps.remove(a)
            k.accord("après le départ du chef")
            for i in range(3):
                k.vider(t, points, 1.0)
                if not T.restants(D.releve(k.ps[0]), o.etage):
                    break
                points = T.arrets(k.ps[0])
            if o.chef == "part":
                enligne.aller(a, o.etage)
                k.ps.append(a)
            k.accord("étage vidé")
            r["fin"], r["restants"] = k.pas[-1]["bilans"], T.restants(D.releve(k.ps[0]), o.etage)
            print("     fin", r["fin"], r["restants"], flush=True)
            for p in k.ps:
                p.photo("fin")
        except Exception as x:  # noqa: BLE001 — l'état des consoles est utile
            r["panne"] = repr(x)
            print("PANNE", repr(x), traceback.format_exc()[-900:], flush=True)
            for p, n in k.noms.items():
                if p.p.poll() is None and p.x.poll() is None:
                    with contextlib.suppress(Exception):
                        p.photo("panne")
                        if (piege.lu(p) or {}).get("spc", "ffffffff") != "ffffffff":
                            print("EXCEPTION", n, piege.lu(p), flush=True)
                            piege.memoire(p, p.d / "memoire.bin")
        r["pas"], r["memoire"], r["ta"] = k.pas, k.memoire, k.ta
        r["serveur"] = journal(b, r"Error (processing|in client)|Ignored error|not updated|Cannot load Episode 2|do not match|does not match")[:60]
        (b.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print(*r["serveur"][:12], sep="\n")
    m = [x for x in k.memoire if x["tas"] is not None]
    pire = dict(refus=sum(x["refus"] for x in k.memoire), tas=min((x["tas"] for x in m), default=None), bloc=min((x["bloc"] for x in m), default=None),
                tampon=max((x["tampon"] for x in k.memoire), default=None))
    print("mémoire au pire", pire)
    permis = o.nb == 4 and (o.etage, r.get("carte")) == BLOC_PERMIS
    ok = ("panne" not in r and not any(x["ecarts"] for x in k.pas) and len(set(map(tuple, r["fin"]))) == 1
          and not any(x[1] != hex(T.NID) for x in r["restants"]) and not any("Ignored" in x or "Error" in x for x in r["serveur"])
          and (not o.ta or k.ta and max(x["pire"] for x in k.ta)[0] <= (0.961 if o.etage == 7 else 0.9))
          and not pire["refus"] and pire["tas"] >= CREUX and (pire["bloc"] >= BLOC or permis) and pire["tampon"] < (o.tampon << 10 or S.TAILLE_TAMPON))
    print("RÉUSSI" if ok else "RATÉ", f"étage {o.etage}, {o.nb} consoles, chef : {o.chef},", len(k.pas), "comparaisons,", r.get("fin"))
    return not ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--etage", type=int, default=1)
    ap.add_argument("--carte", type=int, help="s'arrête (code 3) si le serveur tire une autre carte")
    ap.add_argument("--nb", type=int, default=4, choices=(2, 3, 4))
    ap.add_argument("--atp", type=int, default=6000)
    ap.add_argument("--chef", choices=("eteint", "part", "reste"), default="eteint")
    ap.add_argument("--classes", default="RAcaseal,FOnewm,RAcaseal,FOmar")
    ap.add_argument("--ta", action="store_true", help="mesure aussi le volume du TA, quand toutes les consoles sont là")
    ap.add_argument("--tampon", type=int, default=0, help="taille du tampon des paquets en Ko, posée en mémoire (essai)")
    ap.add_argument("--ep1", action="store_true", help="témoin : partie ordinaire de l'épisode 1")
    ap.add_argument("--coeurs", default="4,5,6,7")
    return jouer(ap.parse_args())


if __name__ == "__main__":
    sys.exit(main())
