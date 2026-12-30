"""Phase 452 (docs/dc/592) : outil de service des quêtes traduites. Données inventées, aucun fichier de quête."""
import json
import pathlib
import struct
import tempfile
import unittest

from common import REPO, tool

L = lambda v: struct.pack("<I", v)                                          # noqa: E731
FMTS = {0x09: ("BL", 0), 0x01: ("", 0), 0x10D: ("B", 0)}                  # leti, ret, map_designate_ex (index DC 0x10D)


def k():
    return tool("quest452")


def quete(code, labels, lang=1, numero=7):
    q = k().quest216.Quest.__new__(k().quest216.Quest)
    q.title, q.short, q.long, q.number = "Essai", "court", "long", numero
    return k().quest216.dc_bin(code, labels, lang, q)


def dat(*blocs):
    out = b""
    for genre, etage, n in blocs:
        corps = bytes((0x44 if genre == 1 else 0x48) * n)
        out += struct.pack("<4I", genre, 16 + len(corps), etage, len(corps)) + corps
    return out + bytes(16)


# étage 3 en zone 0x12 variante 7, puis ret ; étiquette 1 : une donnée (0x44 n'est pas dans FMTS)
CODE = (bytes([9, 10]) + L(3) + bytes([9, 11]) + L(0x12) + bytes([9, 13]) + L(7) + bytes([0xF8, 0x0D, 10, 1])
        + bytes([0x44, 0x44, 0x44]))
LABELS = [0, 22]


class Liste(unittest.TestCase):
    def test_vingt_quatre(self):
        m = k()
        lot2 = [n for n in m.LIST if n not in {*m.LOT5, *m.LOT6, *m.LOT446, *m.LOT7, *m.LOT8, *m.LOT381, *m.LOT448}]   # phases 456, 457, 446, 467, 469, 381, 448 à part
        self.assertEqual(len(lot2), 24)
        self.assertEqual(sorted(lot2), sorted([201, 216, 239, 222, 494, 124, *range(421, 439)]))
        self.assertEqual({m.LIST[n][0] for n in range(421, 439)}, {"government-console-ep2"})
        self.assertEqual(m.LIST[124], ("events", m.SOURCE_GC))
        self.assertEqual(m.LIST[494], ("vr", "vr494"))
        self.assertEqual(m.SERVED, 9000)


class Relecture(unittest.TestCase):
    def test_donnees(self):
        """Le bloc qui ne se lit pas comme du code est une donnée ; le reste se relit."""
        code = CODE + bytes(-len(CODE) % 4)
        self.assertEqual(k().data_spans(code, LABELS, FMTS), [(22, len(code) - 22)])

    def test_designations(self):
        code = CODE + bytes(-len(CODE) % 4)
        d = k().data_spans(code, LABELS, FMTS)
        self.assertEqual(k().designated(code, LABELS, FMTS, d), {3: (0x12, 7)})

    def test_relue(self):
        r = k().reread(quete(CODE, LABELS), dat((1, 0, 2), (1, 3, 1), (2, 3, 4)), FMTS)
        self.assertEqual((r["numero"], r["titre"], r["etages_dat"], r["etages_designes"], r["donnees"], r["fin_250"]),
                         (7, "Essai", [0, 3], [3], 1, False))

    def test_servie(self):
        """Étage du .dat sans désignation, octet de langue faux : signalés."""
        bon = {"vr/q9001-dc-e.bind": quete(CODE, LABELS), "vr/q9001-dc.datd": dat((1, 3, 1))}
        (base, r, errs), = k().check_served(bon, FMTS)
        self.assertEqual((base, errs, r["etages_dat"]), ("vr/q9001", [], [3]))
        faux = {"vr/q9001-dc-e.bind": quete(CODE, LABELS, lang=0), "vr/q9001-dc.datd": dat((1, 3, 1), (1, 5, 1))}
        (_b, _r, errs), = k().check_served(faux, FMTS)
        self.assertEqual(len(errs), 2)
        self.assertIn("octet de langue 0", errs[0])
        self.assertIn("[5]", errs[1])

    def test_sans_bin(self):
        (_b, r, errs), = k().check_served({"vr/q9001-dc.datd": dat((1, 0, 1))}, FMTS)
        self.assertEqual((r, errs), (None, ["aucun .bind"]))


class Image(unittest.TestCase):
    class Iso:
        def __init__(self, files):
            self.files = files

        def read_file(self, p):
            return self.files["/" + p.lstrip("/")]

    def test_depuis_image(self):
        iso = self.Iso({"/PSO/QUEST/LABO421_E.BIN": b"bin", "/PSO/EP2/LABO421_J.DAT": b"dat", "/PSO/LABO421_J.DAT": b"autre"})
        self.assertEqual(k().from_image(421, iso), {"government-console-ep2/q9421-dc-e.bind": b"bin",
                                                    "government-console-ep2/q9421-dc.datd": b"dat"})
        with self.assertRaises(SystemExit):
            k().from_image(422, iso)


