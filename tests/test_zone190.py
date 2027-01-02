"""Phase 190, choix de l'épisode : étages, placements, quêtes, téléporteur principal, butin, écran, table de placements."""
import copy
import functools
import struct
import sys
import unittest

from common import BASE, REPO, needs, tool
from test_code_machine import LOG, USER, Machine, Script, extension, log_entries, needs_build, needs_qemu

GC = REPO / "disc" / "extract" / "files"
ACTIVE, MAPS, VARS, FLOOR, UNLOCKED = 0x8C527F44, 0x8C4F2450, 0x8C4F23C0, 0x8C45C904, 0x8C4F3660
TEXT, TABLE, COUNT, BUFFER, DROP = 0x8C477C80, 0x8C47F868, 0x8C47F864, 0x8C47F86C, 0x8C4EBD5C
DIFFICULTY, QUEST_FLAGS = 0x8C480EC0, 0x8C4EC1E0                  # phase 195 : drapeaux de quête, difficulté courante
NEXT, REQUEST, SCREEN, FLAG, HEAP_DONE = 0x8C334B78, 0x8C4F3940, 0x8C4F3944, 0x8C4F3920, 0x8C4EA2E0
SEQ, RAND, REL, CHALLENGE, LOAD, RELOAD, RANDOMIZE = (
    0x8C01C25C, 0x8C12BD28, 0x8C105748, 0x8C242D34, 0x8C09F2B8, 0x8C09F3C4, 0x8C1A9FC0)
HANDLERS, STORY, RESOLVE, TITLE, CREATE = 0x8C1738E4, 0x8C1BE398, 0x8C1642C4, 0x8C03F490, 0x8C1CC4D4
PLAY, STOP, ALLOC, CTOR, INPUT, CAMERA, SE_AT, CLOSE, LAYOUT = (
    0x8C100798, 0x8C100894, 0x8C122AC8, 0x8C0EBABC, 0x8C0EBFC8, 0x8C1CCC10, 0x8C05FF54, 0x8C0EC4B0, 0x8C0EC32C)
MENU, ITEM, FIT, LAY = 0x8C157008, 0x8C157114, 0x8C157360, 0x8C15751C
NET, DIFF, KIND = 0x8C1CCA60, 0x8C1CCA78, 0x8C0E7A38
OBJ_ALL, ENE_ALL, EVT_ALL, OBJ, ENE, EVT = 0x8C186614, 0x8C1866A4, 0x8C1870A8, 0x8C186734, 0x8C1868E8, 0x8C1870E0
OBJ_ID, ENE_ID, OBJ_CLEAR, ENE_CLEAR = 0x8C186A9C, 0x8C186B5C, 0x8C1868C4, 0x8C186A78
MAPS_RESET, CHALLENGE_MODE, BATTLE_MODE = 0x8C1A9EF0, 0x8C527F48, 0x8C42D820    # phase 196 : en ligne
PACKET, SRAND = 0x8C43B9F0, 0x8C12B3C8                    # phase 347 : variantes de la commande 64 ; graine
P = USER + 0x1000
ORDER = [SEQ, RAND, REL, CHALLENGE, LOAD, RELOAD, RANDOMIZE, HANDLERS, STORY, RESOLVE, TITLE, CREATE, PLAY, STOP, ALLOC, CTOR,
         INPUT, CAMERA, SE_AT, CLOSE, LAYOUT, NET, DIFF, KIND,
         OBJ_ALL, ENE_ALL, EVT_ALL, OBJ, ENE, EVT, OBJ_ID, ENE_ID, OBJ_CLEAR, ENE_CLEAR, MAPS_RESET, SRAND]


@functools.lru_cache(None)
def built():
    e = extension("zone190")
    exe = bytearray(e["exe"])
    for at, v in e["hooks"]:
        struct.pack_into("<I", exe, at - BASE, v)
    return bytes(exe), {e["base"]: e["payload"] + bytes(e["bss"])}, {k.lstrip("_"): v for k, v in e["sym"].items()}


