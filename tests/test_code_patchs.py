"""Octets des patchs 155, 156, 157, newserv et demo142 : seulement les attendus, au bon endroit, sans recouvrement."""
import re
import struct
import subprocess
import unittest

from common import BASE, DECOMP, REPO, TOOLS, exe, functions, needs, u32
from test_code_image import FREE, owner, pool_load, rows
from test_code_machine import (WORK_B, diff, ext_image, extension, image156, image157, image_newserv, link156, link157,
                               mod, needs_build, quiet)

NEWSERV_S = REPO / "patches" / "newserv" / "ProgressionOnlineToOffline.s"
GDIS = DECOMP.parent / "scratch"
# newserv : trampoline d'ExpShare (8C296BA0..8C296BCB) et, jusqu'à 8C296CAF, NpcInfiniteItems et NpcRevive
# (decomp/docs/arch/40-patch-sh4.md §1.3)
NEWSERV_USED = (0x8C296BA0, 0x8C296CB0)
TABLE = {0x8C2F91F0: "sub6x75_handler"}
# mot de pool -> (constructeur qui le lit, fonction d'origine), lus dans decomp/tests/mwshc/units/TAd*.cpp
POOLS = {"frais": (0x8C1E5E58, "TAdOnlineFeeNotice_ctor", 0x8C1E600C, "_conn157_fee_notice"),
         "avis": (0x8C23D304, "TAdServerNotice_ctor", 0x8C23D49C, "_conn157_server_notice"),
         "fai": (0x8C23DDB4, "TAdIspSelect_ctor", 0x8C23E120, "_conn157_isp_select"),
         "regles": (0x8C260FA0, "TAdServerRules_ctor", 0x8C26112C, "_conn157_server_rules")}
CONN = 0x8C29718C
HEAP_WORD, ENTRY_WORD, INIT = 0x8C030820, 0x8C01002C, 0x8C34D788
GD_WORD, GD_PVD = 0x8C403CE8, 0x0000B06E      # gdg_fs_pvd : 45000 + 150 + 16 sur un GD-ROM (docs/dc/254 §1.5)


def link170():
    tool = mod("npc170")
    with quiet():
        return tool.link(WORK_B / "link170")


def span(a, n):
    return set(range(a, a + n))


def code_ranges():
    """nom -> (début, fin) de tout ce que nos patchs et newserv occupent dans la zone libre."""
    stub = [a for a in diff(exe(), extension("demo142")["exe"]) if FREE[0] <= a < FREE[1]]
    size = len(mod("extension").build_stub(WORK_B / "stub", 0x8C296D00, 0x8CC09800)[0])
    assert min(stub) >= 0x8C296D00 and max(stub) < 0x8C296D00 + size
    return {"newserv": NEWSERV_USED, "talon": (0x8C296D00, 0x8C296D00 + size),
            "156": (0x8C296E00, 0x8C296E00 + len(link156()[0])), "157": (0x8C297040, 0x8C297040 + len(link157()[0])),
            "170": (0x8C297680, 0x8C297680 + len(link170()[0])),
            "180": (0x8C298280, mod("chrono180").STATE[0]),                  # afficheur de temps : code, puis état
            "180 état": mod("chrono180").STATE}


def audit(img, code, words):
    """Écarts entre une image patchée et l'attendu. code : [(adresse, octets)] ; words : {adresse: valeur}."""
    bad, allowed = [], set()
    for a, b in code:
        allowed |= span(a, len(b))
        if any(exe()[a - BASE:a - BASE + len(b)]):
            bad.append(f"{a:08X} : zone non vide dans l'original")
        if img[a - BASE:a - BASE + len(b)] != b:
            bad.append(f"{a:08X} : code différent du code lié")
    for a, v in words.items():
        allowed |= span(a, 4)
        if u32(a, img) != v:
            bad.append(f"{a:08X} = {u32(a, img):08X}, attendu {v:08X}")
    return bad + [f"{a:08X} : octet changé sans raison" for a in diff(exe(), img) if a not in allowed][:8]


def conn_code(conn):
    payload, nm = link157()
    b = bytearray(payload)
    struct.pack_into("<I", b, nm["_conn157_connexion"] - 0x8C297040, conn)
    return 0x8C297040, bytes(b)


