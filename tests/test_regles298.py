"""Phase 298 : règle GC 28, limite des matériaux (ext/regles298, docs/dc/413-limite-materiaux.md)."""
import functools
import json
import struct
import unittest

from common import REPO, exe, tool
from test_code_machine import LOG, USER, Machine, Script, ext_image, extension, log_entries, needs_build, needs_qemu
from test_regles25x import R, refs

NOM = "regles298"
BLOC, PORTE = 0x8C2B7D40, 0x8C2B7D60
PART1P, LOCAL, DEFI = 0x8C4EC4E0, 0x8C428D48, 0x8C527F40
JOUEUR, BATAILLE, CLASSE = 0x8C021EF8, 0x8C02B2A4, 0x8C163760    # get_player_by_id, is_battle_mode, player_matches_equip_flags
AJOUTS = {0: 0x8C0255FC, 1: 0x8C025694, 2: 0x8C0256FC, 3: 0x8C04AB70, 4: 0x8C04AC38, 5: 0x8C02562C, 6: 0x8C0256C8, 7: 0x8C025730}
CASE = {0: 0, 1: 1, 2: 2, 5: 3, 7: 4, 6: 5}                      # sous-type du Ver.2 -> compteur ; PV 3 et PT 4 : aucun
P, AUTRE, OBJ, FICHE, VT, D = (USER + k * 0x1000 for k in range(6))
MAT = 0xD34


def man(n):
    return json.loads((REPO / "ext" / NOM / n).read_text(encoding="utf-8"))


class Forme(unittest.TestCase):
    def test_modules(self):
        """Porte seule dans la chaîne commune (incluse par items176) ; compteurs avec ext/sauve296 seulement."""
        self.assertEqual((man("core.json")["sources"], man("core.json")["hooks"]), (["regles298.cpp"], []))
        it = json.loads((REPO / "ext" / "items176" / "core.json").read_text(encoding="utf-8"))
        self.assertIn("../regles298/core.json", it["include"])
        p, = [x for x in it["proof_functions"] if x["orig"] == "8C1C93B8"]
        self.assertIn("                if (full || ext298_refus(p, d->data1[2]))\n                    f |= 0x10001;\n",
                      "".join(e["replace"] for e in p["edits"]))
        s = tool("sauve296")

        class Z:
            INCLUDES = []
        for v in ("v25", "v2"):
            Z.INCLUDES = []
            s.configure(None, Z, ["--sauvegarde", v])
            self.assertEqual(REPO / "ext" / NOM / "compte.json" in Z.INCLUDES, v == "v25")

    def test_branchements(self):
        m = man("compte.json")
        self.assertEqual({h["at"]: h["target"] for h in m["hooks"]},
                         {"8C2B7D60": "ext298_plein", "8C258C80": "ext298_status_up_use", "8C028EF8": "ext298_player_can_use_tool"})
        for p in m["proof_functions"]:
            text = (REPO / "decomp" / p["proof"]).read_text()
            for e in p["edits"]:
                self.assertEqual(text.count(e["find"]), 1, e["find"])
        a, n = R.layout()
        self.assertEqual((a, range(PORTE - a, PORTE - a + 4)), (BLOC, R.TROU))       # dans le bloc (phase 431), octets 32 à 35 : aucune règle
        self.assertTrue(PORTE + 4 <= a + n <= 0x8C2B7E74)                        # zone libre
        self.assertNotIn(PORTE, [int(h["at"], 16) for h in json.loads((REPO / "ext/regles250/core.json").read_text(encoding="utf-8"))["hooks"]])
        self.assertEqual(exe()[PORTE - 0x8C010000:PORTE - 0x8C010000 + 4], bytes(4))
        for f in ("regles298.cpp", "compte298.cpp"):
            self.assertIn("0x8C2B7D60" if f[0] == "r" else "regle(28)", (REPO / "ext" / NOM / f).read_text(encoding="utf-8"))

    def test_appelants(self):
        """8C028EF8 : seul l'envoi de 6x27 l'appelle, donc un refus vient avant tout effacement de l'objet."""
        r = refs()
        if not r:
            self.skipTest("relink absent")
        self.assertEqual(sorted(r[0x8C028EF8]), ["player_send_use_item_6x27"])

    def test_doc_370(self):
        used, _b = R.usages()
        self.assertEqual(sorted(k for k in used if k >= 28), [28, 29, 30, 31, *range(36, 44)])   # 29 : phase 325 ; 30 : 353 ; 31 : 403 ; 36 à 43 : 431 à 435
        self.assertTrue(R.table()[28]["etat"].startswith("faite"))
        self.assertEqual(R.problems(), [])