@functools.lru_cache(None)
def machine(seq=15, rand=0x7FFF, key=0, real=()):
    img, seg, _ = built()
    val = {SEQ: seq, RAND: rand, REL: P + 0x100, ALLOC: P + 0x200, INPUT: key, OBJ: 1, ENE: 1}
    return Machine(img, {a: (val.get(a, 0), False) for a in ORDER if a not in real}, seg)


def calls(raw):
    return [(ORDER[x[0]], *x[1:]) for x in log_entries(raw)]


def ep(n=1):
    s = Script().w32(built()[2]["ext190_episode"], n).w32(BUFFER, P + 0x800).w32(P + 0x100, 0x1234)
    return s.w32(TEXT, P + 0x900).w32(P + 0x900 + 4 * 18, P + 0xA00).w32(P + 0xA04, 0x777)      # sous-titre du bandeau


def words(b):
    return struct.unpack(f"<{len(b) // 4}l", b)


@needs_qemu
@needs_build
class Partie(unittest.TestCase):
    def begin(self, s, rand=0x7FFF, seq=15):
        s.call(built()[2]["ext190_game_begin"], keep=False).dump(ACTIVE, 4).dump(MAPS, 18 * 12).dump(VARS, 18 * 8)
        a, m, v = machine(seq, rand).run(s)
        m, v = words(m), words(v)
        return a, [m[i:i + 3] for i in range(0, 54, 3)], [v[i:i + 2] for i in range(0, 36, 2)]

    def test_etages(self):
        """Tirages extrêmes : chaque étage reste dans ses cartes et ses jeux ; les zones absentes ne visent pas 0x12."""
        z = tool("zone190")
        for r in (0, 0x7FFF):
            a, m, v = self.begin(ep(), r)
            self.assertEqual(a, 3)
            for f in range(18):
                if f in z.BOSSES:
                    want = (z.BOSSES[f][1], 0)
                elif f in z.MAPS:
                    first, maps = z.MAPS[f]
                    sets = 3 if f in (5, 6, 7, 9) else 2 if f == 8 else 1
                    want = (first + (len(maps) - 1 if r else 0), sets - 1 if r else 0)
                else:
                    self.assertEqual((m[f], v[f]), ((0, 0, 0), (0, 0)), f)
                    continue
                self.assertEqual((m[f], v[f]), ((0x12, want[0], 0), want), f)

    def test_episode_1_et_en_ligne(self):
        """Épisode 1, en ligne en défi ou en bataille, ou une autre séquence : rien n'est écrit (phase 196 : en ligne sinon, oui)."""
        for n, seq, challenge, battle in ((0, 15, 0, 0), (0, 16, 0, 0), (1, 16, 1, 0), (1, 16, 0, 1), (1, 2, 0, 0)):
            s = ep(n).fill(MAPS, 0x5A, 18 * 12).fill(VARS, 0x5A, 18 * 8).w32(ACTIVE, 0)
            a, m, v = self.begin(s.w32(CHALLENGE_MODE, challenge).w32(BATTLE_MODE, battle), seq=seq)
            self.assertEqual((a, {x for t in m + v for x in t}), (0, {0x5A5A5A5A}), (n, seq, challenge, battle))
        a, m, v = self.begin(ep(1).w32(ACTIVE, 0).w32(CHALLENGE_MODE, 0).w32(BATTLE_MODE, 0), seq=16)
        self.assertEqual((a, m[1][0], m[16][0]), (3, 0x12, 0x12))

    def test_marque_du_serveur(self):
        """Phase 347 : la case du salon marquée (2, 1) met l'épisode 2 chez l'invité, et les cartes viennent des nombres du serveur."""
        z = tool("zone190")
        for r in (0, 0x7FFF):
            s = ep(0).w32(CHALLENGE_MODE, 0).w32(BATTLE_MODE, 0)
            for i in range(30):
                s.w32(PACKET + 4 * i, r)
            # phase 464 : 2 et 0 est un décor de salon tiré par le serveur en épisode 1, pas la marque
            for seq, mark, fmt, on in ((16, 2, 1, 1), (16, 2, 0, 0), (16, 0, 0, 0), (16, 1, 1, 0), (15, 2, 1, 0)):
                t = copy.deepcopy(s).w32(ACTIVE, 0).w32(PACKET + 8 * 15, mark).w32(PACKET + 8 * 15 + 4, fmt)
                a, m, v = self.begin(t, 0x7FFF - r, seq)                # rand : l'opposé
                self.assertEqual(a, 3 if on else 0, (r, seq, mark, fmt))
                if on:
                    first, maps = z.MAPS[1]
                    self.assertEqual((m[1], v[1][0], v[5][1]), ((0x12, first + (len(maps) - 1 if r else 0), 0), m[1][1], 2 if r else 0))

    def test_en_ligne(self):
        """Phase 196 : table de placements rechargée (rang 2 en ligne), puis la nôtre ; retour au salon : épisode 1."""
        sym = built()[2]
        for active, n in ((3, 1), (0, 0)):
            s = ep().w32(ACTIVE, active).call(sym["ext190_set_table_reload"], keep=False)
            t, log = machine(16).run(s.dump(TABLE, 4).dump(LOG, 0x400))
            self.assertEqual([x[0] for x in calls(log)], [RELOAD] + [REL] * n)
        e, log = machine(16).run(ep(1).call(sym["ext190_lobby_return"], keep=False).dump(sym["ext190_episode"], 4).dump(LOG, 0x100))
        self.assertEqual((e, [x[0] for x in calls(log)]), (0, [MAPS_RESET]))

    def test_table_de_placements(self):
        for active, n in ((3, 1), (0, 0), (2, 0)):
            s = ep().w32(ACTIVE, active).call(built()[2]["ext190_set_table_load"], keep=False)
            t, c, log = machine().run(s.dump(TABLE, 4).dump(COUNT, 4).dump(LOG, 0x400))
            got = calls(log)
            self.assertEqual([x[0] for x in got], [LOAD] + [REL] * n)
            if n:
                self.assertEqual((got[1][2], t, c), (P + 0x800, P + 0x100, 0x1234))

    def test_placements_de_tous_les_etages(self):
        """Jeu libre Ep2 : 18 étages, dans l'ordre, puis les comptes du jeu ; sinon la fonction d'origine."""
        sym = built()[2]
        for name, whole, one, ids, clear, nid, state, n_state, n_ent in (
                ("ext190_object_sets", OBJ_ALL, OBJ, OBJ_ID, OBJ_CLEAR, 0x8C42D684, 0x8C47F814, 0x8C4EC688, 0x8C4EC690),
                ("ext190_enemy_sets", ENE_ALL, ENE, ENE_ID, ENE_CLEAR, 0x8C42D682, 0x8C47F818, 0x8C4EC68C, 0x8C4EC694)):
            for active in (3, 2, 0):
                s = ep().w32(ACTIVE, active).w32(VARS + 8 * 16, 8).w32(VARS + 8 * 16 + 4, 0).w32(0x8C42D680, 0).w32(0x8C42D684, 0)
                s.w32(state, 0).w32(n_state, 700).w32(n_ent, 300).call(sym[name], keep=False)
                a, b, log = machine().run(s.dump(nid, 2).dump(state, 4).dump(LOG, 0x2000))
                got = calls(log)
                a = int.from_bytes(a, "little") if isinstance(a, bytes) else a
                if active != 3:
                    self.assertEqual(([x[0] for x in got], a, b), ([whole], 0, 0))
                    continue
                self.assertEqual([x[0] for x in got], [one, ids] * 18 + [clear])
                self.assertEqual([x[1] for x in got[:36]], [i for i in range(18) for _ in range(2)])
                self.assertEqual((got[32][1:4], a, b), ((16, 8, 0), 300, 700))
        for active, want in ((3, [(EVT_ALL,), (EVT, 16), (EVT, 17)]), (0, [(EVT_ALL,)])):
            log, = machine().run(ep().w32(ACTIVE, active).call(sym["ext190_events"], keep=False).dump(LOG, 0x400)),
            got = calls(log[0] if isinstance(log, (list, tuple)) else log)
            self.assertEqual([x[:len(w)] for x, w in zip(got, want)], want)
            self.assertEqual(len(got), len(want))

    def test_quetes(self):
        """Une quête part des étages de l'épisode 1 ; sa fin rétablit l'épisode choisi, même après une quête Ep2 (drapeau 2)."""
        sym = built()[2]
        a, log = machine().run(ep().w32(ACTIVE, 3).call(sym["ext190_quest_begin"], keep=False).dump(ACTIVE, 4).dump(LOG, 0x400))
        self.assertEqual((a, [x[0] for x in calls(log)]), (0, [RELOAD, SEQ, RANDOMIZE, HANDLERS]))
        s = ep().w32(ACTIVE, 3).w32(PACKET, 0x1234).w32(PACKET + 8 * 15, 2).w32(PACKET + 8 * 15 + 4, 1).call(sym["ext190_quest_begin"], keep=False).dump(LOG, 0x400)
        got = calls(machine(16).run(s)[0])                    # phase 347 : partie partagée, même graine chez tous
        self.assertEqual([x[0] for x in got], [RELOAD, SEQ, SRAND, RANDOMIZE, HANDLERS])
        self.assertEqual(got[2][1], 0x1234)
        a, log = machine().run(ep(0).w32(ACTIVE, 0).call(sym["ext190_quest_begin"], keep=False).dump(ACTIVE, 4).dump(LOG, 0x400))
        self.assertEqual((a, [x[0] for x in calls(log)]), (0, [HANDLERS]))
        for n in (0, 1):
            s = ep(n).w32(ACTIVE, 2).call(sym["ext190_quest_end"], keep=False).dump(ACTIVE, 4).dump(LOG, 0x1000)
            a, log = machine().run(s)
            got = [x[0] for x in calls(log)]
            self.assertEqual((a, got[0], got.count(REL)), (3 * n, RANDOMIZE, n))

    def test_sens_du_passage(self):
        """Genre 1 en montant, 0 en revenant ; l'étage 15 n'est le salon qu'en épisode 1."""
        sym, m = built()[2], machine(real=(KIND,))
        for a, b, free, plain in ((0, 1, 1, 1), (2, 1, 0, 0), (15, 0, 0, 2), (14, 0, 0, 0), (16, 0, 0, 0), (4, 16, 1, 1)):
            for active, want in ((3, free), (0, plain)):
                s = ep().w32(ACTIVE, active).w32(P, a).w32(P + 4, b).call(sym["ext190_transition_kind"], P)
                self.assertEqual(m.run(s), [want], (a, b, active))

    def test_butin(self):
        """Zone de butin par étage ; ailleurs, la fonction du jeu."""
        sym, m = built()[2], machine()
        # l'étage 15 reste vide : le jeu y interdit les attaques (salon)
        z = tool("zone190")
        self.assertNotIn(15, {**z.MAPS, **z.BOSSES})
        for f, want in {1: 1, 2: 2, 3: 3, 4: 4, 5: 8, 6: 5, 7: 6, 8: 7, 9: 8, 0xC: 9, 0xE: 3, 0x10: 5}.items():
            s = ep().w32(ACTIVE, 3).w32(FLOOR, f).w32(P, 0x12).w32(DROP, P + 0x40).w32(P + 0x40, P + 0x60).w32(P + 0x44, P + 0x50)
            s.w32(P + 0x68, 0x62506340).w32(P + 0x58, m.stub(HANDLERS))   # mot +0 : du code, jamais une table (phase 487)
            s.call(sym["ext190_drop_area"], P, keep=False).dump(P, 4).dump(LOG, 0x100)
            a, log = m.run(s)
            self.assertEqual((a, [x[:2] for x in calls(log)]), (want, [(HANDLERS, P)]), f)
        s = ep().w32(ACTIVE, 2).w32(P, 0x12).call(sym["ext190_drop_area"], P, keep=False).dump(P, 4).dump(LOG, 0x100)
        a, log = m.run(s)
        self.assertEqual((a, [x[:2] for x in calls(log)]), (0x12, [(RESOLVE, P)]))

    def test_musique(self):
        sym, m = built()[2], machine()
        code, base = next((b, a) for a, b in built()[1].items())
        for v, want in ((0, b"jungle.adx"), (5, b"jungle.adx"), (9, b"r_n.adx"), (12, b"r_n.adx"), (13, b"s_n.adx"), (16, b"s_n.adx"),
                        (17, b"jungle.adx"), (27, b"jungle.adx"),          # Tour, Côte de nuit
                        (23, b"r_n.adx"), (24, b"r_n.adx"), (25, b"s_n.adx"), (26, b"s_n.adx"),      # cartes _02, en quête seulement
                        (6, None), (7, None), (8, None)):
            for active in (3, 2):
                s = ep().w32(ACTIVE, active).w32(sym["ext190_test_variant"], v)
                s.call(sym["ext190_area_init"], keep=False).call(sym["ext190_area_release"], keep=False).dump(LOG, 0x100)
                got = calls(m.run(s)[0])
                self.assertEqual([x[0] for x in got], [PLAY, STOP] if want else [], (v, active))      # en quête aussi (phase 505, doc 651)
                if want:
                    self.assertEqual(code[got[0][1] - base:].split(b"\0")[0], want)

    def test_crochet_de_quete(self):
        """Phase 232 : ext190_quest_hook, s'il est posé, est appelé avec 1 au début d'une quête, avec 0 à sa fin, en premier."""
        sym = built()[2]
        for begin, fn in ((1, "ext190_quest_begin"), (0, "ext190_quest_end")):
            s = ep().w32(ACTIVE, 3).w32(sym["ext190_quest_hook"], TITLE).call(sym[fn], keep=False).dump(LOG, 0x1000)
            got = calls(machine().run(s)[0])
            self.assertEqual(got[0][:2], (TITLE, begin), fn)
            self.assertEqual([x[0] for x in got].count(TITLE), 1)
            plain = [x[0] for x in calls(machine().run(ep().w32(ACTIVE, 3).call(sym[fn], keep=False).dump(LOG, 0x1000))[0])]
            self.assertEqual([x[0] for x in got[1:]], plain)


