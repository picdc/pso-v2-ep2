"""Placements d'origine de PSO Ver.2 : objets, ennemis, événements de chaque tirage de carte (phase 158, lot A).

structure(), semantique() et capacite() prennent des Jeu (octets) : ils servent aussi à une quête ou à une zone
nouvelle. structure() et capacite() n'admettent aucune exception ; les anomalies du disque que semantique() trouve
sont comparées par égalité exacte : une de plus ou une de moins fait échouer."""
import collections
import copy
import functools
import struct
import unittest

from common import EXE, needs
from test_donnees_lecture import (CARTES_NORMAL, CARTES_ULTIME, ENNEMIS, EVT_EFFACE, EVT_OBJETS, EVT_POSE, EVT_SUITE,
                                  EVT_VAGUE, EVT_VAGUE_STOP, OBJETS, SOURCE, DISC, Defaut, Jeu, disque,
                                  donnees_set, evenements, mot, noms_cartes, salles, table_creation)

# Tirages : map_variations_range_table_a (hors ligne) et _b (en ligne), 18 paires {variantes, fichiers}
TIRAGE_A, TIRAGE_B = 0x8C294238, 0x8C2942C8
MODES = {"OFF": TIRAGE_A, "OFFULTI": TIRAGE_A, "ON": TIRAGE_B, "ONULTI": TIRAGE_B}
OBJETS_MAX = 0xBA0              # load_object_set_file 8C186734 : nombre d'objets < 0xBA1 ; map_object_states 0xBA0
ENNEMIS_MAX = 0x5A8             # load_enemy_set_file 8C1868E8 : < 0x5A9
ETATS_ENNEMIS_MAX = 0xB50       # map_enemy_states : un état par ennemi et par enfant
FICHIER_MAX = 0x8000            # tampon de lecture set_file_buffer
TAS_EVENEMENTS = 0x8000         # set_event_heap_create 8C186FF8
ZONES_CHARGEES = 16             # les étages 0 à 15 sont chargés à la suite ; 16 et 17 (VS) par quête seulement
DECLENCHEUR = 0x08              # TObjEvtCollision : param4 = numéro d'événement


def ranges(mode, z):
    return mot(MODES[mode] + 8 * z), mot(MODES[mode] + 8 * z + 4)


def lire(d, nom):
    """Octets d'un fichier, b"" s'il manque : chargeur muet, zone sans ce placement."""
    return d.lire(nom) if nom in d else b""


@functools.lru_cache(None)
def tirages():
    """{mode: [zone][variante][fichier] = (objets, ennemis, d.dat)}, réduit à ce que le jeu peut tirer."""
    r = {}
    for m in MODES:
        s = donnees_set(disque().lire(f"SETDATATABLE{m}.REL"))
        r[m] = []
        for z in range(ZONES_CHARGEES):
            nv, nf = ranges(m, z)
            r[m].append([f[:nf] for f in s[z][:nv]])
    return r


@functools.lru_cache(None)
def jeux():
    """{(objets, ennemis): Jeu} de tous les tirages, plus la ville en bataille (_d) et en défi (_c1)."""
    d, r = disque(), {}
    for m in MODES:
        for z, zone in enumerate(tirages()[m]):
            for v, fichiers in enumerate(zone):
                cartes = sorted({noms_cartes(t, z)[v] for t in (CARTES_NORMAL, CARTES_ULTIME)})
                for o, e, _ in fichiers:
                    r[o, e] = Jeu(court(o, e), z, lire(d, f"SET/{o}O.DAT"), lire(d, f"SET/{e}E.DAT"),
                                  lire(d, f"SET/{e}.EVT"), cartes)
    for s in ("_D", "_C1"):
        n = "map_city00_00"
        r[n + s, n + s] = Jeu("city00_00" + s.lower(), 0, d.lire(f"SET/{n}O{s}.DAT"), d.lire(f"SET/{n}E{s}.DAT"),
                              b"", ("map_city00_00", "map_acity00_00"))
    return r


def court(o, e):
    a, b = o.removeprefix("map_"), e.removeprefix("map_")
    return b if a == b else f"{a}+{b}"


