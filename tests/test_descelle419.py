"""Phase 419 : SEALED J-SWORD, compteur de victimes et descellement (docs/dc/519-descellement.md). Fonctions sous qemu-sh4."""
import struct
import unittest

import test_items176 as I
from test_code_machine import USER, Machine, Script, needs_build, needs_qemu

ARME, JOUEUR, OBJ = USER + 0x1400, USER, USER + 0x40
MALEDICTION = 0x8C24B418


def compte(n):
    return bytes((0x80 | n >> 8, n & 0xFF))


@needs_qemu
@needs_build
class Descellement(unittest.TestCase):
    def monde(self, s, attributs, victimes=0, porteur=1, ident=0):
        s.fill(ARME, 0, 0x200).fill(JOUEUR, 0, 0x1000)
        s.data(ARME + 0x1E8, attributs).w32(ARME + 0x13C, JOUEUR * porteur).w32(ARME + 0xE4, ident << 16)
        return s.w32(JOUEUR + 0x1A0, victimes)

    def test_equipement(self):
        """Compteur à zéro au premier équipement ; un troisième attribut va dans une place vide ; trois attributs : intacts ;
        un compteur commencé ne bouge pas. La malédiction d'origine part toujours."""
        img, seg, sym = I.built()
        cas = [("000000000000", "000000008000"), ("011e00000000", "011e00008000"), ("011e0219032d", "011e0219032d"),
               ("011e0000032d", "011e032d8000"), ("00000219032d", "032d02198000"), ("011e021981f4", "011e021981f4")]
        for avant, apres in cas:
            m = Machine(img, {MALEDICTION: (0, False)}, seg)
            s = self.monde(Script(), bytes.fromhex(avant), 7)
            raw, vus = m.run(s.call(sym["ext419_equipe"], ARME, keep=False).dump(ARME + 0x1E8, 6).dump(I.LOG, 64))
            self.assertEqual(raw.hex(), apres, avant)
            self.assertEqual(len(I.log_entries(vus)), 1)

    def test_compte(self):
        """Une victime du porteur en plus : une pour l'arme. Rien sans victime, sans compteur, sans porteur, au plafond ;
        les victimes d'avant l'équipement ne comptent pas ; la remise à zéro du joueur ne perd rien."""
        img, seg, sym = I.built()
        for depart, suite, fin in ((0, (5, 5, 6, 7), 2), (255, (5, 6), 256), (22999, (5, 6, 6), 23000), (0x7FFF, (5, 6), 0x7FFF),
                                   (10, (5, 0, 1, 2), 12), (10, (5, 9), 11)):
            m = Machine(img, {MALEDICTION: (0, False)}, seg)
            s = self.monde(Script(), bytes(4) + compte(depart), suite[0], ident=2).call(sym["ext419_equipe"], ARME, keep=False)
            for v in suite:
                s.w32(JOUEUR + 0x1A0, v).call(sym["ext419_compte"], ARME, keep=False)
            raw, = m.run(s.dump(ARME + 0x1E8, 6))
            self.assertEqual(raw, bytes(4) + compte(fin), (depart, suite))
        trois = bytes.fromhex("011e0219032d")
        for attributs, porteur, ident in ((trois, 1, 0), (bytes(4) + compte(3), 0, 0), (bytes(4) + compte(3), 1, 12)):
            s = self.monde(Script(), attributs, 50, porteur, ident)
            raw, = Machine(img, {}, seg).run(s.call(sym["ext419_compte"], ARME, keep=False).dump(ARME + 0x1E8, 6))
            self.assertEqual(raw, attributs)

    def test_butin(self):
        """Tirage des attributs : seule la SEALED J-SWORD perd sa troisième place."""
        img, seg, sym = I.built()
        for code, garde in (("003300", 0), ("003200", 1), ("003301", 1), ("013300", 1)):
            d = bytes.fromhex(code) + bytes(3) + bytes.fromhex("011e0219032d")
            raw, = Machine(img, {}, seg).run(Script().data(OBJ, d).call(sym["ext419_butin"], OBJ, keep=False).dump(OBJ, 12))
            self.assertEqual(raw, d if garde else d[:10] + bytes(2), code)

    def test_use(self):
        """« Use » : absent avant 23 000 ; ensuite l'arme disparaît et TSUMIKIRI J-SWORD arrive avec les attributs, sans équipement."""
        img, seg, sym = I.built()
        for n, code, pret in ((22999, 0x33, 0), (23000, 0x33, 1), (0x7FFF, 0x33, 1), (23000, 0x32, 0)):
            for porte in (0, 1):
                extra = bytes.fromhex("011e0219") + compte(n)
                m = Machine(img, {a: (v, False) for a, v in ((0x8C16380C, 1), (0x8C074838, ARME), (I.OTE, 0), (I.JETTE, 0),
                                                             (I.CREE, 0), (I.MET, 0))}, seg)

                def monde():
                    s = Script()
                    I.preparer(s, (0, code, 0, 5, 0), [], 1)
                    s.data(ARME + 0x46, extra)
                    return s.w32(JOUEUR + 0xBCC, ARME) if porte else s
                f2, f1 = m.run(monde().call(sym["ext179_item_test_usage_flags"], ARME + 0x40, 2, JOUEUR)
                               .call(sym["ext179_item_test_usage_flags"], ARME + 0x40, 1, JOUEUR))
                self.assertEqual((f2, f1), (2 * pret, 0) if f2 > 1 else (pret, 0), (n, code))
                r, raw = m.run(monde().call(sym["ext189_use"], JOUEUR, 0x100).dump(I.LOG, 1024))
                vus = [(m.stubs[e[0]][0], *e[1:3]) for e in I.log_entries(raw) if m.stubs[e[0]][0] in (I.OTE, I.JETTE, I.CREE, I.MET)]
                self.assertEqual(r, pret)
                attendu = [(I.OTE, JOUEUR, 0x100)] * porte + [(I.JETTE, JOUEUR, 0x100), (I.CREE, JOUEUR)] if pret else []
                self.assertEqual([v[:len(w)] for v, w in zip(vus, attendu)], attendu)
                self.assertEqual(len(vus), len(attendu))

    def test_pose(self):
        """Phase 429 : mise en file d'une pose (8C16C24C du jeu, le constructeur de la tâche remplacé par un relevé de ses arguments).
        SEALED J-SWORD qui compte : numéro -1 dans la file, donc objet entier envoyé. Tout autre objet garde son numéro."""
        img, seg, sym = I.built()
        file, tache, pos = USER + 0x2000, USER + 0x2400, USER + 0x2500
        releve = struct.pack("<8H", 0x60F2, 0x1400, 0x51F1, 0x1411, 0x1462, 0x1473, 0x000B, 0x6043)
        for code, extra, neuf in (("003300", "011e00008064", 1), ("003300", "011e0219032d", 0), ("003200", "011e00008064", 0),
                                  ("003301", "011e00008064", 0), ("013300", "011e00008064", 0), ("031000", "000000008000", 0)):
            d = bytes.fromhex(code) + bytes(3) + bytes.fromhex(extra) + struct.pack("<II", 0x10005, 0)
            voulu = d[:12] + b"\xff" * 4 + d[16:] if neuf else d
            for mort in (0, 1):                               # 8C16C190 : armes équipées, à la mort ; entrées de 28 octets
                s = Script().fill(file, 0, 0x200).fill(tache, 0, 0x60)
                for k, (v,) in enumerate(struct.iter_unpack("<I", releve)):
                    s.w32(0x8C16BD4C + 4 * k, v)
                if mort:
                    for k in range(8):
                        s.data(OBJ + 0x1C * k, bytes(8) + d)
                    s.call(0x8C16C190, file, pos, JOUEUR, OBJ, keep=False)
                else:
                    s.data(OBJ, d).call(0x8C16C24C, file, pos, JOUEUR, OBJ, keep=False)
                args, objets, nb = Machine(img, {0x8C122AC8: (tache, False)}, seg).run(
                    s.dump(tache, 16).dump(file + 0xB0, 0x1C * 8).dump(file, 4))
                self.assertGreaterEqual(nb, 1)
                self.assertEqual(struct.unpack("<4I", args), (pos, nb - 1, file, JOUEUR), (code, mort))
                for k in range(nb):
                    self.assertEqual(objets[0x1C * k:][:20], voulu, (code, mort, k))

    def test_branchements(self):
        """Places 53 et 54 de la vtable : celles de SEALED J-SWORD seulement."""
        img, _seg, sym = I.built()
        mot = lambda a: struct.unpack_from("<I", img, a - 0x8C010000)[0]
        self.assertEqual((mot(0x8C2877C4), mot(0x8C2877C8)), (sym["ext419_compte"], sym["ext419_equipe"]))
        self.assertEqual(mot(0x8C2876E8 + 8), 0x8C24B3D4)
        self.assertEqual({mot(0x8C16C248), mot(0x8C16C2E0)}, {sym["ext429_pose"]})


if __name__ == "__main__":
    unittest.main()
