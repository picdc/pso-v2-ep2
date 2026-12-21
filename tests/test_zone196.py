"""Phase 196 (docs/dc/316-ep2-en-ligne.md) : ligne « Ver.2 Episode 2 » du menu de version du comptoir.

L'enveloppe de TProtocol_send_create_game (7 arguments, trois sur la pile) est vue dans Flycast : tests/jeu/ep2_enligne.py."""
import functools
import struct
import unittest

from common import BASE, u32
from test_code_machine import LOG, USER, Machine, Script, extension, log_entries, needs_build, needs_qemu

CREATE, ADD, FIT, SELECTED, SEND, JOIN = 0x8C157008, 0x8C157114, 0x8C157334, 0x8C1575D8, 0x8C02F374, 0x8C016A60
ORDER = [CREATE, ADD, FIT, SELECTED, SEND, JOIN]
WORDS = {0x8C0171DC: CREATE, 0x8C0171F0: FIT, 0x8C01657C: SELECTED, 0x8C0163EC: SEND, 0x8C016044: JOIN, 0x8C016684: JOIN}
TARGETS = {0x8C0171DC: "_ext196_version_menu_create", 0x8C0171F0: "_ext196_version_menu_fit", 0x8C01657C: "_ext196_version_selected",
           0x8C0163EC: "_ext196_send_create_game", 0x8C016044: "_ext196_join_wait", 0x8C016684: "_ext196_join_wait"}
P = USER + 0x1000


@functools.lru_cache(None)
def built():
    e = extension("zone196")
    exe = bytearray(e["exe"])
    for at, v in e["hooks"]:
        struct.pack_into("<I", exe, at - BASE, v)
    return bytes(exe), {e["base"]: e["payload"] + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}, e


def machine(selected=0):
    img, seg, _sym, _e = built()
    return Machine(img, {a: ({CREATE: P, SELECTED: selected}.get(a, 0), False) for a in ORDER}, seg)


def calls(raw):
    return [(ORDER[x[0]], *x[1:]) for x in log_entries(raw)]


@needs_build
class Liaison(unittest.TestCase):
    def test_mots(self):
        e = built()[3]
        self.assertEqual(dict(e["hooks"]), {a: e["sym"][s] for a, s in TARGETS.items()})
        for a, v in WORDS.items():
            self.assertEqual(u32(a), v, hex(a))
        self.assertLess(len(e["payload"]) + e["bss"], 0x200)


@needs_qemu
@needs_build
class Menu(unittest.TestCase):
    def test_creation_et_ligne(self):
        """Une ligne de plus ; la troisième, « Ver.2 Episode 2 », genre 6, valeur 2, puis l'ajustement d'origine."""
        _img, seg, sym, _e = built()
        code, base = next((b, a) for a, b in seg.items())
        s = Script().call(sym["ext196_version_menu_create"], P + 0x40, 2).call(sym["ext196_version_menu_fit"], P, keep=False)
        m, log = machine().run(s.dump(LOG, 0x200))
        got = calls(log)
        self.assertEqual(m, P)
        self.assertEqual([x[:2] for x in got], [(CREATE, P + 0x40), (ADD, P), (FIT, P)])
        self.assertEqual(got[0][2], 3)
        self.assertEqual(code[got[1][2] - base:].split(b"\0")[0], b"Ver.2 Episode 2")
        self.assertEqual(got[1][3:5], (6, 2))

    def test_choix(self):
        """Valeur 2 : le jeu voit 1 (partie V2) ; 0 et 1 passent tels quels. Rejoindre remet l'épisode et le choix à 0."""
        sym = built()[2]
        for v, want in ((0, 0), (1, 1), (2, 1)):
            r, = machine(v).run(Script().call(sym["ext196_version_selected"], P))
            self.assertEqual(r, want, v)
        s = Script().w32(sym["ext190_episode"], 1).call(sym["ext196_join_wait"], keep=False)
        e, log = machine().run(s.dump(sym["ext190_episode"], 4).dump(LOG, 0x100))
        self.assertEqual((e, [x[0] for x in calls(log)]), (0, [JOIN]))


if __name__ == "__main__":
    unittest.main()
