"""Les 21 quêtes du disque jouées à blanc (phase 160, lot 6) : PYTHONPATH=tests python3 -m unittest test_quetes_jouees

Le vrai code charge le script et le placement d'une quête dans le vidage (joueur en ville), puis les images passent :
fils, fenêtres, menus, PNJ et objets tournent pour de vrai. L'essai appuie sur le bouton, choisit dans les menus, et lance
lui-même les fils que lanceraient un changement d'étage, un PNJ ou une zone. Ne vérifie que l'absence de faute, la fin
de quête et ce qui est rendu à la sortie. Sauté si le disque n'est pas là.
Pour un exécutable modifié (sans segment ajouté) : PSO_EXE_ESSAI=fichier devant la commande. Voir docs/dc/273-invariants-quetes.md."""
import os
import pathlib
import random
import struct
import unittest

import essais as E
import invariants_quetes as IQ
import test_donnees_quetes as D
from banc import ARENA, Banc
from common import EXE, needs
from invariants import Appel, noms
from invariants_quetes import A, BIN, BIN_N, COPIE, COUCHES, DAT, EN_QUETE, ETAGE, MODELES, QUETE, SOURCE as TYPE_SOURCE
from invariants_objets import Arret
from invariants_sauvegarde import _hw, origine, sdk
from test_donnees_lecture import SOURCE

DAT_IMAGE = ARENA + 0x8000
BIN_IMAGE = ARENA + 0x14000
ABSENT = _hw(0x000B, 0xE0FF)                             # TGStream_load_file : fichier absent (-1)
IMAGES, IMAGES_MAX = 40, 2500                            # par fil lancé ; par quête
ORDRE_DU_SCRIPT = {24}                                   # ces quêtes ne finissent pas si l'on suit l'ordre des étiquettes


def console():
    """Console avec l'exécutable d'origine, ou celui de PSO_EXE_ESSAI."""
    f = os.environ.get("PSO_EXE_ESSAI")
    if not f:
        return origine()

    def neuve():
        b = E.regler(Banc(pathlib.Path(f).read_bytes()))
        E.preparer(b, 0)
        return b
    return Appel(neuve(), (), neuve)


