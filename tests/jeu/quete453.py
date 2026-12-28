"""Phase 453 (docs/dc/593) : banc en ligne d'une quête servie par newserv à la V2.5 (tools/dc/quest452.py), à une ou deux consoles.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/quete453.py IMAGE.gdi NOM --quete 421 [--nb 1|2] [--arrivee] [--coeurs 12,13] [--sortie DIR]

Le newserv d'essai a les 24 quêtes de quest452 (q9000+n), chacune dans le dossier de sa quête GC. Pour une quête :
1. A crée la partie (épisode 2, ligne « Ver.2 Episode 2 » ; q124 : épisode 1). B la rejoint (--nb 2).
2. Menu : au guichet, A jusqu'à la liste des catégories (A2 envoyé par le serveur, lu dans son journal) ; la catégorie du dossier
   est choisie à son rang, puis la quête 9000+n à son rang dans la liste suivante. Visible = présente dans la liste envoyée.
3. Prise : départ de la quête sur toutes les consoles, introduction passée.
4. Chaque étage du .dat servi (sauf 0) : toutes les consoles y vont, marchent ; mémoire relevée (sonde370) à chaque étage.
   --avant drapeau52 (phase 455) : drapeau 0x52 (Gal Gryphon vaincu) posé d'abord par la fonction du jeu ; q222 le demande.
5. Fin comme au doc 540 : registre 255 posé, retour à l'étage 0, guichet ; récompense = mésètas en plus, ou quête finie.
--arrivee (doc 584, quêtes « Joinable ») : B ne rejoint qu'après la première moitié des étages, quête en cours ; il doit la recevoir.
--pnj N (phase 466, doc 610) : un joueur et N PNJ ($npc) ; à chaque étage, combats jusqu'à --part des monstres.
--ta : volume du TA (seuil 0,9). Seul : tous les étages parcourus sans combattre (phase 446). Avec --pnj : en combat, PNJ tenus à côté.
Règle mémoire (doc 542) : creux du tas >= 65 536, plus grand bloc >= 32 768, 0 refus. Serveur : 0 « Ignored error ».
Flycast sans fenêtre, dans un espace réseau vide (pilote) ; identités inventées (base-essai)."""
import argparse
import contextlib
import json
import math
import pathlib
import re
import struct
import sys
import tempfile
import traceback
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parents[1]
sys.path[:0] = [str(ICI), str(REPO / "tools")]
import banc_gc_dc as B  # noqa: E402
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import piege  # noqa: E402
import pilote  # noqa: E402
import quatre370 as Q  # noqa: E402
import sonde370 as S  # noqa: E402
import ta340 as TA  # noqa: E402
import temple359  # noqa: E402
import tour390 as T  # noqa: E402
import tour416  # noqa: E402
import tours348  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from quete390 import EN_QUETE, entites, nom  # noqa: E402
from quetes_v25 import envois, liste  # noqa: E402
from version import journal  # noqa: E402

SERVI = 9000
REGISTRES = tour416.REGISTRES
MESETA = 0xC20                                             # TObjPlayer.meseta (butin438)
VARIANTE = 0x8C45C908                                      # variante de l'étage chargé (quete341)
EP1 = {124}                                                # phase 456 : et toute quête servie en V25Episode 1 (json_servi)
LIBRE = {124}                                              # AvailableIf du GC (événement 3) : compte sans conditions de quête ;
#                                                            phase 456 : toute quête servie avec un AvailableIf
# Phase 455 (doc 595) : étages de scène. q239 : les étages 5 à 8 sont une même scène (Rappies), qui envoie d'office à l'étage 16 à sa fin
# (go_floor). Comme au GC (Dolphin) : on n'y va qu'une fois, A jusqu'au départ vers 16. Les visiter tous laisse des scènes en attente,
# qui renvoient à 16 au retour au Labo (vu aussi au GC).
SCENES = {239: {5: 16}}                                    # {quête: {étage de la scène: étage d'arrivée}}
MEMES = {239: {6, 7, 8}}                                   # étages de la même scène, laissés
# Quêtes sans fin au guichet (phase 455, comparé au GC) : leur gestionnaire de succès (set_qt_success) ne donne ni mésètas ni drapeau
# (q216 : r128 = 4 ; q239 : un message du PNJ 0xE2), et leur PNJ du guichet se tait quand le registre 255 vaut 1. La fin de q216 est
# un questionnaire après l'événement des couples. Le banc passe au guichet, mais n'y attend rien : « fin » vaut « sans objet ».
# Phase 446 : q229 et q232 (plage), set_qt_success vide au GC ; q488 (boutique du Labo), pas de set_qt_success du tout.
# q211 : pas de comptoir de la Guilde (rôle 4) au Labo de la quête, au GC non plus ; le score se donne à un PNJ.
SANS_FIN = {216, 239, 219, 229, 232, 488, 211}                                 # phase 456 : q219, boutique de Gallon (comme q204) : aucune fin
# Phase 446 : quête à compagnons. Les scènes du Labo se jouent avant de changer d'étage : registre du script, puis (bit posé, où aller pour
# lancer la scène, appuis après le bit). Sans elles, les compagnons manquent, le script compte la mission perdue et renvoie à l'étage 0.
QUEST_DATA = 0x8C4EC020                                    # TQuestData ; +0xAC : script chargé
SCENE_DEPART = {230: (120, ((1, None, 10), (2, (-40.0, 0.0, 160.0), 120), (4, (-2020.0, 0.0, 0.0), 200)))}
RETOUR = {235: 70, 236: 70, 203: 160}                                         # appuis au retour : l'exposé du Chef, sauté au départ, vient alors
ERREURS = r"Error (processing|in client)|Ignored error|Failed to index|not updated|Cannot load Episode 2|do not match|does not match"