@functools.lru_cache(None)
def built():
    img, seg = ext_image(NOM)
    return img, seg, extension(NOM)["sym"]


@needs_qemu
@needs_build
class Qemu(unittest.TestCase):
    def setUp(self):
        self.img, self.seg, self.sym = built()
        self.m = self.sym["_ext296_vif"] + MAT

    def lancer(self, s, joueur=P, bataille=0, android=0, porte=True):
        img = bytearray(self.img)
        if not porte:
            struct.pack_into("<I", img, PORTE - 0x8C010000, 0)
        stubs = {JOUEUR: (joueur, False), BATAILLE: (bataille, False), CLASSE: (android, False)}
        stubs.update({a: (0, False) for a in AJOUTS.values()})
        stubs.update({0x8C074E8C: (0, False), 0x8C074EF8: (0, False)})
        return Machine(bytes(img), stubs, self.seg).run(s)

    def depart(self, cpt, cls=0, regle=1, defi=0):
        s = Script().w8(BLOC + 28, regle).w32(PART1P, FICHE).fill(FICHE, 0, 0x41C).w8(FICHE + 0x3A1, cls)
        s.w32(DEFI, defi).w32(LOCAL, 0).data(self.m, bytes(cpt).ljust(8, b"\0"))
        s.fill(P, 0, 0x400).fill(AUTRE, 0, 0x400).fill(OBJ, 0, 0x200).fill(VT, 0, 0x200)
        return s.w32(VT + 0x148, 0x8C074E8C).w32(P + 0x18, VT).w32(AUTRE + 0x18, VT)

    def prendre(self, s, kind, qui=P):
        return s.w8(OBJ + 0x138, kind).w32(OBJ + 0x13C, qui).call(self.sym["_ext298_status_up_use"], OBJ, keep=False)

    def test_un_compteur_par_sorte(self):
        """Codes du Ver.2 : puissance, esprit, esquive, défense, précision, chance ; PV et PT ne comptent pas. L'effet reste."""
        for kind in range(8):
            for regle in (1, 0):                                                 # règle à 0 : le compte suit quand même
                s = self.prendre(self.depart([10] * 6, regle=regle).clear_log(), kind).dump(self.m, 8).dump(LOG, 256)
                got, log = self.lancer(s)
                want = [10] * 6 + [0, 0]
                if kind in CASE:
                    want[CASE[kind]] += 1
                self.assertEqual(list(got), want, (kind, regle))
                self.assertEqual(len(log_entries(log)) > 0, True)

    def test_limite(self):
        """249 / 250 (humains : classes 0, 3, 6) et 149 / 150 (autres) ; la somme a six compteurs ; sans débordement."""
        for cls in range(9):
            lim = 250 if cls in (0, 3, 6) else 150
            for reste in ([lim - 1, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, lim - 1], [lim - 41, 10, 10, 5, 5, 10]):
                s = self.depart(reste, cls)
                s.call(self.sym["_ext298_plein"], P, 0)
                self.prendre(s, 6).dump(self.m, 8)
                for k in range(8):
                    s.call(self.sym["_ext298_plein"], P, k)
                self.prendre(s, 0).dump(self.m, 8)
                r = self.lancer(s)
                want = bytes(reste[:5] + [reste[5] + 1, 0, 0])
                self.assertEqual((r[0], r[1]), (0, want), (cls, reste))
                self.assertEqual(r[2:10], [int(k in CASE) for k in range(8)], (cls, reste))
                self.assertEqual(r[10], want)                                    # à la limite : le compteur ne monte plus

    def test_pas_le_notre(self):
        """Matériau d'un autre joueur, bataille, défi, esprit d'un androïde : compteurs inchangés ; jamais refusé."""
        plein = [250, 0, 0, 0, 0, 0]
        for nom, qui, bataille, defi in (("autre", AUTRE, 0, 0), ("bataille", P, 1, 0), ("défi", P, 0, 1)):
            for cpt, voulu in (([5] * 6, 0), (plein, 0)):
                s = self.prendre(self.depart(cpt, defi=defi), 0, qui).dump(self.m, 6).call(self.sym["_ext298_plein"], qui, 0)
                self.assertEqual(self.lancer(s, bataille=bataille), [bytes(cpt), voulu], nom)
        s = self.prendre(self.depart([5] * 6), 1).dump(self.m, 6)
        self.assertEqual(self.lancer(s, android=1), [bytes([5] * 6)])

    def test_fiche_videe(self):
        """char_file_wipe_items_and_bank refait les stats sans matériaux : compteurs à 0 (ext297_vider)."""
        s = self.depart([9] * 6).w32(0x8C4EC4E4, 0).call(self.sym["_ext297_vider"], keep=False).dump(self.m, 8)
        self.assertEqual(self.lancer(s), [bytes(8)])

    def test_refus_et_porte(self):
        """ext298_refus : refus à la limite ; règle à 0 ou porte nulle (--sauvegarde v2) : jamais."""
        for regle, porte, want in ((1, True, 1), (0, True, 0), (1, False, 0)):
            s = self.depart([250] + [0] * 5, regle=regle).call(self.sym["_ext298_refus"], P, 0)
            self.assertEqual(self.lancer(s, porte=porte), [want], (regle, porte))

    def test_tables_de_saut(self):
        """Aucune copie ne garde un mot qui vise l'intérieur de sa fonction d'origine (table de saut mal relogée)."""
        seg, = [b for a, b in self.seg.items() if a == 0x8CF80000]
        tailles = {0x8C028EF8: 240, 0x8C258C80: 236, 0x8C1C93B8: 800}
        for a, n in tailles.items():
            mots = [k for k in range(0, len(seg) - 3, 4) if a < struct.unpack_from("<I", seg, k)[0] < a + n]
            self.assertEqual(mots, [], f"{a:08X}")

    def test_objet_pas_envoye(self):
        """player_can_use_tool (8C028EF8), que 6x27 consulte avant tout envoi : 0 à la limite, 1 sinon ; PV permis."""
        for cpt, regle, kind, want in ((250, 1, 0, 0), (249, 1, 0, 1), (250, 0, 0, 1), (250, 1, 3, 1), (250, 1, 6, 0)):
            s = self.depart([cpt], regle=regle).w8(OBJ + 0x134, 3).w8(OBJ + 0x136, 11).w8(OBJ + 0x138, kind)
            self.assertEqual(self.lancer(s.call(0x8C028EF8, P, OBJ)), [want], (cpt, regle, kind))


