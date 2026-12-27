"""Phase 216 : traducteur de scripts GC -> DC (tools/dc/quest216.py), 5-1 au Labo (tools/dc/zone216.py), garde des drapeaux et
opcode F8BC (ext/zone216, docs/dc/334)."""
import functools
import json
import pathlib
import struct
import subprocess
import unittest

from common import DECOMP, REPO, TOOLS, tool
from test_code_machine import BASE, USER, WORK_B, Machine, Script, extension, needs_build, needs_qemu

SETS = DECOMP / "tools" / "external" / "pso-solo-enhancement" / "newserv" / "system" / "quests" / "government-console-ep2"
ROM = DECOMP / "build" / "baserom.bin"


@functools.lru_cache(None)
def q():
    return tool("quest216")


# ---------------------------------------------------------------------------------------------
# Traducteur, sur des scripts écrits ici (sans disque)
# ---------------------------------------------------------------------------------------------

# formats DC (table 8C3235C8) des opcodes employés par les cas ci-dessous
FMTS = {0x00: ("", 0), 0x01: ("", 0), 0x09: ("BL", 0), 0x13: ("W", 0), 0x28: ("W", 0), 0x29: ("W", 0), 0x2D: ("BLW", 0), 0x50: ("LS", 0),
        0x5A: ("S", 0), 0x5E: ("", 0), 0x72: ("L", 0), 0x95: ("LL", 0), 0xA2: ("L", 0), 0xC4: ("B", 0), 0xE6: ("B", 0),
        0xF1: ("L", 0), 0xF2: ("", 0), 0x10D: ("B", 0)}


class GC:
    """Petit assembleur GC : octets, étiquettes."""
    def __init__(self):
        self.code, self.labels = bytearray(), {}

    def label(self, n):
        self.labels[n] = len(self.code)
        return self

    def raw(self, *parts):
        for p in parts:
            self.code += p if isinstance(p, bytes) else bytes([p])
        return self

    def bin(self, number=421):
        n = max(self.labels) + 1
        tab = b"".join(struct.pack("<I", self.labels.get(i, 0xFFFFFFFF)) for i in range(n))
        code = bytes(self.code)                          # sans bourrage : le code traduit se compare à l'octet
        h = struct.pack("<4I", 0x1D4, 0x1D4 + len(code), 0x1D4 + len(code) + len(tab), 0xFFFFFFFF)
        h += bytes([1, 0]) + struct.pack("<H", number) + b"T".ljust(0x20, b"\0") + b"S".ljust(0x80, b"\0")
        h += b"L".ljust(0x120, b"\0")
        return h + code + tab


L = lambda v: struct.pack("<I", v & 0xFFFFFFFF)          # noqa: E731
W = lambda v: struct.pack("<H", v)                       # noqa: E731


def translate(g, end=None):
    t = q().translate(q().gc_quest(g.bin()), FMTS, end)
    q().check(bytes(t.code), t.labels, FMTS)
    return bytes(t.code), t.labels, t.report