def places(ps, noms, dep, r, f):
    """Phase 447 (doc 614) : place de chaque joueur à l'arrivée, départ du script le plus proche, puis chemin fait au stick."""
    for p in ps:
        e, a = ecart(p, dep), place(p)
        loin = 0
        for axe in ("LEFT", "RIGHT", "UP", "DOWN"):        # contre un mur dans un sens, libre dans un autre
            i, v = (0, -32000 if axe == "LEFT" else 32000) if axe in ("LEFT", "RIGHT") else (1, -32000 if axe == "UP" else 32000)
            p.lua(f"""return function(k) flycast.input.setAxis(1, {i + 1}, k < 40 and {v} or 0) return k >= 50 end""", 30)
            b = place(p)
            loin = max(loin, ((a[0] - b[0]) ** 2 + (a[2] - b[2]) ** 2) ** .5)
        r["places"].append(dict(etage=f, qui=noms[p], pos=[round(v) for v in a], depart=e, bouge=round(loin)))
        print("     place", r["places"][-1], flush=True)


def quests():
    """{numéro GC: (dossier, catégorie au menu, étages)} : liste de quest452, catégories de config.example.json, étages du .dat."""
    sys.path.insert(0, str(REPO / "tools" / "dc"))
    import quest452 as K
    import pilote
    cfg = (pilote.NEWSERV / "newserv/system/config.example.json").read_text()
    noms = dict(re.findall(r'\[0x[0-9a-fA-F]+, "([^"]+)", "([^"]+)"', cfg))
    out = {}
    for n in K.LIST:
        d = K.served_dir(n)
        dat = (pilote.NEWSERV / f"newserv/system/quests/{d}/q{SERVI + n}-dc.datd").read_bytes()
        out[n] = (d, noms[d], sorted({f for _k, f, _b in K.zone144.parse_dat(dat)} - {0}))
    return out


def json_servi(dossier, n):
    import pilote
    return json.loads((pilote.NEWSERV / f"newserv/system/quests/{dossier}/q{SERVI + n}.json").read_text())


def nouveaux(srv, deja, cmd):
    return liste(envois(srv, deja), cmd)


def menu(a, srv, n, cat, r):
    """Guichet de A : catégorie, puis quête, chacune à son rang dans la liste envoyée par le serveur."""
    g = tour416.cherche(a, "Cloakroom")
    r["guichet"] = list(struct.unpack("<3f", a.lire(g + tour416.POS, 12)))
    tour416.devant(a, g)
    a.photo("g0")
    deja = len(envois(srv))
    for k in range(10):                                    # bienvenue, « Quests »… jusqu'à la liste des catégories
        a.bouton("A", apres=90)
        cats = nouveaux(srv, deja, 0xA2)
        if cats:
            break
    else:
        raise Panne("guichet : aucune liste de catégories")
    a.images(60)
    a.photo("g1-texte")
    a.bouton("A", apres=120)                               # la liste arrive avec le texte « We can assist… » : un appui de plus
    a.photo("g1-categories")
    r["categories"] = [x[1] for x in cats.values()]
    ids = [i for i, (_m, nm) in cats.items() if nm == cat]
    if not ids:
        raise Panne(f"catégorie « {cat} » absente : {r['categories']}")
    rang = list(cats).index(ids[0])
    for _ in range(rang):
        a.bouton("DOWN", apres=20)
    deja = len(envois(srv))
    a.bouton("A", apres=120)
    for _ in range(10):
        qs = nouveaux(srv, deja, 0xA2)
        if qs:
            break
        a.images(60)
    else:
        raise Panne(f"catégorie « {cat} » : aucune liste de quêtes")
    a.images(90)
    a.photo("g2-quetes")
    r["liste"] = {i: x[1] for i, x in qs.items()}
    r["visible"] = SERVI + n in qs
    if not r["visible"]:
        raise Panne(f"q{SERVI + n} absente de « {cat} » : {r['liste']}")
    for _ in range(list(qs).index(SERVI + n)):
        a.bouton("DOWN", apres=20)
    a.images(30)
    a.photo("g3-choix")