@functools.lru_cache(None)
def salles_de(carte):
    return salles(disque().lire(f"SCENE/{carte}N.REL"))


# ---------------------------------------------------------------------------------------------
# Vérificateurs
# ---------------------------------------------------------------------------------------------


def structure(j, salles_par_carte):
    """Fautes qui cassent le jeu. salles_par_carte : {carte: ids de salles} des cartes où ce jeu est chargé."""
    r = []
    for nom, liste, table in (("objet", j.objets, OBJETS), ("ennemi", j.ennemis, ENNEMIS)):
        types = table_creation(table, j.zone)
        for e in liste:
            if e.type not in types:
                r.append(f"{nom} {e.rang} : type {e.type:#x} sans entrée de création en zone {j.zone}")
            for c, ids in salles_par_carte.items():
                if e.salle not in ids:
                    r.append(f"{nom} {e.rang} : salle {e.salle} absente de {c}")
            if not all(abs(v) < 1e5 for v in e.pos):     # aussi faux pour NaN
                r.append(f"{nom} {e.rang} : position {e.pos}")
        if liste and len(liste) * liste[0].TAILLE > FICHIER_MAX:
            r.append(f"{nom}s : fichier plus grand que le tampon")
    for v in j.evts:
        if v.type != 1 or v.drapeaux:                    # 1 = TSetEvtDestroy, seule classe de 8C3254F0
            r.append(f"événement {v.id} : type {v.type}, drapeaux {v.drapeaux:#x}")
        if v.delai < 0:
            r.append(f"événement {v.id} : délai {v.delai}")
        for a in v.actions:
            if a[0] in (EVT_POSE, EVT_EFFACE) and a[1] >= 0x100:
                r.append(f"événement {v.id} : drapeau {a[1]:#x} hors des 256 de l'étage")
    return r


def semantique(j, lances=()):
    """Anomalies de logique {(genre, détail…)} : placements ou événements qui ne servent jamais.
    lances : événements que lance le script d'une quête (opcode B8, setevt)."""
    r = set()
    vagues = {(e.salle, e.vague) for e in j.ennemis}
    groupes = {(o.salle, o.groupe) for o in j.objets}
    ids = collections.Counter(v.id for v in j.evts)
    crees, faits = {(v.salle, v.vague) for v in j.evts}, set()
    lances = {o.p456[0] for o in j.objets if o.type == DECLENCHEUR} | set(lances)
    for v in j.evts:
        if ids[v.id] > 1:
            r.add(("événement en double", v.id))
        if (v.salle, v.vague) not in vagues:
            r.add(("événement sans ennemi", v.id))
        for a in v.actions:
            if a[0] == EVT_OBJETS:
                faits.add(a[1:])
                if a[1:] not in groupes:
                    r.add(("crée un groupe absent", v.id, a[1:]))
            elif a[0] in (EVT_VAGUE, EVT_VAGUE_STOP):
                crees.add(a[1:])
                if a[1:] not in vagues:
                    r.add(("crée une vague absente", v.id, a[1:]))
            elif a[0] == EVT_SUITE:
                lances.add(a[1])
                if a[1] not in ids:
                    r.add(("enchaîne un événement absent", v.id, a[1]))
    # vague 0 et groupe 0 : créés à l'entrée de la salle, sans événement
    r |= {("vague jamais créée",) + k for k in vagues if k[1] and k not in crees}
    r |= {("groupe jamais créé",) + k for k in groupes if k[1] and k not in faits}
    r |= {("événement jamais lancé", i) for i in ids if i not in lances}
    return r


def etats(j):
    """(objets, ennemis, états d'objets, états d'ennemis). Un placement prend un état, plus un par enfant :
    num_children de l'ennemi, sinon les drapeaux de sa CreationEntry."""
    to, te = table_creation(OBJETS, j.zone), table_creation(ENNEMIS, j.zone)
    eo = sum(1 + to[o.type][2] for o in j.objets)
    ee = sum(1 + (e.enfants or te[e.type][2]) for e in j.ennemis)
    return len(j.objets), len(j.ennemis), eo, ee