class Meta(unittest.TestCase):
    def test_json(self):
        """AvailableIf du GC repris ; Joinable du GC repris, sauf q437 (doc 584) ; réservée à la V2.5."""
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            (d / "government-console-ep2").mkdir()
            (d / "government-console-ep2" / "q421.json").write_text('{\n  "Joinable": true,\n}\n')
            (d / "government-console-ep2" / "q437.json").write_text('{"Joinable": true}')
            (d / "government-console-ep2" / "q424.json").write_text('{"Joinable": false}')
            (d / "events").mkdir()
            (d / "events" / "q201.json").write_text('{"Joinable": true}')    # non mesurée : reste fermée
            (d / "vr").mkdir()
            (d / "vr" / "q222.json").write_text('{\n  // un commentaire\n  "AvailableIf": "V_NumPlayers == 1",\n}\n')
            m = k()
            self.assertEqual(m.meta(421, d), {"ClientCustomizationOnly": True, "Joinable": True})
            self.assertEqual(len(m.JOINABLE), 14)
            for n in (201, 424, 437):                     # phase 483 : q424 et q437 ouvertes en chaîne (m.CHAIN_483)
                want = {"ClientCustomizationOnly": True, "Joinable": False}
                self.assertEqual(m.meta(n, d), {**want, **({"AvailableIf": m.CHAIN_483[n]} if n in m.CHAIN_483 else {})})
            self.assertEqual(m.meta(222, d), {"ClientCustomizationOnly": True, "Joinable": False,
                                              "AvailableIf": "V_NumPlayers == 1"})
            self.assertEqual(m.meta(494, d), {"ClientCustomizationOnly": True, "Joinable": False})
            json.dumps(m.meta(222, d))


class Sortie(unittest.TestCase):
    def test_refus(self):
        with self.assertRaises(SystemExit):
            k().check_out(REPO / "build" / "quetes")
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d) / ".git").mkdir()
            with self.assertRaises(SystemExit):
                k().check_out(pathlib.Path(d) / "system" / "quests")
            (pathlib.Path(d) / ".git").rmdir()
            self.assertEqual(k().check_out(pathlib.Path(d) / "q"), (pathlib.Path(d) / "q").resolve())

    def test_ecriture_remplace_un_lien(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            (d / "vr").mkdir()
            (d / "cible").write_bytes(b"source")
            (d / "vr" / "q9001.json").symlink_to(d / "cible")
            k().write({"vr/q9001.json": b"{}\n"}, d, say=lambda s: None)
            self.assertFalse((d / "vr" / "q9001.json").is_symlink())
            self.assertEqual((d / "cible").read_bytes(), b"source")


if __name__ == "__main__":
    unittest.main()


class Episode454(unittest.TestCase):
    """Phase 454 (docs/dc/594) : épisode et zones GC des étages dans le JSON servi."""

    def test_inverse(self):
        """Une seule zone GC par variante DC de la zone 0x12 : l'inverse de GC_AREAS ne perd rien (la Tour y est deux fois, phase 446)."""
        m = k()
        ep2 = [(a, v) for (a, _g), (z, v) in m.quest216.GC_AREAS.items() if z == 0x12]
        self.assertEqual(len({v for _a, v in ep2}), len(set(ep2)))
        self.assertEqual(m.DC_TO_GC_AREA[17], 0x23)
        self.assertEqual(m.DC_TO_GC_AREA[7], 0x20)
        self.assertEqual(len(m.EP2_FLOOR_AREAS), 18)

    def test_episode2(self):
        ep, zones = k().v25_fields(quete(CODE, LABELS), FMTS)
        self.assertEqual(ep, 2)
        self.assertEqual(zones[3], 0x20)
        self.assertEqual([z for f, z in enumerate(zones) if f != 3], [z for f, z in enumerate(k().EP2_FLOOR_AREAS) if f != 3])

    def test_episode1(self):
        """Sans étage en zone 0x12 : épisode 1, pas de zones."""
        code = CODE.replace(L(0x12), L(0x03)) + bytes(-len(CODE) % 4)
        self.assertEqual(k().v25_fields(quete(code, LABELS), FMTS), (1, None))

    def test_variante_inconnue(self):
        code = CODE.replace(L(7), L(99))
        with self.assertRaises(SystemExit):
            k().v25_fields(quete(code, LABELS), FMTS)

    def test_meta(self):
        with tempfile.TemporaryDirectory() as d:
            j = k().meta(201, d, quete(CODE, LABELS), FMTS)
        self.assertEqual((j["V25Episode"], j["V25FloorAreas"][3], j["ClientCustomizationOnly"]), (2, 0x20, True))


class Zones445(unittest.TestCase):
    """Zones par défaut de l'épisode 2 (phase 454) contre celles des drops du jeu libre de newserv (phase 445 : étages 0A, 0B, 0D)."""

    def test_fonds_marins_olga(self):
        z = k().EP2_FLOOR_AREAS
        self.assertEqual((z[0x0A], z[0x0B], z[0x0D]), (0x1C, 0x1D, 0x1F))

    def test_meme_table(self):
        """Étages 1 à 0x10 : mêmes zones que la table des drops du jeu libre (faits de newserv : 0 = pas de drop, au 0 et au 0x11)."""
        libre = [0x00, 0x13, 0x14, 0x15, 0x16, 0x17, 0x18, 0x19, 0x1A, 0x1B, 0x1C, 0x1D, 0x1E, 0x1F, 0x20, 0x00, 0x21, 0x00]
        z = k().EP2_FLOOR_AREAS
        self.assertEqual([z[f] for f in range(1, 0x11) if f != 0xF], [libre[f] for f in range(1, 0x11) if f != 0xF])