def meseta(a):
    j = enligne.moi(a)
    return a.r32(j + MESETA) if j else None


def finir(a, srv, r):
    """Après le registre 255 et le retour à l'étage 0 : chaque guichet « Cloakroom », le plus proche de celui du menu d'abord, A jusqu'à
    une récompense (mésètas en plus), un drapeau de quête posé (journal du serveur) ou la fin de la quête ; B pour sortir sinon."""
    a.w32(enligne.moi(a) + MESETA, 1000)                   # fiche au plafond (999 999) : la récompense ne se verrait pas
    r["meseta_avant"] = 1000
    deja = len(journal(srv, r"Setting quest flag"))
    gs = sorted((o for o in entites(a) if "Cloakroom" in nom(a, o)),
                key=lambda o: sum((x - y) ** 2 for x, y in zip(struct.unpack("<3f", a.lire(o + tour416.POS, 12)), r["guichet"])))
    r["essais_fin"], r["recompense"], r["drapeaux_fin"] = [], False, []
    for i, g in enumerate(gs[:3]):
        tour416.devant(a, g)
        for k in range(14):
            a.bouton("A", apres=80)
            if k % 4 == 0:
                a.photo(f"fin{i}-{k:02}")
            m = meseta(a)
            if not a.r32(EN_QUETE) or (m or 0) > 1000:
                break
        a.images(300)
        r["meseta_apres"] = meseta(a)
        r["drapeaux_fin"] = [x.split(" - ")[-1] for x in journal(srv, r"Setting quest flag")[deja:]]
        r["recompense"] = (r["meseta_apres"] or 0) > 1000
        r["essais_fin"].append(dict(guichet=i, pos=[round(v) for v in struct.unpack("<3f", a.lire(g + tour416.POS, 12))], meseta=r["meseta_apres"], en_quete=a.r32(EN_QUETE), drapeaux=len(r["drapeaux_fin"])))
        print("     fin", r["essais_fin"][-1], flush=True)
        if r["recompense"] or r["drapeaux_fin"] or not a.r32(EN_QUETE):
            return
        for _ in range(5):
            a.bouton("B", apres=40)


def seule(n):
    """La quête servie n'est proposée qu'à un joueur seul (AvailableIf du .json)."""
    f = next((pilote.NEWSERV / "newserv/system/quests").glob(f"*/q{SERVI + n}.json"), None)
    return bool(f) and "V_NumPlayers == 1" in json.loads(f.read_text()).get("AvailableIf", "")


def prendre(a, ps, t):
    """A sur la quête choisie : A jusqu'au départ, sur toutes les consoles ; introduction passée."""
    for k in range(12):
        a.bouton("A", apres=90)
        if k < 4:
            a.photo(f"g4-offre-{k}")
        if a.r32(EN_QUETE):
            break
    list(t.map(lambda p: enligne.attendre(p, lambda: p.r32(EN_QUETE) and enligne.moi(p), "départ de la quête"), ps))
    list(t.map(lambda p: p.images(400), ps))
    list(t.map(lambda p: tour416.avancer(p, 14, "intro", une_sur=7), ps))
    if not all(p.r32(EN_QUETE) for p in ps):
        raise Panne("pas en quête")


def scene_depart(ps, n, r):
    """Scènes du départ d'une quête de SCENE_DEPART : le joueur va au rendez-vous, puis A jusqu'à la fin de la scène."""
    num, pas = SCENE_DEPART[n]
    for p in ps:
        lu = lambda: p.r32(p.r32(REGISTRES) + 4 * num)                      # noqa: B023, E731
        for bit, ou, apres in pas:
            if ou:
                w = " ".join(f"m.write32({enligne.moi(p) + tour416.POS + 4 * i},{struct.unpack('<I', struct.pack('<f', v))[0]});" for i, v in enumerate(ou))
                p.lua(f"local m = flycast.memory; return function(k) {w} return k >= 20 end", 30)     # tenu : le décor repousse sinon
            for k in range(150):
                if lu() & bit:
                    break
                p.bouton("A", apres=50)
            for m in range(apres):
                p.bouton("A", apres=50)
                if m % 40 == 0:
                    p.photo(f"scene-{bit}-{m:03}")
            r.setdefault("scene_depart", []).append(dict(bit=bit, appuis=k, registre=hex(lu()), etage=p.r32(enligne.ETAGE)))
            print("     scène du départ", r["scene_depart"][-1], flush=True)
        p.images(200)
        p.photo("scene-depart-fin")