def capacite(etages):
    """Dépassements d'une partie. etages : pour chaque étage, la liste des Jeu qu'il peut tirer ; pire des cas."""
    r = []
    pire = [sum(max((etats(j)[k] for j in e), default=0) for e in etages) for k in range(4)]
    for nom, n, m in zip(("objets", "ennemis", "états d'objets", "états d'ennemis"), pire,
                         (OBJETS_MAX, ENNEMIS_MAX, OBJETS_MAX, ETATS_ENNEMIS_MAX)):
        if n > m:
            r.append(f"{nom} : {n} > {m}")
    return r


# ---------------------------------------------------------------------------------------------
# Anomalies du disque d'origine
# ---------------------------------------------------------------------------------------------

SANS_ENNEMI, JAMAIS_LANCE, DOUBLE = "événement sans ennemi", "événement jamais lancé", "événement en double"
VAGUE, GROUPE = "vague jamais créée", "groupe jamais créé"

# Restes de mise au point, sans plantage possible :
# - un événement sans ennemi à tuer joue son script dès qu'il est lancé (TSetEvtDestroy_run_task) ;
# - un événement jamais lancé ne coûte rien ;
# - une vague jamais créée : ces ennemis n'apparaissent pas en jeu ;
# - numéro en double : set_event_trigger 8C187390 lance le premier non encore joué ;
# - boss03 : les trois groupes sont créés par le code du combat (volopt_spawn_phase_object_groups) ;
# - visuallobby : groupe -1, objet laissé de côté.
ANOMALIES = {
    "ancient01_01_01": {(SANS_ENNEMI, 202), (VAGUE, 20, 3)},
    "ancient01_02_00": {(VAGUE, 32, 4)},
    "ancient02_01_00": {(SANS_ENNEMI, 312)},
    "ancient02_01_01": {(SANS_ENNEMI, 212), (SANS_ENNEMI, 4312), (JAMAIS_LANCE, 332), (VAGUE, 40, 6), (VAGUE, 43, 3)},
    "ancient02_02_01": {(VAGUE, 43, 3)},
    "ancient03_02_00": {(DOUBLE, 4221)},
    "ancient03_02_01": {(DOUBLE, 4221)},
    "boss03": {(GROUPE, 0, 1), (GROUPE, 0, 2), (GROUPE, 0, 3)},
    "cave01_01_01": {(SANS_ENNEMI, 311), (SANS_ENNEMI, 3112), (VAGUE, 31, 1), (VAGUE, 31, 3)},
    "cave01_02_00": {(SANS_ENNEMI, 504), (VAGUE, 50, 2)},
    "cave02_00_00": {(VAGUE, 35, 3)},
    "cave02_00_01": {(SANS_ENNEMI, 401), (SANS_ENNEMI, 4011)},
    "cave02_01_00": {(SANS_ENNEMI, i) for i in (401, 4011, 402, 4021)},
    "cave02_01_01": {(SANS_ENNEMI, i) for i in (2213, 401, 4011, 4012)} | {(JAMAIS_LANCE, 123)},
    "cave02_02_01": {(VAGUE, 30, 2)},
    "cave03_00_01": {(JAMAIS_LANCE, 612)},
    "cave03_01_00": {(VAGUE, 41, 4)},
    "cave03_01_01": {(JAMAIS_LANCE, 302), (JAMAIS_LANCE, 602), (JAMAIS_LANCE, 7114),
                     ("crée un groupe absent", 3012, (30, 1))},
    "cave03_02_00": {(SANS_ENNEMI, 402), (JAMAIS_LANCE, 402), (VAGUE, 40, 1)},
    "forest01_01": {(DOUBLE, 81)},
    "forest02_00": {(SANS_ENNEMI, 122), (VAGUE, 15, 6)},
    "forest02_01": {(JAMAIS_LANCE, i) for i in (151, 152, 153, 154)},
    "forest02_04": {("enchaîne un événement absent", 621, 622), (VAGUE, 11, 5), (VAGUE, 15, 6)},
    "machine01_01_00": {(JAMAIS_LANCE, 401), (JAMAIS_LANCE, 402)},
    "machine01_01_01": {(JAMAIS_LANCE, 401), (JAMAIS_LANCE, 402)},
    "machine01_02_01": {(JAMAIS_LANCE, i) for i in (511, 512, 513, 514)},
    "machine02_00_00": {(VAGUE, 70, 4)},
    "machine02_00_01": {(VAGUE, 30, 3)},
    "visuallobby": {(GROUPE, 1, -1)},
}
# Fichiers que le jeu cherche et ne trouve pas : lecture sautée (taille négative).
SANS_EVT = {0, 13, 15}                                   # ville, Vol Opt, salon : aucun événement
SANS_ENNEMIS = {15}                                      # salon
SANS_D = {("map_boss01", "D"), ("map_boss02", "D"), ("map_boss03", "D"), ("map_boss04", "D"), ("map_visuallobby", "D"),
          ("map_boss01", "AD"), ("map_boss02", "AD"), ("map_boss03", "AD"), ("map_visuallobby", "AD")}