def spec156():
    payload, nm = link156()
    return [(0x8C296E00, payload)], {0x8C2F91F0: nm["_ext155_sub6x75"]}


def spec157(screens, conn, with156):
    code, words = ([conn_code(conn)], {POOLS[k][0]: link157()[1][POOLS[k][3]] for k in screens})
    if with156:
        c, w = spec156()
        code, words = c + code, {**w, **words}
    return code, words


@needs_build
class Octets(unittest.TestCase):
    def test_156(self):
        self.assertEqual(audit(image156(), *spec156()), [])

    def test_157(self):
        for conn in (1, 2):
            for screens in (list(POOLS), ["fai"], ["frais", "avis"]):
                for w156 in (False, True):
                    with self.subTest(conn=conn, screens=screens, w156=w156):
                        self.assertEqual(audit(image157(screens, conn, w156), *spec157(screens, conn, w156)), [])
        self.assertEqual(link157()[1]["_conn157_connexion"], CONN)

    def test_newserv(self):
        """Le chargeur du .s versionné, exécuté sous qemu-sh4, laisse exactement l'exécutable de la phase 156."""
        self.assertEqual(image_newserv(), image156())

    def test_extensions(self):
        """155 et demo142 : l'exécutable ne change que par la réserve du tas, le talon et le mot d'entrée."""
        for name, hooks in (("progress155", {0x8C2F91F0: "_ext155_sub6x75"}),
                            ("demo142", {0x8C01288C: "_ext_enemy_award_experience", 0x8C26D0EC: "_ext_title_render"})):
            with self.subTest(name):
                e = extension(name)
                a, b = code_ranges()["talon"]
                stub = e["exe"][a - BASE:b - BASE]
                self.assertEqual(u32(HEAP_WORD), 0x0D000000)                 # fin du tas : 8D000000
                self.assertEqual(u32(ENTRY_WORD), INIT)
                self.assertEqual(audit(e["exe"], [(a, stub)], {HEAP_WORD: e["base"] & 0x1FFFFFFF, ENTRY_WORD: a}), [])
                got = dict(e["hooks"])
                for at, sym in hooks.items():
                    self.assertEqual(got.pop(at), e["sym"][sym])
                # détour : mov.l @(1,pc),r0 ; jmp @r0 ; nop ; nop, au début de enemy_award_experience
                self.assertEqual(got, {0x8C012884: 0x402BD001, 0x8C012888: 0x00090009} if name == "demo142" else {})
                self.assertLessEqual(e["base"] + len(e["payload"]) + e["bss"], 0x8CFFFC00)    # host_file_regs

    def test_mots_d_origine(self):
        """Chaque mot remplacé désignait la fonction attendue, et n'est lu que par le constructeur voulu."""
        self.assertEqual(functions()[u32(0x8C2F91F0)][0], TABLE[0x8C2F91F0])
        self.assertEqual(functions()[u32(0x8C26D0EC)][0], "TAdTitleMenu_render")
        self.assertEqual(functions()[0x8C012884][0], "enemy_award_experience")
        for at, ctor, orig, _new in POOLS.values():
            self.assertEqual(u32(at), orig)
            self.assertIn(orig, functions())
            img = bytearray(exe())
            struct.pack_into("<I", img, at - BASE, 0xDEADBEEF)
            readers = [pc for pc in range(at - 1024, at, 2) if pool_load(img, pc) == 0xDEADBEEF]
            self.assertEqual([functions()[owner(pc)][0] for pc in readers], [ctor])

    def test_adresses_lues_par_le_code(self):
        """Toute adresse du jeu chargée par notre code est un début de fonction ou une globale connue."""
        known = set(functions()) | {int(r["address"], 16) for r in rows("globals.csv")}
        for img, (payload, nm), at in ((image156(), link156(), 0x8C296E00), (image157(), link157(), 0x8C297040)):
            end, seen = at + len(payload), 0
            for pc in range(at, end, 2):
                v = pool_load(img, pc) if (img[pc - BASE + 1] >> 4) == 0xD else None
                if v is None or not 0x8C000000 <= v < 0x8D000000:
                    continue
                seen += 1
                self.assertIn(v, set(nm.values()) if at <= v < end else known, f"{pc:08X} charge {v:08X}")
            self.assertGreater(seen, 5)

    def test_aucun_recouvrement(self):
        r = code_ranges()
        ends = sorted(r.values())
        self.assertTrue(all(a[1] <= b[0] for a, b in zip(ends, ends[1:])), r)
        for k in ("talon", "156", "157", "170", "180"):
            self.assertTrue(FREE[0] <= r[k][0] < r[k][1] <= FREE[1], (k, r[k]))

    def test_mutations_vues(self):
        for a, what in ((0x8C2F91EC, "clé de table"), (0x8C296F00, "code"), (0x8C2F91F1, "mot"), (0x8C297300, "ailleurs")):
            img = bytearray(image156())
            img[a - BASE] ^= 1
            self.assertTrue(audit(bytes(img), *spec156()), what)
        self.assertTrue(audit(image157(conn=2), *spec157(POOLS, 1, False)), "mot de connexion")
        self.assertTrue(audit(image157(["fai"]), *spec157(POOLS, 1, False)), "écran manquant")