def sans_surveillance(p, r):
    """q230 : le fil qui déclare la mission perdue quand un compagnon manque tourne tant que r145 vaut 1. Le banc change d'étage sans les
    compagnons (le script les emmène par ses téléporteurs) : le test devient « tant que r145 vaut 0 », en mémoire seulement."""
    d, motif = p.r32(p.r32(QUEST_DATA) + 0xAC), bytes([0x02, 0x2D, 0x91, 1, 0, 0, 0])
    b = b"".join(p.lire(d + i, 0x1000) for i in range(0, 0x20000, 0x1000))
    if b.count(motif) != 1:
        raise Panne(f"q230 : {b.count(motif)} fils de surveillance dans le script")
    a = d + b.index(motif) + 3
    p.lua(f"flycast.memory.write8({a}, 0)")
    r["surveillance_suspendue"] = hex(a)


def departs(dossier, n):
    """[(x, z, angle)] des set_player_start_position (76, ou F8D9 : 76 joueur en registre) du script servi, registres posés par leti."""
    import quest452 as K
    q = K.quest216.Quest((pilote.NEWSERV / f"newserv/system/quests/{dossier}/q{SERVI + n}-dc-{'e' if n != 210 and n != 295 else 'j'}.bind").read_bytes())
    f = K.zone144.op_formats((REPO / "decomp/build/baserom.bin").read_bytes())
    code, v, out = bytes(q.code), {}, []
    for _at, op, x in K.quest216.disasm(code, q.labels, K.full_formats(f), K.data_spans(code, q.labels, f)):
        if op == 0x09:
            v[x[0]] = x[1] - (x[1] >> 31 << 32)
        base = x[1] if op == 0x76 else v.get(x[2]) if op in (0xF8D9, 0x1D9) and x[0] == 0x76 else None
        if base is not None and all(base + k in v for k in range(4)):
            out.append((v[base], v[base + 2], v[base + 3]))
    return out


def place(p):
    return struct.unpack("<3f", p.lire(enligne.moi(p) + tour416.POS, 12))


def ecart(p, dep):
    """(rang, écart) du départ du script le plus proche du joueur, dans le plan."""
    x, _y, z = place(p)
    return min(((k, round(((x - a) ** 2 + (z - b) ** 2) ** .5)) for k, (a, b, _t) in enumerate(dep)), key=lambda y: y[1], default=None)


def marche(p, n=6):
    """Avance et tourne, PV tenus ; rend le plus d'ennemis vus."""
    ennemis = 0
    for _ in range(n):
        j = enligne.moi(p)
        p.lua(f"""local m=flycast.memory; return function(k) m.write16({j + B.DC['pv']}, 999)
          flycast.input.setAxis(1, 2, k < 150 and -32000 or 0); flycast.input.setAxis(1, 1, k >= 100 and k < 130 and 32000 or 0)
          return k >= 160 end""", 60)
        ennemis = max(ennemis, p.r32(T.DC_ENNEMIS))
    return ennemis


def aller(p, f, n=240, essais=3):
    """enligne.aller ; si l'étage ne vient pas (dialogue du script encore ouvert, choix), A une vingtaine de fois et on redemande."""
    for k in range(essais):
        try:
            enligne.aller(p, f, n)
            return k
        except Panne:
            if k == essais - 1:
                raise
            p.photo(f"bloque-{f:02}-{k}")
            tour416.avancer(p, 20, f"bloque-{f:02}-{k}", 60, 10)
    return essais


def arriver(b, r):
    """B rejoint la quête en cours : le serveur la lui envoie à l'arrivée ; introduction passée, comme les autres."""
    multi.rejoindre(b)
    enligne.attendre(b, lambda: b.r32(EN_QUETE) and enligne.moi(b), "quête reçue à l'arrivée")
    b.images(400)
    tour416.avancer(b, 14, "intro", une_sur=7)
    r["etapes"]["arrivee"] = bool(b.r32(EN_QUETE))
    releve(b, "B", "arrivée", r)


def releve(p, nom, quoi, r):
    x = S.creux(p)
    r["memoire"].append(dict(quoi=quoi, qui=nom, **x))
    print("     mémoire", r["memoire"][-1], flush=True)