class Partie(IQ.Quete):
    def __init__(self, j, n, langue="E"):
        super().__init__(j, talons={sdk("gdFsChangeDir"): 0, noms()["TObjLoadGmPlNjReq_run_task"]: 0})
        b = self.b
        self.donnees, self.etages = D.quete(n, langue)
        b.poke(noms()["TGStream_load_file"], COPIE)
        b.poke(MODELES, D.disque().lire("NPCPLAYERCHAR.DAT"))
        self.dat = D.disque().lire(f"QUEST{n:02}_J.DAT")
        self.sortir()
        self.sans_quete = self.memoire()

    def tache(self, nom, *a):
        x = self(nom, *a, pas=3 * 10**7)
        self.image()
        return x.r[0]

    def entrer(self):
        """Comme game_mode_offline_start_quest 8C0E8134, sur la carte déjà chargée, une image entre deux étapes."""
        b, d = self.b, self.donnees.d
        b.poke(BIN_IMAGE, d + b"\xAA" * 0x400)
        b.w32(BIN, BIN_IMAGE), b.w32(BIN_N, len(d)), b.w32(TYPE_SOURCE, 2), b.w32(ETAGE, 0)
        self.q = self.tache("quest_script_create")
        self.regs = b.r32(self.q + 0x30)
        self.tache(0x8C1503C0)
        self("TQuestThread_run_task", self.fil(0), pas=3 * 10**7)
        b.w32(EN_QUETE, 1)
        b.poke(DAT_IMAGE, self.dat)
        b.w32(DAT, DAT_IMAGE)
        b.poke(noms()["TGStream_load_file"], ABSENT)     # étage pris dans les cartes ordinaires (quête 21) : pas de fichier
        self("quest_dat_load", pas=3 * 10**7)
        b.poke(noms()["TGStream_load_file"], COPIE)
        for f in ("object_sets_to_world_coords", "enemy_sets_to_world_coords"):
            self.tache(f)
        self.tache("floor_create_object_sets", 0), self.tache("floor_create_enemy_sets", 0)

    def sortir(self):
        """Fin de quête : ce que fait le jeu en quittant, puis les PNJ et objets de la ville s'en vont avec l'étage."""
        for o in self.taches():
            if self.est_pnj(o):
                self.b.w32(o + 4, self.b.r32(o + 4) | 1)
        self.image()
        for f in ("quest_session_reset", "set_events_free_all_wrap", "map_sets_clear", "quest_floor_handlers_reset"):
            self.tache(f)
        for o in self.fils():
            self.b.w32(o[0] + 4, self.b.r32(o[0] + 4) | 1)
        for _ in range(4):
            self.image()

    def est_pnj(self, o):
        try:
            return b"Npc" in self.b.peek(self.b.r32(o), 32).split(b"\0")[0]
        except ValueError:
            return False

    def attentes(self):
        """{fil: état} ; ne regarde que les enfants de la quête et de la scène (plus court que fils())."""
        b, out = self.b, {}
        for parent in (self.q, b.r32(COUCHES + 4)):
            o = b.r32(parent + 0x14)
            while o:
                if b.r32(o + 0x18) == IQ.FIL_VT:
                    out[o] = b.r32(o + 0xA4)
                o = b.r32(o + 0xC)
        return out

    def jouer(self, n, choix, fil=None):
        """n images au plus, moins si le fil finit ; choix() donne la ligne des menus. Vrai si la quête a désigné sa fin
        (R255 réussite, R253 échec)."""
        for f in range(n):
            if f % 2:
                vus = self.attentes()
                if fil and fil not in vus:
                    break
                for o in vus:
                    if vus[o] == 7:
                        self("TWindowMenu_set_cursor", self.b.r32(o + 0x30), choix())
            self.image(A * (f % 2))
        return 1 in (self.reg(255), self.reg(253))

    def explorer(self, graine):
        """Lance les gestionnaires d'étage, puis chaque fil que désignent PNJ, zones et script, en plusieurs tours. Rend
        l'étiquette qui finit la quête."""
        b, rng = self.b, random.Random(graine)
        etages = [e for e in struct.unpack("<18i", b.peek(IQ.ETAGES, 72)) if e != -1]
        autres = [e for e in self.donnees.entrees if e and e not in etages and e not in self.resultats()]
        if graine not in ORDRE_DU_SCRIPT:
            autres.sort()
        while self.images < IMAGES_MAX:
            for e in etages + autres:
                if self.jouer(IMAGES, lambda: rng.randrange(3), self.fil(e)):
                    return e
            etages = []
        return None

    def vider(self):
        """Sortie de quête puis changement d'étage : tout ce que portent les listes de tâches s'en va. Rend la mémoire libre."""
        self.sortir()
        self("TMainTask_tl_delete_children", IQ.RACINE, pas=3 * 10**7)
        return self.memoire()


@needs(EXE, SOURCE)
class QuetesJouees(unittest.TestCase):
    def test_quetes_jouees(self):
        propre = Partie(console(), 1).vider()
        numeros = D.numeros()
        self.assertEqual(len(numeros), 21)
        for n in numeros:
            with self.subTest(quete=n):
                j = console()
                try:
                    p = Partie(j, n)
                    p.entrer()
                    self.assertIn(p.resultats()[1], (250, 251), "étiquette de réussite")
                    fin = p.explorer(n)
                    self.assertIsNotNone(fin, "la réussite n'est plus atteinte")
                    self.assertEqual((p.reg(255), p.reg(253)), (1, 0))
                    reussite = p.fil(p.resultats()[1])   # lancé par le guichet de la guilde
                    p.jouer(300, lambda: 0, reussite)
                    self.assertNotIn(reussite, p.attentes(), "le fil de réussite ne finit pas")
                    libre = p.vider()
                    self.assertEqual((p.b.r32(QUETE), p.b.r32(EN_QUETE), p.fils(), p.resultats()), (0, 0, [], (-1,) * 4))
                    self.assertEqual(libre, propre, "mémoire perdue")
                except Arret:
                    pass
                self.assertEqual(j.fautes, [])


if __name__ == "__main__":
    unittest.main()
