"""Portes, interrupteurs et téléporteurs d'origine de PSO Ver.2 (phase 158, lot A).

Un étage a 256 drapeaux d'interrupteur. Des clés et des événements les posent ; des portes, grilles et ponts les
lisent. verrous() rend les portes qu'aucune clé ni aucun événement n'ouvre, teleporteurs() les destinations
fausses ; tous deux prennent un Jeu, donc aussi une quête (param pose : drapeaux que pose son script)."""
import copy
import unittest

from common import EXE, functions, needs
from test_donnees_lecture import DISC, EVT_POSE, OBJETS, SOURCE, Sol, disque, table_creation
from test_donnees_placements import jeux, tirages

# Clés : TOKey_init_switch_id 8C113340, drapeau = param4 si 0 <= param4 < 0x100
CLES = {0x81: "TObjDoorKey", 0x84: "TLazerFenceSw", 0x90: "TOKeyGenericSw", 0xC0: "TOKeyCave01",
        0x101: "TOKeyMachine01", 0x142: "TOKeyAncient02", 0x143: "TOKeyAncient03", 0x14D: "TOKeyAncient01"}
# Portes à un drapeau : TODoorBase_init_lock_params 8C0EF558 ; param4 < 0 ouverte, 0 à 0x100 suit le drapeau,
# au-delà fermée pour toujours
PORTES = {0xC2, 0xCE, 0x102, 0x144, 0x145, 0x146, 0x147, 0x148, 0x149, 0x8E, 0x1A0, 0x14E, 0x14F}
PORTES_4 = {0xC1: "TODoorCave01", 0x100: "TODoorMachine01"}     # 4 − param5 drapeaux à la suite
GRILLES = {0x82, 0x83, 0x96, 0x8F}                              # grilles laser et pont : param4
AIRES = {"TObjAreaWarpForest_create", "TObjGoalWarpAncient_create", "TObjWarpBoss03_create",
         "TObjCityMainWarp_create", "TObjAreaWarpEnding_create"}
SAUTS = {0x03, 0x45, 0x141}     # TObjMapWarpForest, TObjCityMapWarp, TObjMapWarpAncient : param1-3 = arrivée
BOSS = 0x19                     # TObjWarpBoss : étage fixé par la zone, drapeau = param5
# TObjWarpBoss_ctor : étage du boss d'après la zone
ETAGE_BOSS = {1: 0xB, 2: 0xB, 3: 0xC, 4: 0xC, 5: 0xC, 6: 0xD, 7: 0xD, 8: 0xE, 9: 0xE, 10: 0xE}
# Trame du jeu : chaque étage mène au suivant, les boss ramènent en ville, sauf Vol Opt, qui ouvre les Ruines
SUITE = {0: 1, 1: 2, 2: 0xB, 3: 4, 4: 5, 5: 0xC, 6: 7, 7: 0xD, 8: 9, 9: 10, 10: 0xE, 0xB: 0, 0xC: 0, 0xD: 8, 0xE: 0}


def drapeaux_lus(o):
    """Drapeaux qu'il faut tous pour ouvrir cet objet."""
    t, (a, b, _) = o.type, o.p456
    if t == 0x80:                                        # TObjDoor
        return [a & 0xFF]
    if t in PORTES:
        return [a] if 0 <= a <= 0x100 else []
    if t in PORTES_4:
        return [a + k for k in range(4 - min(4, max(0, b)))] if 0 <= a <= 0x100 else []
    if t == 0x14A:
        return [min(0xFC, max(0, a)) + k for k in range(4)]
    if t == 0x14B:
        return [a, a + 1] if 0 <= a <= 0x100 else []
    if t in GRILLES:
        return [a]
    if t == BOSS:
        return [b] if 0 <= b <= 0xFF else []
    return []


def drapeaux_poses(j):
    s = {a[1] for v in j.evts for a in v.actions if a[0] == EVT_POSE}
    return s | {o.p456[0] for o in j.objets if o.type in CLES and 0 <= o.p456[0] < 0x100}


def verrous(j, pose=()):
    """{(type, rang, drapeau)} : objets verrouillés par un drapeau que rien ne pose."""
    p = drapeaux_poses(j) | set(pose)
    return {(o.type, o.rang, x) for o in j.objets if o.type != BOSS or j.zone
            for x in drapeaux_lus(o) if x not in p}                 # en ville, TObjWarpBoss n'a pas de verrou


def destinations(j):
    """Étages où mènent les téléporteurs d'étage de ce jeu : liste (rang, étage)."""
    t, r = table_creation(OBJETS, j.zone), []
    for o in j.objets:
        if o.type in t and functions()[t[o.type][0]][0] in AIRES:
            r.append((o.rang, o.p456[0]))
        elif o.type == BOSS:
            r.append((o.rang, ETAGE_BOSS.get(j.zone, 0xB) if j.zone else o.p456[0]))
    return r