class Traducteur(unittest.TestCase):
    def test_pile_en_ligne(self):
        """arg_pushl + arg_pushs + message (GC) -> 50 L S (DC) ; les empilements disparaissent."""
        g = GC().label(0).raw(0x49, L(0x96), 0x4E, b"Hi\0", 0x50, 0x01)
        code, labels, rep = translate(g)
        self.assertEqual(code, bytes([0x50]) + L(0x96) + b"Hi\0" + bytes([0x01]))
        self.assertEqual((labels, rep["empilements"], rep["traduits"]), ([0], 2, {"message": 1, "ret": 1}))

    def test_registre_client(self):
        """arg_pushr r250 (posé par get_client_id) -> 0 hors ligne ; get_client_id gardé."""
        g = GC().label(0).raw(0xE6, 0xFA, 0x48, 0xFA, 0x72, 0x01)
        code, _l, rep = translate(g)
        self.assertEqual(code, bytes([0xE6, 0xFA, 0x72]) + L(0) + bytes([0x01]))
        self.assertEqual(rep["registres résolus"], {"script": 1})

    def test_registre_du_bloc(self):
        """leti juste avant, dans le même bloc : sa valeur ; posé deux fois dans le script, hors du bloc : lu à l'exécution
        (phase 456 : F8D8 call1 0x72, r ; avant : refus)."""
        g = GC().label(0).raw(0x09, 0x8C, L(0xC9), 0x48, 0x8C, 0x72, 0x01)
        self.assertEqual(translate(g)[0][-6:], bytes([0x72]) + L(0xC9) + bytes([0x01]))
        g = (GC().label(0).raw(0x09, 0x8C, L(1), 0x01).label(1).raw(0x09, 0x8C, L(2), 0x01)
             .label(2).raw(0x48, 0x8C, 0x72, 0x01))
        code, labels, rep = translate(g)
        self.assertEqual(code[labels[2]:labels[2] + 5], bytes([0xF8, 0xD8, 0x72, 0x8C, 0x01]))
        self.assertEqual(rep["neufs"], {"disable_movement1 (registre)": 1})

    def test_opcode_inconnu(self):
        """Un opcode absent de la table du GC : refus propre (SystemExit), rien d'écrit."""
        g = GC().label(0).raw(0xF9, 0xFF, 0x01)
        with self.assertRaisesRegex(SystemExit, "inconnu"):
            translate(g)
        g = GC().label(0).raw(0xF8, 0xC6, 0x01)           # qexit (8-3) : traduit depuis la phase 219, opcode DC 77 requis
        with self.assertRaisesRegex(SystemExit, "0x77 absent de la table"):
            translate(g)

    def test_cameras(self):
        """fleti -> leti arrondi ; fleti_fixed_camera (pile B 0x50) -> F1 L 0x50 ; default_camera_pos2 -> F2."""
        g = GC().label(0).raw(0xF9, 0x04, 0x50, struct.pack("<f", -10038.4), 0xF9, 0x04, 0x51, struct.pack("<f", 44.94),
                              0x4A, 0x50, 0xF8, 0xD6, 0xF8, 0xD8, 0x01)
        code, _l, rep = translate(g)
        self.assertEqual(code, bytes([0x09, 0x50]) + L(-10038) + bytes([0x09, 0x51]) + L(45) + bytes([0xF1]) + L(0x50)
                         + bytes([0xF2, 0x01]))
        self.assertEqual(rep["remplacés"], {"fleti": 2, "fleti_fixed_camera": 1, "default_camera_pos2": 1})

    def test_salle_du_joueur(self):
        """get_player_room (pile : client, base) -> opcode neuf F8BC L B ; chat_box -> window_msg."""
        g = GC().label(0).raw(0xE6, 0xFA, 0x48, 0xFA, 0x4A, 0x5E, 0xF9, 0x23,
                              0x49, L(100), 0x49, L(100), 0x49, L(12), 0x49, L(1), 0x49, L(1), 0x4E, b"Skip?\0",
                              0xF9, 0x30, 0x5E, 0x01)
        code, _l, rep = translate(g)
        self.assertEqual(code, bytes([0xE6, 0xFA, 0xF8, 0xBC]) + L(0) + bytes([0x5E, 0x5A]) + b"Skip?\0" + bytes([0x5E, 1]))
        self.assertEqual((rep["neufs"], rep["remplacés"]), ({"get_player_room": 1}, {"chat_box": 1}))

    def test_designation(self):
        """map_designate_ex : Labo (GC 0x12) -> zone 0 variante 1 ; Temple Alpha (0x13 v0) -> 0x12 variante 9 ; plus C4."""
        g = GC().label(0)
        for floor, zone in ((0, 0x12), (1, 0x13)):
            for k, v in enumerate((floor, zone, 0, 0, 0)):
                g.raw(0x09, 0x3C + k, L(v))
            g.raw(0xF8, 0x0D, 0x3C)
        g.raw(0x01)
        code, _l, _r = translate(g)
        prog = q().disasm(code, [0], FMTS)
        regs, got = {}, []
        for _a, op, args in prog:
            if op == 0x09:
                regs[args[0]] = args[1]
            elif op in (0xC4, 0xF80D):
                got.append((op, tuple(regs[0x3C + k] for k in range(5 if op == 0xF80D else 4))))
        self.assertEqual(got, [(0xC4, (0, 0, 1, 0)), (0xF80D, (0, 0, 0, 1, 0)), (0xC4, (1, 0, 9, 0)),
                               (0xF80D, (1, 0x12, 0, 9, 0))])
        g = GC().label(0)
        for k, v in enumerate((1, 0x13, 0, 3, 0)):        # variante 3 du Temple : n'existe pas
            g.raw(0x09, 0x3C + k, L(v))
        with self.assertRaisesRegex(SystemExit, "sans équivalent"):
            translate(g.raw(0xF8, 0x0D, 0x3C, 0x01))

    def test_drapeau_de_fin(self):
        """Réussite (set_qt_success W -> L) : gset du drapeau de fin ajouté avant le ret ; étiquettes suivantes décalées."""
        g = (GC().label(0).raw(0xA2, W(1), 0x01).label(1).raw(0x4E, b"OK\0", 0x5A, 0x5E, 0x01)
             .label(2).raw(0x28, W(2)))
        code, labels, rep = translate(g, 0x213)
        self.assertEqual(code[:6], bytes([0xA2]) + L(1) + bytes([0x01]))
        self.assertEqual(code[labels[1]:labels[2]], bytes([0x5A]) + b"OK\0" + bytes([0x5E, 0x13]) + W(0x213) + bytes([1]))
        self.assertEqual(rep["ajoutés"], {"drapeau de fin": "gset 0x213 (étiquette 1)"})
        g = GC().label(0).raw(0xA2, W(1), 0x01).label(1).raw(0x13, W(0x213), 0x01)
        self.assertEqual(translate(g, 0x213)[2]["ajoutés"], {"drapeau de fin": "0x213 déjà posé"})

    def test_etiquette_dans_les_empilements(self):
        g = GC().label(0).raw(0x49, L(1)).label(1).raw(0x72, 0x01)
        with self.assertRaisesRegex(SystemExit, "empilements"):
            translate(g)

    def test_saut_vers_une_etiquette_vide(self):
        """Relecture : un saut vers une étiquette sans code est refusé (le fil planterait, doc 273)."""
        code = bytes([0x28]) + W(5) + bytes([0x01])
        with self.assertRaisesRegex(SystemExit, "étiquette vide"):
            q().check(code, [0], FMTS)

    def test_bin_dc(self):
        """En-tête DC : 0x1D4, langue, numéro, textes ; code aligné à 4 ; étiquettes à la suite."""
        g = GC().label(0).raw(0x01)
        qq = q().gc_quest(g.bin())
        b = q().dc_bin(b"\x01", [0], 3, qq)
        self.assertEqual(struct.unpack_from("<4I", b), (0x1D4, 0x1D8, 0x1DC, 0xFFFFFFFF))
        self.assertEqual((b[0x10], struct.unpack_from("<H", b, 0x12)[0], b[0x14:0x15]), (3, 421, b"T"))