def salles_par_carte(j):
    return {c: salles_de(c) for c in j.cartes}


@needs(EXE, SOURCE)
class Placements(unittest.TestCase):
    def test_tirages(self):
        """Chaque tirage possible est dans SetDataTable et dans la liste de cartes de sa zone ; ses fichiers existent."""
        d, manque, sans_d = disque(), [], set()
        for m, zones in tirages().items():
            for z, zone in enumerate(zones):
                nv, nf = ranges(m, z)
                if len(zone) != nv or any(len(f) != nf for f in zone):
                    manque.append((m, z, "table trop courte"))
                for t in (CARTES_NORMAL, CARTES_ULTIME):
                    if len(noms_cartes(t, z)) < nv:
                        manque.append((m, z, "cartes trop courtes"))
                for o, e, dd in (f for v in zone for f in v):
                    for nom, absente in ((f"SET/{o}O.DAT", False), (f"SET/{e}E.DAT", z in SANS_ENNEMIS),
                                         (f"SET/{e}.EVT", z in SANS_EVT)):
                        if (nom not in d) != absente:
                            manque.append((m, z, nom))
                    sans_d |= {(dd, s) for s in ("D", "AD") if f"{dd}{s}.DAT" not in d}
        self.assertEqual(manque, [])
        self.assertEqual(sans_d, SANS_D)

    def test_structure(self):
        """Types créables dans la zone, salles de la carte (normale et Ultimate), opcodes et drapeaux valides."""
        self.assertGreater(len(jeux()), 70)
        self.assertEqual({j.nom: f for j in jeux().values() if (f := structure(j, salles_par_carte(j)))}, {})

    def test_decors(self):
        """Fichiers d.dat et ad.dat : mêmes règles, avec la carte normale ou la carte Ultimate."""
        fautes, n = [], 0
        for dd, z, v in {(f[2], z, v) for zones in tirages().values() for z, zone in enumerate(zones)
                         for v, fichiers in enumerate(zone) for f in fichiers}:
            for s, t in (("D", CARTES_NORMAL), ("AD", CARTES_ULTIME)):
                carte = noms_cartes(t, z)[v]
                j = Jeu(dd + s, z, o=lire(disque(), f"{dd}{s}.DAT"))
                n += len(j.objets)
                fautes += [(j.nom, f) for f in structure(j, {carte: salles_de(carte)})]
        self.assertGreater(n, 1000)
        self.assertEqual(fautes, [])

    @unittest.skipIf(DISC, "exceptions du disque d'origine")
    def test_semantique(self):
        """Vagues, groupes et événements : exactement les anomalies connues du disque d'origine."""
        for j in jeux().values():
            with self.subTest(j.nom):                    # « X+X_off » : objets hors ligne, mêmes événements
                self.assertEqual(semantique(j), ANOMALIES.get(j.nom.split("+")[0], set()))
        self.assertLessEqual(set(ANOMALIES), {j.nom for j in jeux().values()})

    def test_capacite(self):
        """Pire tirage d'une partie entière (étages 0 à 15) sous les limites du code, dans les quatre modes."""
        for m, zones in tirages().items():
            etages = [[jeux()[o, e] for v in z for o, e, _ in v] for z in zones]
            self.assertEqual(capacite(etages), [], m)
            # 0x20 : alignement du tas ; un bloc de plus par fichier pour l'en-tête
            tas = sum(max(len(lire(disque(), f"SET/{e}.EVT")) + 0x3F & ~0x1F for v in z for _, e, _ in v)
                      for z in zones)
            self.assertLessEqual(tas, TAS_EVENEMENTS, m)