def teleporteurs(j, sols=()):
    """Destinations fausses : étage hors de 0 à 0x11, ou arrivée d'un saut interne hors du sol.
    sols : un Sol par carte où ce jeu est chargé."""
    r = [f"objet {k} : étage {e}" for k, e in destinations(j) if not 0 <= e < 0x12]
    for o in j.objets:
        if o.type in SAUTS:
            x, y, z = o.p123                             # repère du monde
            for s in sols:
                h = s.sous(x, y + 10, z)
                if h is None or y - h > 20:
                    r.append(f"objet {o.rang} : arrivée {o.p123} sans sol")
    return r


# Grilles laser qui suivent un drapeau sans source : fermées pour toute la partie. Restes du disque d'origine.
SANS_SOURCE = {"machine02_01_01": {(0x82, r, 210) for r in (84, 88, 89, 90)},
               "machine02_02_01": {(0x82, r, 202) for r in (73, 74, 75)}}


@needs(EXE, SOURCE)
class Portes(unittest.TestCase):
    def test_noms_des_types(self):
        """Les numéros de type ci-dessus désignent bien les classes nommées, dans toutes les zones où ils existent."""
        vus = set()
        for z in range(18):
            t = table_creation(OBJETS, z)
            for n, classe in {**CLES, **PORTES_4, BOSS: "TObjWarpBoss"}.items():
                if n in t:
                    self.assertEqual(functions()[t[n][0]][0], classe + "_create", hex(n))
                    vus.add(n)
        self.assertEqual(len(vus), len(CLES) + len(PORTES_4) + 1)

    @unittest.skipIf(DISC, "exceptions du disque d'origine")
    def test_verrous(self):
        """Toute porte à interrupteur a une clé ou un événement pour chacun de ses drapeaux."""
        n = 0
        for j in jeux().values():
            n += sum(len(drapeaux_lus(o)) for o in j.objets)
            with self.subTest(j.nom):
                self.assertEqual(verrous(j), SANS_SOURCE.get(j.nom, set()))
        self.assertGreater(n, 2000)

    def test_destinations(self):
        sols = {}
        for j in jeux().values():
            with self.subTest(j.nom):
                for c in j.cartes:
                    if c not in sols:
                        sols[c] = Sol(disque().lire(f"SCENE/{c}C.REL"))
                self.assertEqual(teleporteurs(j, [sols[c] for c in j.cartes]), [])

    def test_trame(self):
        """Dans chaque tirage, un téléporteur mène à l'étage suivant."""
        for m, zones in tirages().items():
            for z, zone in enumerate(zones):
                for o, e, _ in (f for v in zone for f in v):
                    if z in SUITE:
                        self.assertIn(SUITE[z], {d for _, d in destinations(jeux()[o, e])}, (m, o))

    def test_etage_des_boss(self):
        """ETAGE_BOSS et SUITE disent la même chose pour les derniers étages de chaque région."""
        for z in (2, 5, 7, 10):
            self.assertEqual(ETAGE_BOSS[z], SUITE[z])


@needs(EXE, SOURCE)
class Mutations(unittest.TestCase):
    def copie(self, nom):
        return copy.deepcopy(next(j for j in jeux().values() if j.nom == nom))

    def test_cle_supprimee(self):
        """Pour chaque drapeau lu de trois zones : ôter sa source bloque au moins une porte."""
        for nom in ("forest01_01", "cave01_00_00", "ancient01_00_00"):
            j = self.copie(nom)
            lus = {x for o in j.objets for x in drapeaux_lus(o)}
            self.assertTrue(lus)
            for x in lus:
                k = copy.deepcopy(j)
                k.objets = [o for o in k.objets if not (o.type in CLES and o.p456[0] == x)]
                for v in k.evts:
                    v.actions = [a for a in v.actions if a != (EVT_POSE, x)]
                self.assertIn(x, {v[2] for v in verrous(k)}, (nom, x))
                self.assertEqual(verrous(k, pose={x}), set())   # le script d'une quête peut l'ouvrir

    def test_porte_deplacee(self):
        j = self.copie("cave01_00_00")
        o = next(o for o in j.objets if drapeaux_lus(o))
        libre = next(x for x in range(0x100) if x not in drapeaux_poses(j))
        o.p456 = (libre, o.p456[1], o.p456[2])
        self.assertTrue(verrous(j))

    def test_teleporteurs(self):
        j = self.copie("forest01_01")
        rang = destinations(j)[0][0]
        j.objets[rang].p456 = (0x12, 0, 0)
        self.assertEqual(teleporteurs(j), [f"objet {rang} : étage 18"])
        j = self.copie("ancient01_00_00")
        sols = [Sol(disque().lire(f"SCENE/{c}C.REL")) for c in j.cartes]
        o = next(o for o in j.objets if o.type in SAUTS)
        o.p123 = (o.p123[0] + 9000, o.p123[1], o.p123[2])
        self.assertIn("sans sol", teleporteurs(j, sols)[0])