@unittest.skipUnless((SETS / "q421-gc-e.bin").exists() and ROM.exists(), "copie de newserv ou baserom absente")
class Quete421(unittest.TestCase):
    def test_traduction(self):
        """5-1 : script relu sans opcode inconnu ni étiquette vide ; get_player_room neuf ; drapeau 0x213 ajouté."""
        z144 = tool("zone144")
        fmts = z144.op_formats(ROM.read_bytes())
        qq = q().gc_quest((SETS / "q421-gc-e.bin").read_bytes())
        t = q().translate(qq, fmts, q().end_flag(421))
        n = q().check(bytes(t.code), t.labels, fmts)
        self.assertGreater(n, 500)
        self.assertEqual(t.report["neufs"], {"get_player_room": 1})
        self.assertEqual(t.report["retirés"], {"initial_floor": 1, "set_episode": 1})
        self.assertEqual(t.report["ajoutés"], {"drapeau de fin": "gset 0x213 (étiquette 20)"})
        self.assertEqual(q().end_flag(422), None)

    def test_toutes_lues(self):
        """Les 18 scripts du Labo se lisent (étiquettes sur des débuts d'instruction)."""
        for n in range(421, 439):
            self.assertGreater(len(q().decode(q().gc_quest((SETS / f"q{n}-gc-e.bin").read_bytes()))), 500, n)


# ---------------------------------------------------------------------------------------------
# Outil de l'image
# ---------------------------------------------------------------------------------------------

@functools.lru_cache(None)
def z():
    return tool("zone216")


def npc(t, room, talk, label):
    x = bytearray(0x48)
    struct.pack_into("<H", x, 0, t)
    struct.pack_into("<H", x, 0xC, room)
    struct.pack_into("<2f", x, 0x38, talk, label)
    struct.pack_into("<I", x, 0x44, 0x12345678)
    return bytes(x)