PNJ = (10, 4, 20)                                          # ceux de scenes.py


class Seul(Q.Banc):
    """Un joueur et ses PNJ : ceux-ci gardés en vie et ramenés près de lui avant chaque mesure du TA."""

    def pnj(self):
        p = self.ps[0]
        return [x for x in (p.r32(enligne.JOUEUR + 4 * k) for k in range(1, 4)) if x]

    def tenus(self, x, y, z):
        """Les PNJ, en vie, aux places des joueurs 2 à 4 de la mesure à quatre (quatre370.vues_ta)."""
        f = lambda v: struct.unpack("<I", struct.pack("<f", v))[0]  # noqa: E731
        return " ".join(f"m.write16({o + 0x198}, 30000) m.write16({o + D.PV}, 30000) " + " ".join(
            f"m.write32({o + a}, {f(x + 9 * k - 13)}) m.write32({o + a + 4}, {f(y)}) m.write32({o + a + 8}, {f(z)})" for a in (D.POS, D.AVANT))
            for k, o in enumerate(self.pnj(), 1))

    def mesurer_ta(self, t, ici):
        n = len(self.ta)
        super().mesurer_ta(t, ici)
        if len(self.ta) > n:
            self.places()

    def places(self):
        p, lieu = self.ps[0], lambda o: struct.unpack("<3f", self.ps[0].lire(o + D.POS, 12))
        print("     PNJ à", [round(math.dist(lieu(o), lieu(enligne.moi(p)))) for o in self.pnj()], "du joueur à la fin de la mesure", flush=True)
        p.photo(f"ta-{self.etage:02}-{len(self.ta)}")


def seul(p, t, o, f, r):
    """Combats de l'étage, TA devant les monstres et au point d'arrivée. Rend les PNJ présents."""
    k = Seul(f, o.atp)
    k.ps, k.noms, k.nb, k.serveur = [p], {p: "A"}, 1, p.d
    x, y, z = struct.unpack("<3f", p.lire(enligne.moi(p) + D.POS, 12))
    for _ in range(4 if Q.CODE_TA else 0):                 # arène de boss : il bouge, plusieurs instants
        k.ta.append(dict(pt=(x, y, z), monstres=None, pire=(*max(Q.vues_ta(p, x, y, z, 0, k.tenus(x, y, z))), "A")))
        k.places()
    points = temple359.arrets(p)
    if points and temple359.bilan(D.releve(p), f)[1]:     # total de l'étage : à l'arrivée, il peut n'y avoir encore aucun monstre
        k.vider(t, points, o.part)
    r.setdefault("ta_pnj", {})[f] = [x["pire"] for x in k.ta]
    r.setdefault("vaincus", {})[f] = temple359.bilan(D.releve(p), f)
    return len(k.pnj())
def volume_ta(p, img, placements, f):
    """Volume du TA à un joueur (et les PNJ du script) : déclencheurs, monstres, objets, centres des salles ; huit directions par point.
    Les monstres des vagues passées restent en vie : le compte est celui d'un joueur qui ne tue rien."""
    v = p.r32(VARIANTE)
    carte = (TA.CARTES_QUETE.get(v) if f else "map_labo00_00") or next(m for l in range(1, len(img.table)) for w, _r, _n, _e, m in img.jeux(l) if w == v)
    salles, tris = TA.carte(img, carte)
    objets, ennemis = TA.placements_quete(placements, f)
    pos = lambda o: struct.unpack("<3f", p.lire(o + tour416.POS, 12))[::2]                   # noqa: E731
    note = round(TA.accord([TA.monde(salles[x[1]], *x[2:])[::2] for x in objets if x[1] in salles], [pos(o) for o in entites(p)]), 3)
    pts, vues, retours = TA.points(salles, tris, objets, ennemis), [], 0
    if v == 18:                                            # Olga Flow : la salle 2 (x = -10000) n'est vue qu'après la forme 1, tube détruit
        pts = [q for q in pts if q[0] > -5000]             # (doc 313) ; mesurée en combat, à quatre : 0,665 (doc 543)
    for q in pts:
        if p.r32(enligne.ETAGE) != f:                      # un déclencheur du script a changé d'étage
            retours += 1
            aller(p, f)
        ta, k, images = max(Q.vues_ta(p, q[0] + 13, q[1] + 1, q[2], 0))
        vues.append(dict(ta=ta, pt=q, dir=k, images=images, ennemis=p.r32(T.DC_ENNEMIS)))
    pire = max(vues, key=lambda x: x["ta"], default=None)
    if pire:
        x, y, z = pire["pt"]
        Q.vues_ta(p, x + 13, y + 1, z, 0)                  # revient au point, puis tient la pire direction pour la photo
        j, cam, ang = enligne.moi(p), p.r32(TA.CAMERA_OBJ), pire["dir"] * 0x2000
        w = " ".join(f"m.write32({j + tour416.POS + 4 * i},{struct.unpack('<I', struct.pack('<f', c))[0]})" for i, c in enumerate((x, y + 1, z)))
        p.lua(f"local m = flycast.memory; return function(k) {w} m.write32({j + Q.D.ANGLE},{ang}) "
              f"m.write32({cam + 0x34},{ang + 0x8000 & 0xFFFF}) return k >= 60 end", 60)
        p.photo(f"ta{f:02}")
    return dict(carte=carte, accord=note, points=len(pts), retours=retours, au_dela=[x for x in vues if x["ta"] >= 0.9], pire=pire,
                images_min=min((x["images"] for x in vues), default=0))