@needs(EXE, SOURCE)
class Mutations(unittest.TestCase):
    """Contre-épreuve : une casse dans une copie en mémoire est vue, et nommée."""

    @classmethod
    def setUpClass(cls):
        cls.j = next(j for j in jeux().values() if j.nom == "cave01_00_00")
        assert not structure(cls.j, salles_par_carte(cls.j)) and not semantique(cls.j)

    def setUp(self):
        self.j = copy.deepcopy(type(self).j)

    def vue(self, motif):
        f = structure(self.j, salles_par_carte(self.j))
        self.assertTrue(any(motif in x for x in f), f)

    def anomalie(self, genre):
        self.assertIn(genre, {a[0] for a in semantique(self.j)})

    def test_types(self):
        self.j.objets[3].type = 0x144                    # porte des Ruines dans les Grottes
        self.vue("sans entrée de création")
        self.setUp()
        self.j.ennemis[0].type = 0xC0                    # dragon dans les Grottes
        self.vue("sans entrée de création")

    def test_salles_et_positions(self):
        self.j.ennemis[5].salle = 999
        self.vue("salle 999 absente")
        self.setUp()
        self.j.objets[5].pos = (float("nan"), 0, 0)
        self.vue("position")

    def test_evenements(self):
        self.j.evts[0].type = 0
        self.vue("type 0")
        self.setUp()
        v = self.j.evts[0]
        v.actions.insert(0, (EVT_POSE, 0x100))
        self.vue("hors des 256")

    def test_semantique(self):
        j = self.j
        v = j.evts[0]
        j.ennemis = [e for e in j.ennemis if (e.salle, e.vague) != (v.salle, v.vague)]
        self.anomalie(SANS_ENNEMI)
        self.setUp()
        self.j.evts[0].actions.insert(0, (EVT_VAGUE, 1, 77))
        self.anomalie("crée une vague absente")
        for o in self.j.objets:
            if o.type == DECLENCHEUR:
                o.p456 = (99999, 0, 0)
        self.anomalie(JAMAIS_LANCE)
        self.setUp()
        del self.j.evts[0]
        self.anomalie(VAGUE)
        self.setUp()
        self.j.evts[1].id = self.j.evts[0].id
        self.anomalie(DOUBLE)
        self.setUp()
        self.j.evts[0].actions.insert(0, (EVT_OBJETS, 1, 77))
        self.anomalie("crée un groupe absent")
        self.setUp()
        self.j.evts[0].actions.insert(0, (EVT_SUITE, 77777))
        self.anomalie("enchaîne un événement absent")

    def test_capacite(self):
        zones = tirages()["ON"]
        etages = [[jeux()[o, e] for v in z for o, e, _ in v] for z in zones]
        j = copy.copy(self.j)
        j.objets = j.objets * 8
        self.assertTrue(capacite(etages + [[j]]))
        j = copy.copy(self.j)
        j.ennemis = j.ennemis * 8
        self.assertTrue(capacite(etages + [[j]]))

    def test_fichiers_coupes(self):
        d, nom = disque(), "SET/MAP_CAVE01_00_00"
        with self.assertRaises(Defaut):
            Jeu("x", 3, o=d.lire(nom + "O.DAT")[:-4])
        evt = bytearray(d.lire(nom + ".EVT"))
        prog = struct.unpack_from("<I", evt, 0)[0]
        evt[prog] = 2                                    # opcode sans traitant
        with self.assertRaises(Defaut):
            evenements(bytes(evt))
        with self.assertRaises(Defaut):                  # un événement de trop : la table entre dans les scripts
            evenements(evt[:8] + struct.pack("<I", 500) + evt[12:])