@needs_build
class Objet(unittest.TestCase):
    """item_test_usage_flags du jeu, avec un vrai joueur (banc et vidage) : l'objet grisé."""

    def test_grise(self):
        import essais as E
        from banc import Banc
        from invariants import Appel
        img, seg, sym = built()
        b = E.regler(Banc(img, seg))
        E.preparer(b, 0)
        j = Appel(b)
        p = j("get_player_by_id", b.r32(LOCAL), suite=True).r[0]
        part1 = b.r32(PART1P)
        b.poke(part1 + 0x3A1, b"\0")
        st = b.r32(p + 0x184)
        b.poke(st, struct.pack("<7h", 10, 10, 10, 10, 10, 10, 10))               # loin des maxima
        o = E.ARENA + 0x9000
        for regle, premier, want in ((1, 249, 0), (1, 250, 1), (0, 250, 0)):
            b.poke(BLOC + 28, bytes([regle])), b.poke(sym["_ext296_vif"] + MAT, bytes([premier, 0, 0, 0, 0, 0, 0, 0]))
            for kind in (0, 2, 5, 6, 7):
                b.poke(o, bytes([3, 11, kind]).ljust(20, b"\0"))
                for masque in (1, 0x10000):
                    if masque == 1 and b.r32(p + 0x37C) == 0:
                        continue                                                 # en ville, d'autres refus existent
                    self.assertEqual(j("item_test_usage_flags", o, masque, 0, suite=True).r[0], want, (regle, premier, kind, masque))


if __name__ == "__main__":
    unittest.main()