def jouer(o):
    c = o.coeurs.split(",")
    n = o.quete
    dossier, cat, etages = quests()[n]
    if o.etages:
        etages = [f for f in etages if f in o.etages]
    meta = json_servi(dossier, n)
    ep1, libre = n in EP1 or meta.get("V25Episode") == 1, n in LIBRE or "AvailableIf" in meta
    if o.ta:
        with tempfile.TemporaryDirectory() as d:
            Q.CODE_TA = TA.construire(pathlib.Path(d))
        pilote.CFG = pilote.CFG.replace("[config]\n", "[config]\nDreamcast.RamMod32MB = yes\n")
        img, placements = TA.Image(o.gdi), (pilote.NEWSERV / f"newserv/system/quests/{dossier}/q{SERVI + n}-dc.datd").read_bytes()
    dep = departs(dossier, n)
    r = dict(quete=n, servie=SERVI + n, nb=o.nb, departs=dep, places=[], dossier=dossier, categorie=cat, etages=etages, memoire=[], etapes={})
    with contextlib.ExitStack() as pile, ThreadPoolExecutor(4) as t:
        srv = a = pile.enter_context(Partie(o.gdi, o.nom + "-a", None, c[0], serveur=True, console=1))
        ps, noms = [a], {a: "A"}
        if o.nb == 2:
            b = pile.enter_context(Partie(o.gdi, o.nom + "-b", None, c[1 % len(c)], chez=a, console=2))
            ps.append(b)
            noms[b] = "B"
        try:
            for p in ps:
                Q.preparer(p, "RAcaseal" if p is a else "FOnewm", o.atp)
            if libre and not o.conditions:
                # phase 458 : tous les comptes (à deux, B sans cela : « not been unlocked for all players », et A
                # reprenait le menu jusqu'à la première quête de la première catégorie)
                lu = lambda: sorted(set(re.findall(r"Login: Account:([0-9A-F]{8})", (a.d / "serveur/newserv.log").read_text(errors="replace"))))  # noqa: E731
                enligne.attendre(a, lambda: len(lu()) >= len(ps), "comptes au journal du serveur")
                for compte in lu():
                    a.ordre(f"update-account {compte} flags=DISABLE_QUEST_REQUIREMENTS")
                r["compte_sans_conditions"] = len(lu())
            (enligne.creer_partie if ep1 else creer_ep2)(a)
            if o.avant == "drapeau52":                     # phase 455 : drapeau 0x52 posé par la fonction du jeu (q222)
                import drapeau455
                r["drapeau52"] = drapeau455.poser(a)
                print("     drapeau 0x52 (avant, après)", r["drapeau52"], flush=True)
                if not r["drapeau52"][1]:
                    raise Panne("drapeau 0x52 non posé")
            if o.arrivee:
                ps = [a]
            for p in ps[1:]:
                multi.rejoindre(p)
            for p in ps:
                releve(p, noms[p], "partie", r)
            for p in ps[1:]:
                tours348.au_guichet(a, p)
            menu(a, srv, n, cat, r)
            r["etapes"]["menu"] = True
            prendre(a, ps, t)
            if n in SCENE_DEPART:
                scene_depart(ps, n, r)
                sans_surveillance(a, r)
            envoyees = re.findall(r"Sending quest file chunk quest(\d+)\.bin:0", (a.d / "serveur/newserv.log").read_text(errors="replace"))
            r["quete_envoyee"] = envoyees[-1:] and int(envoyees[-1])
            if r["quete_envoyee"] != SERVI + n:            # phase 458 : une autre quête prise (refus, menu repris)
                raise Panne(f"quête envoyée {r['quete_envoyee']}, pas {SERVI + n}")
            r["etapes"]["prise"] = True
            places(ps, noms, dep, r, 0)
            for k in range(o.pnj):
                a.ordre(f"cc $npc {PNJ[k]} {k + 1}", 10)
                enligne.attendre(a, lambda k=k: a.r32(enligne.JOUEUR + 4 * (k + 1)), f"PNJ {k + 1} créé", 20)
                a.images(120)
            for p in ps:
                releve(p, noms[p], "quête commencée", r)
            if o.ta and not o.pnj:
                tour416.avancer(a, 120, "avant-ta", une_sur=30)       # la scène du départ doit être finie : bandes noires, volume faux
                r["ta"] = {0: volume_ta(a, img, placements, 0)}      # le Labo et les PNJ de la quête
                print("     TA", 0, r["ta"][0], flush=True)
            r["par_etage"] = {}
            scenes = SCENES.get(n, {})
            suite = [e for e in etages if e not in MEMES.get(n, set())]
            for i, f in enumerate(suite):
                if o.arrivee and i == len(suite) // 2:
                    arriver(b, r)
                    ps.append(b)
                x = r["par_etage"][f] = {}
                if f in scenes:                            # scène : A jusqu'au départ d'office vers l'étage suivant
                    for p in ps:
                        aller(p, f, 60)
                    x["scene"] = {}
                    for p in ps:
                        for k in range(200):                # scène longue : vagues à 960, 1260, 1710 images
                            if p.r32(enligne.ETAGE) == scenes[f] and enligne.moi(p):
                                break
                            p.bouton("A", apres=60)
                        p.images(300)
                        x["scene"][noms[p]] = dict(appuis=k, etage=p.r32(enligne.ETAGE))
                        p.photo(f"scene{f:02}")
                    print("     scène", f, x, flush=True)
                    if any(v["etage"] != scenes[f] for v in x["scene"].values()):
                        raise Panne(f"scène de l'étage {f} : pas d'arrivée d'office à l'étage {scenes[f]}")
                    continue
                for p in ps:
                    rep = aller(p, f)
                    x[noms[p]] = dict(reprises=rep, etage=p.r32(enligne.ETAGE), variante=p.r32(VARIANTE), objets=p.r32(T.DC_OBJETS),
                                      ennemis=p.r32(T.DC_ENNEMIS), en_quete=p.r32(EN_QUETE))
                    p.photo(f"etage{f:02}")
                places(ps, noms, dep, r, f)                # phase 447 : départ du script, et libre de bouger
                for p in ps:
                    x[noms[p]]["ennemis_vus"] = marche(p)
                if o.ta and not o.pnj:
                    r["ta"][f] = volume_ta(a, img, placements, f)
                    print("     TA", f, r["ta"][f], flush=True)
                for p in ps:
                    releve(p, noms[p], f"étage {f}", r)
                if o.pnj:
                    x["A"]["pnj"] = seul(a, t, o, f, r)
                    a.photo(f"pnj{f:02}")
                    releve(a, "A", f"étage {f}, après les combats", r)
                print("     étage", f, x, flush=True)
            r["etapes"]["etages"] = all(v["etage"] == (scenes[f] if f in scenes else f) for f, x in r["par_etage"].items()
                                        for v in (x["scene"].values() if f in scenes else x.values()))
            for p in ps if not o.r255_script else []:      # doc 540 : quête réussie, retour, guichet
                p.w32(p.r32(REGISTRES) + 4 * 255, 1)       # (--r255-script, phase 458 : r255 laissé au script)
            for p in ps:
                aller(p, 0, 600)
            r["pnj_fin"] = sorted({nom(a, o) for o in entites(a) if "Npc" in nom(a, o) or "Cloak" in nom(a, o)})
            for p in ps:
                tour416.avancer(p, RETOUR.get(n, 8), "retour", une_sur=4 if n not in RETOUR else 20)     # textes de fin dits d'office par le script, s'il y en a
            finir(a, srv, r)
            r["r255"] = a.r32(a.r32(REGISTRES) + 4 * 255)
            r["r255_b"] = b.r32(b.r32(REGISTRES) + 4 * 255) if o.nb == 2 else None
            r["en_quete_fin"] = [p.r32(EN_QUETE) for p in ps]
            r["etapes"]["fin"] = bool(r["drapeaux_fin"] or r["recompense"] or not r["en_quete_fin"][0])
            if n in SANS_FIN:
                r["fin_sans_objet"] = True                 # rien à attendre au guichet (voir SANS_FIN)
                r["etapes"]["fin"] = not r["drapeaux_fin"] and not r["recompense"]
            for p in ps:
                releve(p, noms[p], "fin", r)
            a.photo("fin")
        except Exception as x:  # noqa: BLE001 — l'état des consoles est utile
            r["panne"] = repr(x)
            print("PANNE", repr(x), traceback.format_exc()[-900:], flush=True)
            for p in ps:
                if p.p.poll() is None and p.x.poll() is None:
                    with contextlib.suppress(Exception):
                        p.photo("panne")
                        if (piege.lu(p) or {}).get("spc", "ffffffff") != "ffffffff":
                            r.setdefault("exceptions", {})[noms[p]] = piege.lu(p)
        r["serveur"] = journal(srv, ERREURS)[:60]
        r["dossier_partie"] = srv.d.name
    m = [x for x in r["memoire"] if x["tas"] is not None]
    r["pire"] = dict(refus=sum(x["refus"] for x in r["memoire"]), tas=min((x["tas"] for x in m), default=0),
                     bloc=min((x["bloc"] for x in m), default=0))
    r["ta_pire"] = max((x[0] for v in r.get("ta_pnj", {}).values() for x in v), default=None)
    r["memoire_ok"] = not r["pire"]["refus"] and r["pire"]["tas"] >= Q.CREUX and r["pire"]["bloc"] >= Q.BLOC
    r["serveur_ok"] = not any("Ignored" in x or "Error" in x or "Failed" in x for x in r["serveur"])
    r.setdefault("recompense", False)
    r["ok"] = ("panne" not in r and all(r["etapes"].get(k) for k in ("menu", "prise", "etages", "fin")) and r["memoire_ok"]
               and (not o.arrivee or r["etapes"].get("arrivee"))
               and (not o.pnj or all(x["A"].get("pnj") == o.pnj for x in r.get("par_etage", {}).values() if "A" in x))
               and (not (o.pnj and o.ta) or r["ta_pire"] is not None and r["ta_pire"] < 0.9)
               and r["serveur_ok"] and all(x["pire"] and x["pire"]["ta"] < 0.9 for x in r.get("ta", {}).values()))
    if o.sortie:
        o.sortie.mkdir(parents=True, exist_ok=True)
        (o.sortie / f"q{n}-{o.nb}{'a' if o.arrivee else ''}{f'p{o.pnj}' if o.pnj else ''}{'t' if o.ta else ''}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print(*r["serveur"][:12], sep="\n")
    if o.pnj:
        print("vaincus par étage", r.get("vaincus"))
    print("mémoire au pire", r["pire"])
    if o.pnj and o.ta:
        print("TA au plus", r["ta_pire"], {f: max(x[0] for x in v) for f, v in r["ta_pnj"].items() if v})
    print("RÉUSSI" if r["ok"] else "RATÉ", f"q{n} ({SERVI + n}), {o.nb} console(s), étages {etages}, récompense {r.get('recompense')}, fin {r['etapes'].get('fin')},",
          r.get("panne", ""))
    return 0 if r["ok"] else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--quete", type=int, required=True)
    ap.add_argument("--nb", type=int, default=1, choices=(1, 2))
    ap.add_argument("--arrivee", action="store_true", help="B rejoint la quête en cours")
    ap.add_argument("--atp", type=int, default=3000)
    ap.add_argument("--coeurs", default="12,13")
    ap.add_argument("--sortie", type=pathlib.Path)
    ap.add_argument("--conditions", action="store_true", help="garder les conditions du JSON servi (phase 458 : une quête seule doit manquer au menu à deux)")
    ap.add_argument("--r255-script", action="store_true", help="ne pas poser r255 = 1 avant le retour : la réussite vient du script (phase 458, q141)")
    ap.add_argument("--etages", type=lambda x: [int(y) for y in x.split(",")], help="seulement ces étages de la quête")
    ap.add_argument("--ta", action="store_true", help="volume du TA à chaque étage, à un joueur (moins de 0,9) ; avec --pnj, en combat et PNJ autour")
    ap.add_argument("--avant", choices=("drapeau52",), help="avant le menu : drapeau 0x52 posé par la fonction du jeu (phase 455, q222)")
    ap.add_argument("--pnj", type=int, default=0, choices=(0, 1, 2, 3))
    ap.add_argument("--part", type=float, default=0.6, help="--pnj : part des monstres de l'étage à vaincre")
    o = ap.parse_args()
    if o.pnj and o.nb != 1:
        ap.error("--pnj demande --nb 1")
    if o.arrivee and o.nb != 2:
        ap.error("--arrivee demande --nb 2")
    if o.nb > 1 and seule(o.quete):                        # phase 447 : le banc passe outre les conditions du menu
        ap.error(f"q{o.quete} ne se propose qu'à un joueur (AvailableIf)")
    return jouer(o)


if __name__ == "__main__":
    raise SystemExit(main())
