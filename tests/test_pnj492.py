"""Phase 492 (docs/dc/638-pnj-places-reservees.md) : places de l'équipe prises par les PNJ des scripts de quête ; le guichet les évite."""
import json
import os
import pathlib
import struct
import unittest

import test_guichet406
from common import REPO, tool
from test_code_machine import LOG, Script, log_entries, needs_build
from test_code_pnj import JOUEURS
from test_guichet406 import MOI, SEQ
from test_regles25x import man, src
from test_regles28x import machine

N = "guichet406"
QUEST_DATA, EN_QUETE, LANGUE, HL_ANNULER = 0x8C4EC020, 0x8C4ED300, 0x8C477C88, 0x8C159918
QD, ENTETE = MOI + 0x6000, MOI + 0x6200                  # TQuestData et en-tête de script, en mémoire libre du banc
NEWSERV = pathlib.Path(os.environ.get("PSO_NEWSERV", REPO.parent / "scratch" / "p160" / "newserv"))
SERVIES = NEWSERV / "newserv" / "system" / "quests"


class Outil(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.P = tool("pnj492")

    def test_masque(self):
        P = self.P
        o = lambda s: dict(slot=s)                                                  # noqa: E731
        self.assertEqual(P.masque([]), 0)
        self.assertEqual(P.masque([o(1), o(3)]), 0b1010)
        self.assertEqual(P.masque([o([0, 2])]), 0b0100)                             # place 0 : le joueur, jamais réservée
        self.assertEqual(P.masque([o(2), o(None)]), P.TOUTES)                       # inconnue : les trois
        self.assertEqual(P.masque([o(7)]), 0)
        self.assertEqual(P.fusion({19: 0b1010}, {19: 0b0010, 5: 0}), {19: 0b1010})

    def test_source(self):
        g = tool(N)
        self.assertEqual(src(N).count(g.TABLE), 1)
        t = g.source("joueur", {2: 0b1000, 1: 0b1010})
        self.assertIn("Place492 ext492_places[64] = {{1, 0xA}, {2, 0x8}, {0xFFFF, 0}};", t)
        self.assertNotIn(g.TABLE, t)
        self.assertIn("long ext407_niveau = 2;", g.source("modele"))
        with self.assertRaises(SystemExit):
            g.source("joueur", {n: 2 for n in range(1, 65)})

    def test_crochet(self):
        h = [x for x in man(N)["hooks"] if x["target"] == "ext408_annuler"]
        self.assertEqual([(x["at"], x["expect"]) for x in h], [("8C1597A0", "8C159918")])

    def test_opcodes(self):
        """Un opcode par entrée de NEW_OPS, arguments de même taille que son format."""
        q216 = tool("quest216")
        taille = {"I8": 1, "R_REG": 1, "W_REG": 1, "RW_REG": 1, "W_REG_TUPLE_FIXED": 1, "I16": 2, "I32": 4}
        ops = self.P.opcodes()
        self.assertEqual(sorted(o["Opcode"] for o in ops), sorted(q216.NEW_OPS))
        for o in ops:
            fmt = q216.NEW_OPS[o["Opcode"]][1]
            self.assertEqual(o["Flags"], 0x20)
            self.assertEqual([a["Type"] == "CSTRING" for a in o["Arguments"]], [c == "S" for c in fmt], o)
            self.assertEqual(sum(taille.get(a["Type"], 0) for a in o["Arguments"]),
                             sum({"B": 1, "W": 2, "L": 4, "S": 0}[c] for c in fmt), o)
        self.assertEqual(json.loads("".join(x for x in self.P.texte_opcodes().splitlines(True) if "//" not in x)
                                    .replace("0x00000020", "32").replace("0xF8", "0xf8").replace('"Opcode": 0x', '"Opcode": "')
                                    .replace(', "Flags"', '", "Flags"'))[0]["Names"], [ops[0]["Names"][0]])

    @unittest.skipUnless(SERVIES.is_dir(), "quêtes servies absentes")
    def test_servies(self):
        """SERVIES couvre les places de chaque quête servie par le newserv de test (PSO_NEWSERV)."""
        P = self.P
        t = P.fusion(P.table_servies(SERVIES, P.Contexte())[0])
        self.assertTrue(t)
        self.assertEqual({n: m & ~P.SERVIES.get(n, 0) for n, m in t.items() if m & ~P.SERVIES.get(n, 0)}, {})

    @unittest.skipUnless((NEWSERV / "newserv/system/tables/custom-quest-opcodes.json").exists(), "newserv absent")
    def test_newserv(self):
        """Le newserv de test connaît nos opcodes (sinon il lit la suite de leurs étiquettes comme des données)."""
        t = (NEWSERV / "newserv/system/tables/custom-quest-opcodes.json").read_text()
        for o in self.P.opcodes():
            self.assertIn(f'"Opcode": 0x{o["Opcode"]:04X}, "Flags": 0x00000020, "Names": ["{o["Names"][0]}"]', t)


@needs_build
class Menu(unittest.TestCase):
    """Le guichet sous qemu (talons de tests/test_guichet406.py) : quête en cours d'en-tête n° numero, table des places, joueurs."""

    @classmethod
    def setUpClass(cls):
        G = test_guichet406
        cls.noms = {G.MENU: "menu", G.AJOUT: "ligne", G.DEFIL: "", G.CURSEUR: "", G.FICHE: "fiche", G.FTEXTE: "description",
                    G.FERMER: "fermer", G.TEXTE: "texte", G.GUILDE: "guilde", G.LIBRE: "", G.CHAT: "envoi",
                    G.OUVRIR: "origine:ouvrir", G.LISTE: "origine:liste", G.ANNULER: "origine:annuler", G.NOM: "",
                    G.HL_OUVRIR: "hl:ouvrir", G.HL_LISTE: "hl:liste", HL_ANNULER: "hl:annuler", G.ENVOI: "6x69",
                    G.GAINS: "", G.PMT: "", G.RARE: ""}
        rend = {G.MENU: G.WIN, G.FICHE: G.WIN + 0x200, G.LIBRE: 1}
        cls.m, cls.sym = machine(N, {a: (rend.get(a, 0), a in (G.CHAT, G.FTEXTE)) for a in cls.noms})

    def preparer(self, t, quete, joueurs, table, numero, langue):
        y = self.sym
        for a, v in ((EN_QUETE, quete), (QUEST_DATA, QD), (QD + 0xAC, ENTETE), (ENTETE + 0x10, 1 | numero << 16),
                     (LANGUE, langue), (0x8C428D48, 0)):
            t.w32(a, v)
        for i, (n, m) in enumerate((*table, (0xFFFF, 0))):
            t.w32(y["ext492_places"] + 4 * i, n | m << 16)
        for i, k in enumerate(joueurs):                        # 1 : moi, 2 : humain, 3 : PNJ, 0 : libre
            t.w32(JOUEURS + 4 * i, k and MOI + 0x2000 * i)
            t.w32(MOI + 0x2000 * i + 0x308, k)

    def jouer(self, choix, entree="ext406_annuler", quete=1, joueurs=(1,), table=((2, 0b1000),), numero=2, langue=1):
        """Comme Menu.jouer de test_guichet406 ; rend (journal [(nom, r4)], commande envoyée, état, sortie)."""
        G = test_guichet406
        m, y, t = self.m, self.sym, Script()
        self.preparer(t, quete, joueurs, table, numero, langue)
        for a, v in ((MOI + 0x184, MOI + 0x1000), (MOI + 0x1018, 76), (y["ext406_phase"], 2), (y["ext406_menu"], 0xDEAD0000),
                     (SEQ + 0x34, 9), (SEQ + 0x3C, 9)):
            t.w32(a, v)
        t.call(y["ext408_ouvrir" if entree.startswith("ext408") else "ext406_ouvrir"], SEQ)
        for c, etat in [(0, 0), *choix]:
            t.w32(m.stub(G.CURSEUR) + 20, c)
            t.w32(G.WIN + 0x80, etat)
            t.call(y[entree], SEQ)
        t.dump(LOG, 0x4000)
        t.dump(y["ext406_commande"], 16)
        t.dump(SEQ + 0x24, 0x1C)
        t.dump(y["ext492_plein"], 20)
        *_r, log, cmd, seq, plein = m.run(t)
        noms = list(self.noms.values())
        j = [(noms[e[0]], e[1]) for e in log_entries(log) if noms[e[0]]]
        self.plein = struct.unpack("<5I", plein)
        return j, cmd.split(b"\0")[0], struct.unpack_from("<I", seq)[0], struct.unpack_from("<I", seq, 0x18)[0]

    def place(self, joueurs, table, quete=1, numero=2):
        t = Script()
        self.preparer(t, quete, joueurs, table, numero, 1)
        return self.m.run(t.call(self.sym["ext492_place"]))[0]

    def test_place(self):
        T = ((2, 0b1000), (1, 0b1010), (13, 0b1110))
        self.assertEqual(self.place((1,), T, numero=2), 2)                         # q602 : 3 à la quête
        self.assertEqual(self.place((1,), T, numero=1), 2)                         # Magnitude of Metal : 1 et 3
        self.assertEqual(self.place((1, 0, 3), T, numero=1), 0)                    # 2 prise, 1 et 3 à la quête
        self.assertEqual(self.place((1,), T, numero=13), 0)
        self.assertEqual(self.place((1,), T, numero=7), 3)                         # pas dans la table
        self.assertEqual(self.place((1,), T, numero=13, quete=0), 3)               # hors quête : pas de masque
        self.assertEqual(self.place((1, 0, 0, 3), T, numero=2), 2)
        self.assertEqual(self.place((1, 3, 3, 3), (), numero=2), 0)

    def test_en_ligne(self):
        """$npc N P pendant une quête ; $npc N hors quête, comme avant."""
        j, cmd, etat, _s = self.jouer([(1, 2), (0, 2)])
        self.assertEqual((cmd, etat), (b"$npc 10 2", 12))
        self.assertIn("envoi", [n for n, _r in j])
        _j, cmd, _e, _s = self.jouer([(1, 2), (0, 2)], "ext406_liste", quete=0)
        self.assertEqual(cmd, b"$npc 10")

    def test_plein(self):
        """Aucune place hors de la quête : message dans la langue du jeu, rien d'envoyé, la séquence se ferme."""
        vus = []
        for langue in range(6):
            j, cmd, etat, _s = self.jouer([(1, 2)], numero=13, table=((13, 0b1110),), langue=langue)
            self.assertEqual((cmd, etat), (b"", 12))
            self.assertNotIn("envoi", [n for n, _r in j])
            vus.append(j[-1])
        self.assertEqual(vus, [("texte", p) for p in self.plein] + [("texte", self.plein[1])])   # langue inconnue : anglais
        self.assertEqual(len(set(self.plein)), 5)

    def test_hors_ligne_en_quete(self):
        """Quête hors ligne : notre menu, puis la question d'origine ; la recrue par le 6x69 local, sur une place libre."""
        j, *_ = self.jouer([(0, 2), (0, 0), (0, 0)], "ext408_annuler")
        self.assertEqual([n for n, _r in j][-5:], ["fermer", "guilde", "hl:annuler", "hl:annuler", "hl:annuler"])
        self.assertEqual(j[-4], ("guilde", 2))
        j, cmd, etat, sortie = self.jouer([(1, 2), (0, 2)], "ext408_annuler")
        self.assertEqual(([n for n, _r in j][-2:], cmd, etat, sortie), (["6x69", "texte"], b"", 5, 0))
        j, _c, etat, _s = self.jouer([(1, 2)], "ext408_annuler", numero=13, table=((13, 0b1110),))
        self.assertNotIn("6x69", [n for n, _r in j])
        self.assertEqual(etat, 5)


if __name__ == "__main__":
    unittest.main()
