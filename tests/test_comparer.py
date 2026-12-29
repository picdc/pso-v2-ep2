"""Comparaison d'une image à l'original : les patchs du dépôt passent avec leur manifeste, une surprise est refusée."""
import copy
import json
import os
import pathlib
import struct
import unittest

from banc import needs_banc
from common import BASE, exe, functions
from test_code_machine import needs_build

MAN = pathlib.Path(__file__).resolve().parent / "changements"
VIDE = {"nom": "vide", "changements": []}


def modifie(*mots):
    b = bytearray(exe())
    for a, v in mots:
        struct.pack_into("<H", b, a - BASE, v)
    return bytes(b)


def fn(*noms):
    d = {n: a for a, (n, _k) in functions().items()}
    return [d[n] for n in noms]


@needs_banc
class Comparer(unittest.TestCase):
    def comparer(self, *a, **k):
        import comparer
        return comparer.comparer(*a, **k)

    def test_original_sans_ecart(self):
        self.assertEqual(self.comparer(exe(), VIDE, fns=fn("entity_add_hp"))["fautes"], [])

    def test_changement_non_declare(self):
        """Plafond de meseta abîmé : octets refusés, effet refusé, invariant rompu."""
        r = self.comparer(modifie((0x8C04AD00, 0x3158)), VIDE, fns=fn("player_add_meseta"))
        t = "\n".join(r["fautes"])
        for mot in ("hors du manifeste : 8C04AD00", "player_add_meseta : effet changé", "invariant MES-1"):
            self.assertIn(mot, t)

    def test_effet_de_bord_non_declare(self):
        """Octets déclarés, mais pas la fonction dont l'effet change."""
        m = {"nom": "x", "changements": [{"quoi": "x", "octets": ["8C04AB00-8C04AB02"]}]}
        r = self.comparer(modifie((0x8C04AB00, 0x8B01)), m, fns=fn("entity_add_hp"))
        self.assertTrue(any(x.startswith("entity_add_hp : effet changé") for x in r["fautes"]), r["fautes"])
        m["changements"][0]["fonctions"] = ["entity_add_hp"]
        r = self.comparer(modifie((0x8C04AB00, 0x8B01)), m, fns=fn("entity_add_hp"))
        self.assertEqual([x for x in r["fautes"] if not x.startswith("invariant ")], [])     # les règles de soin, elles, sont rompues
        self.assertTrue(any(x.startswith("invariant PV-2") for x in r["fautes"]), r["fautes"])

    def test_registre_perdu(self):
        """mov #1,r8 à la place d'un nop : l'appelant perd r8."""
        f, = fn("entity_add_hp")
        m = {"nom": "x", "changements": [{"quoi": "x", "octets": [f"{f:08X}-{f + 2:08X}"], "fonctions": ["entity_add_hp"]}]}
        r = self.comparer(modifie((f, 0xE801)), m, fns=[f])
        self.assertTrue(any("ne rend pas les registres r8" in x for x in r["fautes"]), r["fautes"])

    def test_refus(self):
        import comparer
        with self.assertRaises(comparer.Refus):
            self.comparer(exe() + b"\0\0", VIDE)
        with self.assertRaises(comparer.Refus):
            comparer.lire_manifeste({"changements": [{"quoi": "x", "octets": ["8C04AB00-8C04AB00"]}]})
        with self.assertRaises(comparer.Refus):
            comparer.lire_manifeste({"changements": [{"quoi": "x", "octets": [], "fonctions": ["inconnue"]}]})

    def patch(self, nom):
        import test_code_machine as M
        img, seg = {"demo142": lambda: M.ext_image("demo142"), "155": lambda: M.ext_image("progress155"),
                    "156": lambda: (M.image156(), {}), "157": lambda: (M.image157(with156=True), {})}[nom]()
        man = json.loads((MAN / f"{nom}.json").read_text())
        lent = bool(os.environ.get("PSO_SLOW"))
        fns = None if lent else sorted({a for c in man["changements"] for a in fn(*c.get("fonctions", []))}
                                       | set(fn("quest_flag_set_or_send", "comkan_init", "TBoss1Dragon_state_dying")))
        self.assertEqual(self.comparer(img, man, seg, 4 if lent else 1, fns)["fautes"], [])
        moins = copy.deepcopy(man)
        perdu = moins["changements"].pop(0)
        r = self.comparer(img, moins, seg, 1, fns=fn("read_index"))
        self.assertTrue(any("hors du manifeste" in x for x in r["fautes"]), perdu["quoi"])

    @needs_build
    def test_patch_demo142(self):
        self.patch("demo142")

    @needs_build
    def test_patch_155(self):
        self.patch("155")

    @needs_build
    def test_patch_156(self):
        self.patch("156")

    @needs_build
    def test_patch_157(self):
        self.patch("157")