@needs_qemu
@needs_build
class Ecrans(unittest.TestCase):
    def test_noms_du_crochet(self):
        """Phase 232 : ext190_prompt_name_hook donne le nom d'une ligne, en quête comme en jeu libre ; 0 garde celui du jeu."""
        img, seg, sym = built()
        stubs = [MENU, ITEM, FIT, LAY, STORY, CREATE]
        name = P + 0x300
        for hook_ret, active, want in ((name, 0, name), (0, 0, 0x1006)):
            m = Machine(img, {a: (0, False) for a in stubs} | {MENU: (P + 0x400, False), CREATE: (hook_ret, False)}, seg)
            s = ep().w32(ACTIVE, active).w32(UNLOCKED, 1).w32(TEXT, P + 0x600).w32(sym["ext190_prompt_name_hook"], CREATE)
            for k in range(16):
                s.w32(P + 0x600 + 4 * k, P + 0x700)
            for k in range(64):
                s.w32(P + 0x700 + 4 * k, 0x1000 + k)
            s.call(sym["ext190_open_prompt"], P, keep=False).dump(TEXT, 4).dump(LOG, 0x800)
            t, log = m.run(s)
            self.assertEqual(t, P + 0x600)
            ents = log_entries(log)
            self.assertEqual([x[1] for x in ents if stubs[x[0]] == CREATE], list(range(1, 11)))
            self.assertEqual([x[2] for x in ents if stubs[x[0]] == ITEM], [want])


    def test_teleporteur_principal(self):
        """Fonction d'origine du jeu, avec nos textes : neuf zones dans l'ordre, puis la table des textes est rendue."""
        img, seg, sym = built()
        stubs = [MENU, ITEM, FIT, LAY, STORY]
        m = Machine(img, {a: (0, False) for a in stubs} | {MENU: (P + 0x400, False)}, seg)
        code, base = next((b, a) for a, b in seg.items())
        # phase 195 : en Ep2, lignes selon les drapeaux (difficulté 0) ; octet 9 = 0x4B, 0x4C, 0x4E, 0x4F -> neuf zones
        for active, flags in ((3, 0x1B00), (3, 0), (0, 0)):
            s = ep().w32(ACTIVE, active).w32(UNLOCKED, 0 if active else 1).w32(TEXT, P + 0x600)
            s.w32(DIFFICULTY, 0).w32(QUEST_FLAGS + 8, flags)
            for k in range(16):
                s.w32(P + 0x600 + 4 * k, P + 0x700)
            for k in range(64):
                s.w32(P + 0x700 + 4 * k, 0x1000 + k)
            s.call(sym["ext190_open_prompt"], P, keep=False).dump(TEXT, 4).dump(LOG, 0x800)
            t, log = m.run(s)
            self.assertEqual(t, P + 0x600)
            items = [x for x in log_entries(log) if stubs[x[0]] == ITEM]
            if active:
                n = 9 if flags else 1
                self.assertEqual([code[x[2] - base:].split(b"\0")[0] for x in items], [b"A%d" % k for k in range(1, n + 1)])
                self.assertEqual([x[4] for x in items], list(range(n)))
            else:
                self.assertEqual([x[2] for x in items], [0x1006])

    def test_boss_en_ligne(self):
        """Phase 365 : 6x19 va au boss de l'arène s'il s'est branché, sinon à Dark Falz."""
        img, seg, sym = built()
        FALZ, BOSS = 0x8C1AD904, 0x8C145108
        self.assertEqual(struct.unpack_from("<I", img, 0x8C2F9160 - BASE)[0], sym["ext365_6x19"])
        for pose, want in ((0, 0), (BOSS, 1)):
            m = Machine(img, {FALZ: (0, False), BOSS: (0, False)}, seg)
            log = m.run(ep().w32(sym["ext365_boss_net"], pose).call(sym["ext365_6x19"], P + 0x400, keep=False).dump(LOG, 0x100))[0]
            self.assertEqual([x[:2] for x in log_entries(log)], [(want, P + 0x400)])

    def test_nom_telepipe(self):
        """Phase 364 : l'appareil de la ville nomme l'étage du Telepipe ; nom du crochet, sinon Ep2, sinon celui du jeu."""
        img, seg, sym = built()
        code, base = next((b, a) for a, b in seg.items())
        mot = lambda a: struct.unpack_from("<I", code, a - base)[0]
        lus = [struct.unpack_from("<I", img, a - BASE)[0] for a in (0x8C19225C, 0x8C192260, 0x8C192264)]
        self.assertEqual(lus, [sym["ext364_text"], sym["ext364_floors"], sym["ext364_add_floor"]])
        textes = mot(mot(lus[0]) + 4 * 11)                   # ce que lit TObjLuker_run_task : textes[11][ids[étage]]
        self.assertEqual([mot(textes + 4 * mot(lus[1] + 4 * k)) for k in range(18)], list(range(18)))
        ADD, name = 0x8C15712C, P + 0x300
        for hook, active, floor, want in ((None, 3, 1, b"A1"), (None, 3, 7, b"A7"), (None, 0, 5, 0x100A), (name, 0, 5, name), (0, 0, 2, 0x1007)):
            m = Machine(img, {ADD: (0, False), CREATE: (hook or 0, False)}, seg)
            s = ep().w32(ACTIVE, active).w32(TEXT, P + 0x600).w32(P + 0x600 + 44, P + 0x700)
            s.w32(sym["ext190_prompt_name_hook"], 0 if hook is None else CREATE)
            for k in range(64):
                s.w32(P + 0x700 + 4 * k, 0x1000 + k)
            log = m.run(s.call(lus[2], P + 0x400, floor, 5, 6, keep=False).dump(LOG, 0x400))[0]
            x, = [x for x in log_entries(log) if x[0] == 0]
            self.assertEqual((x[1], *x[3:5]), (P + 0x400, 5, 6))
            self.assertEqual(code[x[2] - base:].split(b"\0")[0] if isinstance(want, bytes) else x[2], want)

    def test_creation(self):
        """L'écran 24 est le nôtre ; les autres restent au jeu ; la musique du menu n'est pas relancée."""
        sym, m = built()[2], machine()
        s = ep().w32(NEXT, 24).w8(FLAG, 0).call(sym["ext190_screen_create"], keep=False)
        s.dump(SCREEN, 4).dump(P + 0x224, 4).dump(P + 0x218, 4).dump(FLAG, 4).dump(LOG, 0x100)
        o, cur, vt, flag, log = m.run(s)
        self.assertEqual((o, cur, flag & 0xFF, [x[0] for x in calls(log)]), (P + 0x200, 1, 0, [ALLOC, CTOR]))
        self.assertEqual(calls(log)[0][2], 0x158)
        self.assertTrue(0x8CF80000 <= vt < 0x8CFFFC00)
        log = m.run(ep().w32(NEXT, 4).call(sym["ext190_screen_create"], keep=False).dump(LOG, 0x100))[0]
        self.assertEqual([x[0] for x in calls(log)], [CREATE])
        s = ep().w32(NEXT, 24).call(sym["ext190_screen_create"], keep=False).dump(P + 0xA04, 4)
        s.w32(NEXT, 5).call(sym["ext190_screen_create"], keep=False).dump(P + 0xA04, 4)
        ours, after = m.run(s)                           # sous-titre : le nôtre, puis celui du jeu à l'écran suivant
        self.assertTrue(0x8CF80000 <= ours < 0x8CFFFC00)
        self.assertEqual(after, 0x777)

    def test_cadre_elargi(self):
        """Phase 466 : la place et la taille du cadre, élargies le temps de créer l'écran, sont rendues au jeu (écran du mode)."""
        img, seg, sym = built()
        f = lambda v: struct.unpack("<I", struct.pack("<f", v))[0]  # noqa: E731
        for width in (100, 500):
            m = Machine(img, {ALLOC: (P + 0x200, False), CTOR: (0, False), 0x8C04BC38: (width, False)}, seg)
            s = ep().w32(NEXT, 24)
            for k, v in enumerate((98.0, 364.0, 444.0, 84.0)):
                s.w32(0x8C3143A0 + 4 * k, f(v))
            got = m.run(s.call(sym["ext190_screen_create"], keep=False).dump(0x8C3143A0, 16))[0]
            self.assertEqual(struct.unpack("<4f", got), (98.0, 364.0, 444.0, 84.0), width)

    def test_textes_du_gc(self):
        """Phase 466 : la table de textes de la copie de travail reçoit quatre textes par langue, octets d'origine (textes inventés ici)."""
        e = tool("episode466")
        texts = {lang: [b"%s %d" % (lang.encode(), k) for k in range(4)] for lang in e.LANGS}
        texts["French"][2] = b"1\xe8re ?"
        src = (REPO / "ext/zone190/zone190.cpp").read_text(encoding="utf-8")
        out = e.replace(src, texts)
        self.assertIn(r'"1\350re \077"', out)
        self.assertNotIn("Forest, Caves", out)
        self.assertEqual(out.count('"English '), 4)
        self.assertLess(out.index('"Japanese 0"'), out.index('"English 0"'))      # ordre de `language`
        with self.assertRaises(SystemExit):
            e.replace("rien", texts)

    def test_choix(self):
        """A garde le choix et va à la difficulté ; B revient au mode sans rien changer."""
        img, seg, sym = built()
        for key, go, want in ((1, DIFF, 1), (2, NET, 0), (3, DIFF, 1)):
            m = machine(key=key)
            s = ep(0).w32(NEXT, 24).call(sym["ext190_screen_create"], keep=False).w32(P + 0x224, 1)
            for k in range(0x13C, 0x158):
                s.w8(P + 0x200 + k, 0)
            # case 2 + 1 de la vtable : run_task
            vt = m.run(ep(0).w32(NEXT, 24).call(sym["ext190_screen_create"], keep=False).dump(P + 0x218, 4))[0]
            base, code = next(iter(seg.items()))
            run = struct.unpack_from("<I", code, vt - base + 12)[0]
            s.w32(P + 0x220, 0).clear_log()
            for _ in range(8):
                s.call(run, P + 0x200, keep=False)
            got, log = m.run(s.dump(sym["ext190_episode"], 4).dump(LOG, 0x800))
            names = [x[0] for x in calls(log)]
            self.assertEqual((got, names.count(INPUT), names.count(CLOSE)), (want, 1, 1))
            self.assertEqual({n for n in names if n in (NET, DIFF)}, {go})

    def test_passages(self):
        sym, m = built()[2], machine()
        n, r = m.run(Script().call(sym["ext190_goto_episode"], keep=False).dump(NEXT, 4).dump(REQUEST, 4))
        self.assertEqual((n, r & 0xFF), (24, 1))
        e, log = m.run(ep().call(sym["ext190_title"], keep=False).dump(sym["ext190_episode"], 4).dump(LOG, 0x100))
        self.assertEqual((e, [x[0] for x in calls(log)]), (0, [TITLE]))