class Outil(unittest.TestCase):
    def test_pnj(self):
        """PNJ de quête (talk 100..999) : talk et étiquette gardés ; bavards du script de zone (>= 1000) : muets ; Elly 0x07."""
        out, talk = z().labo_npcs(npc(0xD1, 42, 150.0, 1400.0) + npc(0x0B, 10, 1061.0, 720.0) + npc(0xF8, 42, 155.0, 1700.0))
        self.assertEqual(talk, [(0xD1, 150, 1400), (0xF8, 155, 1700)])
        self.assertEqual([struct.unpack_from("<H", x)[0] for x in out], [0x1B, 0x0B, 0x07])
        self.assertEqual([struct.unpack_from("<2f", x, 0x38) for x in out], [(150.0, 1400.0), (0.0, 0.0), (155.0, 1700.0)])
        self.assertEqual({struct.unpack_from("<I", x, 0x44)[0] for x in out}, {0})

    def test_sphere(self):
        """0x2B8 -> 0x15 (TObjQuestColA) ; paramètres gardés (rayon, étiquette)."""
        o = bytearray(0x88)
        struct.pack_into("<H", o, 0, 0x2B8)
        struct.pack_into("<f", o, 0x28, 20.0)
        struct.pack_into("<I", o, 0x34, 2000)
        struct.pack_into("<H", o, 0x44, 0x229)
        b, n = z().retype(bytes(o))
        self.assertEqual((n, struct.unpack_from("<H", b)[0], struct.unpack_from("<H", b, 0x44)[0]), (1, 0x15, 0x229))
        self.assertEqual(b[2:0x44], bytes(o[2:0x44]))

    def test_textes(self):
        qq = q().gc_quest(GC().label(0).raw(0x01).bin())
        qq.short = "What is the\nLab's top-\nsecret\nrequest?" + z().JOINABLE
        self.assertEqual(z().dc_texts(qq)[1], "What is the\nLab's top-\nsecret\nrequest?")

    def test_manifeste(self):
        """Mots de ext/zone216 : entrée F8BC (décodeur L B de l'image, gestionnaire résident), copie de 8C177E6C (un mot)."""
        man = json.loads((REPO / "ext" / "zone216" / "core.json").read_text(encoding="utf-8"))
        hooks = {h["at"]: (h["expect"], h.get("target", h.get("value"))) for h in man["hooks"]}
        self.assertEqual(hooks, {"8C3243A8": ("00000000", "8C16C928"), "8C3243AC": ("00000000", "ext216_op_get_player_room"),
                                 "8C177EBC": ("8C12BB60", "ext216_save_copy")})
        self.assertEqual(q().NEW_OPS[0xF8BC][2:], ("ext216_op_get_player_room", 0x8C16C928))

    def test_relais_avant_232(self):
        """Avant la 232 : copie du manifeste de zone190, mots de début et de fin vers nos relais, relais216.cpp ajouté."""
        import tempfile
        man = {"sources": ["zone190.cpp"], "hooks": [
            {"kind": "word", "at": "8C0E82BC", "expect": "8C1738E4", "target": "ext190_quest_begin"},
            {"kind": "word", "at": "8C0E846C", "expect": "8C1A9FC0", "target": "ext190_quest_end"}]}
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "zone190_193.json"
            p.write_text(json.dumps(man), encoding="utf-8")
            z().hooks_before_232(d)
            out = json.loads(p.read_text(encoding="utf-8"))
            self.assertEqual([h["target"] for h in out["hooks"]], ["ext216_quest_begin", "ext216_quest_end"])
            self.assertTrue(out["sources"][-1].endswith("relais216.cpp"))
            (pathlib.Path(d) / "zone190_193.cpp").write_text("long x;\n", encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "232"):
                z().hooks_232(d)
            (pathlib.Path(d) / "zone190_193.cpp").write_text(
                "void (*ext190_quest_hook)(long begin);\nconst char *(*ext190_prompt_name_hook)(long line);\n")
            z().hooks_232(d)
            s = (pathlib.Path(d) / "zone190_193.cpp").read_text()
            self.assertIn("= ext216_quest_hook;", s)
            self.assertIn("= ext216_prompt_name;", s)


# ---------------------------------------------------------------------------------------------
# ext/zone216 sous qemu-sh4 (vrai 8C177E6C ; talons : séquence, fil de sortie, salle)
# ---------------------------------------------------------------------------------------------

FLAGS, PART2P, IN_QUEST, ACTIVE, REGSP, FLOOR = 0x8C4EC1E0, 0x8C4EC4E4, 0x8C4ED300, 0x8C527F44, 0x8C4EBF08, 0x8C45C904
SEQ, EXIT_THREAD, ROOM, SAVE = 0x8C01C25C, 0x8C1595B8, 0x8C032A2C, 0x8C177E6C   # SAVE : vraie quest_flags_save_to_char_file
PART2, REGS = USER + 0x10000, USER + 0x20000


