"""Position des placements d'origine par rapport au sol de la carte, c.rel (phase 158, lot A).

En jeu, un ennemi est posé sur le sol trouvé sous lui (entity_find_floor 8C052350 : départ 10 au-dessus, masque
0x15). hors_sol() cherche ce sol pour chaque placement, dans le repère de sa salle (set_entry_to_world_coords
8C09DF94) et avec le test du jeu (csn_under_test_cell_polys 8C011B94).
Mesure sur le disque d'origine : tous les ennemis ont un sol, sauf ceux de SANS_SOL ; pour les objets, c'est faux
(portes dans l'épaisseur des murs, déclencheurs dans le vide) : seuls les types d'AU_SOL, qu'un joueur touche ou
ramasse, sont contrôlés."""
import copy
import functools
import unittest

from common import EXE, functions, needs
from test_donnees_lecture import DISC, OBJETS, SOURCE, Sol, disque, table_creation, vers_monde
from test_donnees_placements import jeux, salles_de

# Objets que le joueur doit atteindre à pied. Absents d'AU_SOL : portes, grilles, décors, déclencheurs, lumières.
AU_SOL = {
    0x02: "TObjAreaWarpForest", 0x03: "TObjMapWarpForest", 0x19: "TObjWarpBoss", 0x1C: "TObjAreaWarpEnding",
    0x43: "TObjCityMainWarp", 0x45: "TObjCityMapWarp", 0x140: "TObjGoalWarpAncient", 0x141: "TObjMapWarpAncient",
    0x88: "TObjContainerBase2", 0x92: "TObjContainerAbeItem", 0x161: "TOContainerAncientItemCommon",
    0x162: "TOContainerAncientItemRare", 0x101: "TOKeyMachine01", 0x143: "TOKeyAncient03", 0x14D: "TOKeyAncient01"}

# Placements sans sol sur le disque d'origine, les mêmes en normal et en Ultimate.
SANS_SOL = {
    "forest01": {(0x44, 5, (-595, 18, -54))},            # un TObjEneBeast
    "forest02": {(0x88, 12, (341, 4, -89))},             # une boîte
    "cave03_02": {(0x88, 30, (123, 0, -847))},           # une boîte
    "boss02": {(0xC1, 1, (8, 9, -210))},                 # De Rol Le, placé hors du quai
}


@functools.lru_cache(None)
def sol(carte):
    return Sol(disque().lire(f"SCENE/{carte}C.REL"))


def hors_sol(placements, salles, s, masque=0x15):
    """Placements sans sol sous eux : [(type, salle, (x, y, z) du monde arrondi)]."""
    r = []
    for e in placements:
        x, y, z = vers_monde(salles[e.salle], e.pos)
        if s.sous(x, y + 10, z, masque) is None:
            r.append((e.type, e.salle, (round(x), round(y), round(z))))
    return r


def au_sol(j):
    return j.ennemis + [o for o in j.objets if o.type in AU_SOL]


@needs(EXE, SOURCE)
class Positions(unittest.TestCase):
    def test_noms_des_types(self):
        for t, classe in AU_SOL.items():
            noms = {functions()[table_creation(OBJETS, z)[t][0]][0] for z in range(18) if t in table_creation(OBJETS, z)}
            self.assertEqual(noms, {classe + "_create"}, hex(t))

    @unittest.skipIf(DISC, "exceptions du disque d'origine")
    def test_au_dessus_du_sol(self):
        """Ennemis, boîtes, clés et téléporteurs de chaque tirage ont un sol, sur la carte normale et l'Ultimate."""
        trouve, n = {}, 0
        for j in jeux().values():
            for c in j.cartes:
                n += len(au_sol(j))
                f = hors_sol(au_sol(j), salles_de(c), sol(c))
                if f:
                    trouve.setdefault(c, set()).update(f)
        self.assertGreater(n, 20000)
        attendu = {m + k: v for k, v in SANS_SOL.items() for m in ("map_", "map_a")}
        self.assertEqual(trouve, attendu)

    def test_mutations(self):
        """Un placement poussé hors de la salle, ou glissé sous le sol, est vu ; des salles tournées de 45° aussi."""
        j = next(j for j in jeux().values() if j.nom == "cave01_00_00")
        c = j.cartes[0]
        self.assertEqual(hors_sol(au_sol(j), salles_de(c), sol(c)), [])
        for axe, d in ((0, 5000.0), (2, -5000.0), (1, -60.0)):
            e = copy.copy(j.ennemis[0])
            p = list(e.pos)
            p[axe] += d
            e.pos = tuple(p)
            self.assertEqual(len(hors_sol([e], salles_de(c), sol(c))), 1, (axe, d))
        tourne = {k: v[:4] + (v[4] + 0x2000,) + v[5:] for k, v in salles_de(c).items()}     # 0x2000 = 45°
        self.assertGreater(len(hors_sol(au_sol(j), tourne, sol(c))), 10)