@needs(GC)
class Placements(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(REPO / "tools"))
        from convert import gsl
        cls.z = tool("zone190")
        cls.sets = {e.name: e.payload() for n in ("object", "enemy", "event") for e in gsl.read((GC / f"gsl_set_{n}.gsl").read_bytes())}
        cls.table = cls.z.gc_table((GC / cls.z.GC_TABLE).read_bytes())

    def test_table(self):
        """Aller-retour, zones vides comprises, et relocations relues comme le jeu le fait."""
        f = [[] for _ in range(18)]
        f[2], f[9] = [[], [("a", "bb", "c"), ("a", "a", "a")], []], [[("dddd", "e", "f")]]
        d = self.z.dc_table(f)
        self.assertEqual(self.z.read_table(d), f)
        at, n = struct.unpack_from("<2I", d, len(d) - 32)
        rel, pos = [], 0
        for k in struct.unpack_from(f"<{n}H", d, at):
            pos += 4 * k
            rel.append(pos)
        self.assertEqual((len(set(rel)), n), (n, 9 + 2 + 2 + 1))

    def test_table_du_dc(self):
        """Le même lecteur relit la table d'origine du jeu."""
        from test_donnees_lecture import disque
        t = self.z.read_table(disque().lire("SETDATATABLEOFF.REL"))
        self.assertEqual([len(v) for v in t][:8], [1, 1, 1, 6, 5, 6, 6, 6])
        self.assertTrue(t[0][0][0][0].startswith("map_city00"))

    def test_regles(self):
        """Chaque carte du GC : types connus, téléporteurs vers des zones prêtes, départs des deux genres."""
        z, seen, to = self.z, 0, {}
        z.zone152.OBJECTS.update({t: (t, "keep") for t in (0x13, 0x17, 0x18, 0x22, 0x23, 0x25, 0x27, 0x8B, 0x90, 0x167)})
        for floor, (_f, maps) in z.MAPS.items():
            for m in range(len(maps)):
                for name, _e in self.table[floor][m]:
                    o = self.sets[name + "o.dat"]
                    if floor >= 5:                       # objets de la jungle : table complète seulement à la construction
                        new = {struct.unpack_from("<H", o, i)[0] for i in range(0, len(o) - 0x43, 0x44)}
                        z.zone152.OBJECTS.update({t: (t, "keep") for t in new - set(z.zone152.OBJECTS) - z.JUNGLE_DROP})
                    objs = z.convert(o, floor)
                    kinds = [struct.unpack_from("<i", x, 0x34)[0] for x in objs if struct.unpack_from("<H", x)[0] == 0]
                    self.assertEqual((set(kinds), kinds.count(0)), ({0, 1}, kinds.count(1)), name)
                    to.setdefault(floor, set()).update(struct.unpack_from("<i", x, 0x34)[0] for x in objs
                                                       if struct.unpack_from("<H", x)[0] in (2, 0x19))
                    seen += 1
        self.assertEqual(seen, 24)
        self.assertEqual(to, {1: {0, 2}, 2: {1, 0xE}, 3: {0, 4}, 4: {3, 0x10}, 5: {0, 0xC}, 6: {5, 7}, 7: {5, 6}, 8: {5}, 9: {5}})


if __name__ == "__main__":
    unittest.main()