def bit(d, n):
    return d * 0x80 + (n >> 3), 0x80 >> (n & 7)


def flags(pairs):
    b = bytearray(0x200)
    for d, n in pairs:
        o, m = bit(d, n)
        b[o] |= m
    return bytes(b)


def pairs(b):
    return {(d, n) for d in range(4) for n in range(0x400) if b[bit(d, n)[0]] & bit(d, n)[1]}


def build(manifest):
    """(exécutable avec ses mots posés, segments, symboles) d'un manifeste."""
    if manifest == "zone216":
        e = extension("zone216")
    else:
        out = WORK_B / pathlib.Path(manifest).stem
        r = subprocess.run(["python3", "-I", str(TOOLS / "extension.py"), str(manifest), "--out", str(out)],
                           capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(r.stderr[-600:])
        pk = (out / "package.bin").read_bytes()
        n = struct.unpack_from("<I", pk, 24)[0]
        sym = {line.split()[1]: int(line.split()[0], 16) for line in (out / "ext.map").read_text().splitlines()
               if not line.endswith("(jeu)")}
        e = dict(exe=(out / "exe.bin").read_bytes(), base=struct.unpack_from("<I", pk, 8)[0], payload=pk[32 + 8 * n:],
                 bss=struct.unpack_from("<I", pk, 16)[0], hooks=list(struct.iter_unpack("<II", pk[32:32 + 8 * n])), sym=sym)
    img = bytearray(e["exe"])
    for a, v in e["hooks"]:
        struct.pack_into("<I", img, a - BASE, v)
    return bytes(img), {e["base"]: e["payload"] + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}, e["hooks"]


@functools.lru_cache(None)
def built(manifest="zone216"):
    return build(manifest)


def run(manifest, s, seq=0, room=7):
    img, seg, _sym, _h = built(manifest)
    return Machine(img, {SEQ: (seq, False), EXIT_THREAD: (0, False), ROOM: (room, False)}, seg).run(s)


def setup(s, active=2, in_quest=1):
    return (s.w32(PART2P, PART2).fill(PART2, 0, 0x300).w32(IN_QUEST, in_quest).w32(ACTIVE, active)
            .w32(REGSP, REGS).fill(REGS, 0, 0x400))


@needs_qemu
@needs_build
class Garde(unittest.TestCase):
    def sym(self, name, manifest="zone216"):
        return built(manifest)[2][name]

    def test_mots(self):
        """Mots posés : F8BC (décodeur 8C16C928, gestionnaire), mot du pool de 8C177E6C (sa copie vers la fiche)."""
        hooks = dict(built()[3])
        self.assertEqual(hooks[0x8C3243A8], 0x8C16C928)
        self.assertEqual(hooks[0x8C3243AC], self.sym("ext216_op_get_player_room"))
        self.assertEqual(hooks[0x8C177EBC], self.sym("ext216_save_copy"))
        self.assertEqual(len(hooks), 3)

    def test_debut_fin(self):
        """Début : instantané de 0x42..0x63 ; fin : ancien OU actuel ; 0x41 et 0x64 jamais rendus."""
        before = {(0, 0x4B), (0, 0x4C), (0, 0x4F), (2, 0x52), (3, 0x63), (0, 0x41), (1, 0x64), (0, 0x42)}
        s = setup(Script()).data(FLAGS, flags(before)).call(self.sym("ext216_quest_hook"), 1, keep=False)
        s.data(FLAGS, flags({(0, 0x4A), (1, 0x58)})).call(self.sym("ext216_quest_hook"), 0, keep=False).dump(FLAGS, 0x200)
        s.call(self.sym("ext216_quest_hook"), 0, keep=False).dump(FLAGS, 0x200)          # fin sans début : rien
        out = run("zone216", s)
        want = {(0, 0x4A), (1, 0x58), (0, 0x4B), (0, 0x4C), (0, 0x4F), (2, 0x52), (3, 0x63), (0, 0x42)}
        self.assertEqual(pairs(out[0]), want)
        self.assertEqual(pairs(out[1]), want)

    def sauve(self, manifest="zone216", active=2, in_quest=1, seq=0, end=False, pre=None):
        s = setup(Script(), active, in_quest).data(FLAGS, flags({(0, 0x4C), (1, 0x4F)}))
        s.call(self.sym("ext216_quest_hook", manifest), 1, keep=False)
        s.data(FLAGS, flags({(0, 0x4A), (0, 0x17)}))       # la quête a effacé 0x4C, 0x4F et posé 0x4A
        if end:
            s.call(self.sym("ext216_quest_hook", manifest), 0, keep=False).data(FLAGS, flags({(0, 0x4A)}))
        if pre:
            pre(s)
        s.call(SAVE, keep=False).dump(PART2 + 0x44, 0x200).dump(FLAGS, 0x200)
        part, mem = run(manifest, s, seq)
        return pairs(part), pairs(mem)

    def test_sauvegarde(self):
        """Sauvegarde pendant la quête : la fiche reçoit instantané OU mémoire ; la mémoire garde les drapeaux de la quête."""
        part, mem = self.sauve()
        self.assertEqual(part, {(0, 0x4A), (0, 0x17), (0, 0x4C), (1, 0x4F)})
        self.assertEqual(mem, {(0, 0x4A), (0, 0x17)})

    def test_sauvegarde_hors_quete(self):
        """Jeu libre de l'Ep2 (mode 3), hors quête, ou après la fin : la sauvegarde d'origine seule."""
        for kw in (dict(active=3), dict(in_quest=0), dict(end=True)):
            part, mem = self.sauve(**kw)
            self.assertEqual(part, mem, kw)
            self.assertNotIn((1, 0x4F), part, kw)

    def test_salle(self):
        """F8BC : R[r] = étage courant, R[r+1] = salle (8C032A2C) ; r = 0xFF : R[0] pour la salle (registres de 8 bits)."""
        s = setup(Script()).w32(FLOOR, 1).call(self.sym("ext216_op_get_player_room"), 0, 0x5E, keep=False)
        s.call(self.sym("ext216_op_get_player_room"), 0, 0xFF, keep=False).dump(REGS, 0x400)
        r = struct.unpack("<256i", run("zone216", s, room=0x29)[0])
        self.assertEqual((r[0x5E], r[0x5F], r[0xFF], r[0]), (1, 0x29, 1, 0x29))

    def test_noms(self):
        """Phase 232 : en quête Ep2 (mode 2), le nom de la zone ; ailleurs, 0 (noms d'origine)."""
        s = Script()
        for active, floor in ((2, 1), (2, 0), (3, 1), (0, 1)):
            s.w32(ACTIVE, active).call(self.sym("ext216_prompt_name"), floor)
        s.dump(self.sym("ext216t_name"), 4)
        out = run("zone216", s)
        self.assertEqual(out[:4], [out[4], 0, 0, 0])


AVEC155 = REPO / "ext" / "zone216" / "avec155.json"


@needs_qemu
@needs_build
class AvecProgress155(unittest.TestCase):
    """ext/zone216 et ext/progress155 dans la même extension : mots distincts, drapeaux sauvés justes."""

    def sym(self, name):
        return built(str(AVEC155))[2][name]

    def test_mots_distincts(self):
        hooks = dict(built(str(AVEC155))[3])
        self.assertEqual(hooks[0x8C2F91F0], self.sym("ext155_sub6x75"))
        self.assertEqual(hooks[0x8C177EBC], self.sym("ext216_save_copy"))
        self.assertEqual(len(hooks), 4)

    def test_hors_ligne(self):
        """Une pose en ligne déjà recopiée par progress155 (0x17), puis une quête hors ligne : la sauvegarde écrit la mémoire
        (qui a 0x17, rechargée de la fiche) et l'instantané."""
        g = Garde()
        g.sym = lambda n, m=None: self.sym(n)
        part, mem = g.sauve(str(AVEC155), pre=lambda s: s.call(self.sym("ext155_set_saved"), 0, 0x17, keep=False))
        self.assertEqual(part, {(0, 0x4A), (0, 0x17), (0, 0x4C), (1, 0x4F)})
        self.assertEqual(mem, {(0, 0x4A), (0, 0x17)})

    def test_en_ligne(self):
        """En ligne (séquence 16), un instantané resté d'une quête quittée : la fiche reste celle que progress155 a écrite."""
        g = Garde()
        g.sym = lambda n, m=None: self.sym(n)
        part, _mem = g.sauve(str(AVEC155), seq=16,
                             pre=lambda s: s.call(self.sym("ext155_set_saved"), 0, 0x20, keep=False)
                             .call(self.sym("ext155_set_saved"), 0, 0x21, keep=False))
        self.assertEqual(part, {(0, 0x20), (0, 0x21)})


if __name__ == "__main__":
    unittest.main()