@needs_build
class FichierNewserv(unittest.TestCase):
    def test_s_regenere_identique(self):
        out = WORK_B / "regen.s"
        r = subprocess.run(["python3", "-I", str(TOOLS / "progress156.py"), "newserv", "--out", str(out), "--work",
                            str(WORK_B / "regen")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(out.read_bytes(), NEWSERV_S.read_bytes())

    def test_contenu(self):
        """Relecture sans l'outil : version, entrée relogée, garde, mot, destination, longueur, charge."""
        text = NEWSERV_S.read_text()
        self.assertEqual(re.findall(r"^\.versions (.*)$", text, re.M), ["2OEF"])
        self.assertEqual(re.findall(r"^(\w+):", text, re.M), ["entry_ptr", "reloc0", "start"])
        code = bytes.fromhex("".join(re.findall(r"^\s*\.binary\s+([0-9A-F]+)$", text, re.M)))
        payload, nm = link156()
        self.assertTrue(code.endswith(payload))
        self.assertEqual(struct.unpack("<8I", code[-len(payload) - 32:-len(payload)]),
                         (0x8C2F91EC, u32(0x8C2F91EC), 0x8C2F91F0, u32(0x8C2F91F0), nm["_ext155_sub6x75"], 0x8C296E00,
                          len(payload), 0))
        self.assertEqual(u32(0x8C2F3738), 0x61657244)        # « Drea » : ce que newserv lit pour reconnaître 2OEF

    def test_mutation_vue(self):
        ns, text = mod("newserv_patch"), NEWSERV_S.read_text()
        lines = text.splitlines()
        at = [i for i, x in enumerate(lines) if ".binary" in x]
        for i, kind in ((at[0], "chargeur"), (at[-2], "charge")):
            x = list(lines)
            x[i] = x[i][:-1] + ("0" if x[i][-1] != "0" else "1")
            p = WORK_B / "mut.s"
            p.write_text("\n".join(x) + "\n")
            blob = ns.read_s(p)[0]
            if kind == "chargeur":
                with self.assertRaises(SystemExit):
                    ns.parse_blob(blob, WORK_B / "mut")
            else:
                self.assertNotEqual(ns.parse_blob(blob, WORK_B / "mut")["payload"], link156()[0])


@needs_build
class Combinaisons(unittest.TestCase):
    def load(self, img):
        ns = mod("newserv_patch")
        return ns.run_loader(WORK_B / "comb", ns.read_s(NEWSERV_S)[0], img, BASE)

    def test_155_avec_newserv_refuse(self):
        img, _seg = ext_image("progress155")
        self.assertEqual(self.load(img), (3, img))

    def test_156_avec_newserv(self):
        self.assertEqual(self.load(image156()), (1, image156()))

    def test_157_avec_newserv(self):
        """GDI de connexion rapide seule, puis patch newserv reçu en ligne : même image que 156 + 157 construits."""
        self.assertEqual(self.load(image157()), (1, image157(with156=True)))

    def test_demo142_avec_newserv(self):
        img, _seg = ext_image("demo142")
        r0, after = self.load(img)
        self.assertEqual(r0, 1)
        self.assertEqual(diff(img, after), diff(exe(), image156()))

    def test_autre_jeu_ou_zone_prise(self):
        for at, v, want in ((0x8C2F91EC, 0x00070074, 2), (0x8C296FE0, 0x12345678, 4), (0x8C2F91F0, 0x8C1A7614, 3)):
            img = bytearray(exe())
            struct.pack_into("<I", img, at - BASE, v)
            self.assertEqual(self.load(bytes(img)), (want, bytes(img)), hex(at))

    def test_voisins_de_zone(self):
        """Trampolines newserv et talon d'extension occupés : le chargeur passe et ne les touche pas."""
        img = bytearray(exe())
        for a, b in (NEWSERV_USED, code_ranges()["talon"], code_ranges()["157"]):
            img[a - BASE:b - BASE] = b"\xa5" * (b - a)
        r0, after = self.load(bytes(img))
        self.assertEqual((r0, diff(bytes(img), after)), (1, diff(exe(), image156())))

    def test_extension_sur_executable_patche_refusee(self):
        """extension.py n'accepte que l'exécutable d'origine : on n'empile pas une extension sur 156 ou 157."""
        for name, img in (("progress155", image156()), ("demo142", image157())):
            p = WORK_B / "patched.bin"
            p.write_bytes(img)
            r = subprocess.run(["python3", "-I", str(TOOLS / "extension.py"), str(REPO / "ext" / name / "ext.json"),
                                "--exe", str(p), "--out", str(WORK_B / "refus")], capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("attendu le relink A", r.stderr)
            self.assertFalse((WORK_B / "refus" / "DP_ADDRESS.JPN").exists())

    def test_options_157_refusees(self):
        c = mod("connect157")
        for bad in ("fai,rien", ","):
            with self.assertRaises(SystemExit), quiet():
                c.parse_screens(bad)
        self.assertEqual(c.parse_screens("regles,fai"), ["fai", "regles"])
        self.assertEqual(c.parse_screens(None), list(POOLS))      # défaut : la connexion part dès « multijoueur »
        r = subprocess.run(["python3", "-I", str(TOOLS / "connect157.py"), "selftest", "--connexion", "3", "--work",
                            str(WORK_B)], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)


@needs_build
class ImagesConstruites(unittest.TestCase):
    """Les GDI déjà faits (hors dépôt) contiennent le code d'aujourd'hui, au mot GD-ROM près."""

    def read(self, phase):
        gb = mod("gdi_build")
        self.assertEqual((gb.GD_PVD_ADDR, gb.PVD_GD), (GD_WORD, GD_PVD))
        jpn = gb.GdiIso(str(GDIS / phase / "gdi" / "disc.gdi")).read_file("DP_ADDRESS.JPN")
        key, n = 0x0010241C, len(exe()) // 4             # décodage de IWASHI.SEA : XOR mot à mot (docs/dc/247 §1)
        dec = struct.pack(f"<{n}I", *[w ^ key for w in struct.unpack_from(f"<{n}I", jpn)])
        self.assertEqual(u32(GD_WORD, dec), GD_PVD)
        dec = bytearray(dec)
        struct.pack_into("<I", dec, GD_WORD - BASE, u32(GD_WORD))
        return jpn, bytes(dec)

    @needs(GDIS / "p155/gdi/disc.gdi")
    def test_gdi_155(self):
        jpn, dec = self.read("p155")
        e = extension("progress155")
        self.assertEqual(diff(dec, e["exe"]), [])
        self.assertEqual(jpn[0x409800:], e["package"])

    @needs(GDIS / "p156/gdi/disc.gdi")
    def test_gdi_156(self):
        jpn, dec = self.read("p156")
        self.assertEqual((len(jpn), diff(dec, image156())), (len(exe()), []))

    @needs(GDIS / "p157/gdi/disc.gdi")
    def test_gdi_157(self):
        jpn, dec = self.read("p157")
        self.assertEqual((len(jpn), diff(dec, image157(with156=True))), (len(exe()), []))


if __name__ == "__main__":
    unittest.main()
