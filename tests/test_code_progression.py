"""Progression partagée (phases 155, 156 et patch newserv) : le vrai code du jeu, avec et sans patch.

Une pose « en ligne » suit le vrai chemin : 8C177B24 quest_flag_set_or_send (séquence 16) -> 8C1A7614 -> 8C036BEC
send_subcommand -> 8C037048 dispatch_subcommand -> entrée 0x75 de la table. Une pose « reçue » passe par
8C036F7C dispatch_received_subcommands. Seul l'envoi au serveur (8C02F0C4) est un talon."""
import functools
import random
import struct
import unittest

from common import BASE, EXE, exe, functions, needs, u32
from test_code_image import owner, pool_load, starts, u16
from test_code_machine import (BSS_END, LOG, USER, Machine, Script, ext_image, image156, image157, image_newserv,
                               link156, log_entries, needs_build, needs_qemu)

MODE = 0x8C42D600                    # game_mode.mode, lu par 8C01C25C get_current_sequence
OFFLINE, ONLINE = 15, 16             # 8C05BE5C is_offline_game, 8C05BE44 is_online_game
FLAGS, DIFF, PART2P = 0x8C4EC1E0, 0x8C480EC0, 0x8C4EC4E4
CHALLENGE, BATTLE = 0x8C527F40, 0x8C42D95C   # challenge_mode_ctrl ; battle_rules.enabled (8C244718)
ROOT_PROTOCOL, SEND = 0x8C429500, 0x8C02F0C4
WARPS = 0x8C4F3660                   # main_warp_unlocked
SET_OR_SEND, RECEIVED, LOAD, SAVE = 0x8C177B24, 0x8C036F7C, 0x8C177AF8, 0x8C177E6C
WARP_RULES, QUEST_REFRESH, DIFF_CTOR = 0x8C1BE398, 0x8C22F230, 0x8C0EC750
PART2, PART2_LEN, AT = USER + 0x1000, 0x400, 0x44      # fiche factice ; CharPart2.quest_flags en +0x44
PACKET = USER + 0x100
CITY, FOREST1 = 0, 1

# Ce que la phase 155 promet de recopier (docs/dc/257 §3.1), avec l'équivalent hors ligne.
COPIED = {0x14, 0x16, 0x17, 0x1E, 0x20, 0x29, 0x2A, *range(0x2C, 0x31), *range(0x32, 0x38)}
OFFLINE_EQ = {0x17: 0x18, 0x20: 0x21, 0x2A: 0x30}


def bit(d, n):
    """(octet, masque) du drapeau n de la difficulté d dans les 4 x 0x80 octets."""
    return d * 0x80 + n // 8, 0x80 >> n % 8


def flags(*pairs):
    b = bytearray(0x200)
    for d, n in pairs:
        o, m = bit(d, n)
        b[o] |= m
    return bytes(b)


def pairs(b):
    return {(d, n) for d in range(4) for n in range(0x400) if b[bit(d, n)[0]] & bit(d, n)[1]}


@functools.lru_cache(None)
def forms():
    """nom -> (exécutable en mémoire, segments)."""
    return {"155 (extension)": ext_image("progress155"), "156 (exécutable)": (image156(), {}),
            "patch newserv": (image_newserv(), {}), "156 + 157": (image157(with156=True), {})}


def machine(image, extra=None, stubs=None):
    return Machine(image, {SEND: (0, True), **(stubs or {})}, extra)


def base_script(mode=ONLINE, part2=PART2):
    s = Script().w32(MODE, mode).w32(ROOT_PROTOCOL, 0x1234).w32(PART2P, part2).w32(DIFF, 0)
    return s.fill(PART2, 0, PART2_LEN)


def receive(s, flag, action):
    """6x75 d'un autre joueur ou du serveur, par la voie de réception du jeu."""
    s.data(PACKET, struct.pack("<BBHHH", 0x75, 2, 0, flag & 0xFFFF, action))
    return s.call(RECEIVED, PACKET, 8, keep=False)


@functools.lru_cache(None)
def played_online(form):
    """Pour chaque (difficulté, drapeau < 0x80) : fiche après la pose en ligne par ce client seul."""
    img, extra = forms()[form] if form else (exe(), {})
    s = base_script()
    keys = [(d, f) for d in range(4) for f in range(0x80)]
    for d, f in keys:
        s.fill(PART2, 0, PART2_LEN).fill(FLAGS, 0, 0x200).w32(DIFF, d).call(SET_OR_SEND, f, keep=False)
        s.dump(PART2 + AT, 0x200)
    return dict(zip(keys, machine(img, extra).run(s)))


@functools.lru_cache(None)
def warp_bits(mode):
    """Règle du téléporteur principal relevée sur le vrai code : drapeau seul posé -> zones ouvertes."""
    s = base_script(mode)
    for f in range(0x400):
        s.fill(FLAGS, 0, 0x200).data(FLAGS + f // 8, bytes([0x80 >> f % 8])).w32(WARPS, 0)
        s.call(WARP_RULES, keep=False).dump(WARPS, 4)
    return {f: w for f, w in enumerate(machine(exe()).run(s)) if w != 1}      # bit 0 : Forêt, toujours ouverte


def warps_offline(cards):
    """Zones ouvertes hors ligne pour chaque (fiche, difficulté), après le vrai chargement 8C177AF8."""
    s = base_script(OFFLINE)
    for card, d in cards:
        s.fill(PART2, 0, PART2_LEN).data(PART2 + AT, card).w32(DIFF, d).w32(WARPS, 0)
        s.call(LOAD, keep=False).call(WARP_RULES, keep=False).dump(WARPS, 4)
    return machine(exe()).run(s)


def story_flag_sites():
    """Appels à quest_flag_set_or_send du code du jeu : ({drapeau constant: fonctions}, fonctions à drapeau variable)."""
    const, var = {}, set()
    for pc in range(0x8C010000, 0x8C26C140, 2):
        if pool_load(exe(), pc) != SET_OR_SEND:
            continue
        reg, who = u16(exe(), pc) >> 8 & 15, functions()[owner(pc)][0]
        jsr = next((p for p in range(pc + 2, min(pc + 64, starts()[starts().index(owner(pc)) + 1]), 2)
                    if u16(exe(), p) in (0x400B | reg << 8, 0x402B | reg << 8)), None)
        imm = None
        if jsr:                                  # dernier « mov #imm,r4 » : délai du jsr, puis juste avant
            for q in (jsr + 2, jsr - 2, jsr - 4, jsr - 6):
                w = u16(exe(), q)
                if w >> 8 == 0xE4:
                    imm = w & 0xFF
                if w >> 8 == 0xE4 or w & 0xFF0F == 0x6403 or w & 0xFF0F == 0x040E:
                    break
        if imm is None:
            var.add(who)
        else:
            const.setdefault(imm, set()).add(who)
    return const, var


@needs_qemu
class Lecteurs(unittest.TestCase):
    """Règles d'origine, relevées en exécutant le vrai code (pas recopiées de la doc)."""

    def test_format_de_la_fiche(self):
        # 8C177AF8 charge exactement part2 + 0x44, 0x200 octets ; 8C177E6C les y remet hors ligne, jamais en ligne
        rng = random.Random(1)
        card, ram = rng.randbytes(PART2_LEN), rng.randbytes(0x200)
        s = base_script(OFFLINE).data(PART2, card).call(LOAD, keep=False).dump(FLAGS - 4, 0x208).dump(PART2, PART2_LEN)
        s.data(FLAGS, ram).w32(MODE, ONLINE).call(SAVE, keep=False).dump(PART2, PART2_LEN)
        s.w32(MODE, OFFLINE).call(SAVE, keep=False).dump(PART2, PART2_LEN)
        loaded, after_load, online, offline = machine(exe()).run(s)
        self.assertEqual(loaded, bytes(4) + card[AT:AT + 0x200] + bytes(4))
        self.assertEqual(after_load, card)
        self.assertEqual(online, card, "la sauvegarde en ligne d'origine ne recopie rien (cause de la phase 155)")
        self.assertEqual(offline, card[:AT] + ram + card[AT + 0x200:])

    def test_position_du_bit(self):
        # 8C177C24 pose, 8C177DDC relit : drapeau n = bit (7 - n % 8) de l'octet d x 0x80 + n / 8
        s = base_script(OFFLINE)
        keys = [(d, n) for d in range(4) for n in range(0, 0x400, 5)] + [(3, 0x3FF), (0, 7), (0, 8)]
        for d, n in keys:
            s.fill(FLAGS, 0, 0x200).call(0x8C177C24, d, n, keep=False).dump(FLAGS, 0x200).call(0x8C177DDC, d, n)
        out = machine(exe()).run(s)
        for i, (d, n) in enumerate(keys):
            self.assertEqual((out[2 * i], out[2 * i + 1]), (flags((d, n)), 1), (d, n))

    def test_teleporteur(self):
        # Grottes 4, Mines 0x20, Ruines 0x80
        self.assertEqual(warp_bits(ONLINE), {0x17: 5, 0x20: 0x21, 0x2A: 0x81})
        self.assertEqual(warp_bits(OFFLINE), {0x18: 5, 0x21: 0x21, 0x30: 0x81})


@needs_build
class Progression(unittest.TestCase):
    def test_chaque_zone_gagnee_en_ligne_s_ouvre_hors_ligne(self):
        """Le drapeau posé en ligne ouvre hors ligne les mêmes zones, dans la même difficulté seulement."""
        on, off = warp_bits(ONLINE), warp_bits(OFFLINE)
        for form in forms():
            cards = played_online(form)
            keys = [(d, f, e) for d in range(4) for f in sorted(on | off) for e in range(4)]
            got = warps_offline([(cards[d, f], e) for d, f, e in keys])
            for (d, f, e), w in zip(keys, got):
                want = on.get(f, 1) | (off[f] if f == 0x30 else 0) if d == e else 1
                self.assertEqual(w, want, f"{form} : drapeau {f:02X} en difficulté {d}, hors ligne en {e}")

    def test_sans_patch_rien_n_est_garde(self):
        """Contre-épreuve : l'exécutable d'origine perd tout ; le test précédent échouerait."""
        self.assertFalse(any(any(c) for c in played_online(None).values()))

    def test_drapeaux_recopies(self):
        for form in forms():
            for (d, f), card in played_online(form).items():
                want = {(d, f), (d, OFFLINE_EQ.get(f, f))} if f in COPIED else set()
                self.assertEqual(pairs(card), want, f"{form} : drapeau {f:02X}, difficulté {d}")

    @unittest.expectedFailure
    def test_defaut_mines_atteintes(self):
        """DÉFAUT des phases 155 et 156 : 0x28 (Mines atteintes, posé par 8C1887FC area_machine1_init) n'est pas
        recopié, alors que Forêt 0x14, Grottes 0x1E et Ruines 0x30 le sont. Le Principal hors ligne le lit."""
        self.assertIn((0, 0x28), pairs(played_online("156 (exécutable)")[0, 0x28]))

    def test_lecteurs_hors_ligne_couverts(self):
        """Tout drapeau d'histoire (< 0x64) qui change un déblocage hors ligne est écrit par une victoire en ligne."""
        written = {f for c in played_online("156 (exécutable)").values() for _d, f in pairs(c)}
        # quêtes : tous les drapeaux posés sauf un ; ceux dont l'absence retire une quête (8C22F230 -> 8C22F250)
        s = base_script(OFFLINE)
        for f in [None, *range(0x64)]:
            s.fill(FLAGS, 0xFF, 0x200)
            if f is not None:
                s.data(FLAGS + f // 8, bytes([0xFF ^ 0x80 >> f % 8]))
            s.call(QUEST_REFRESH, keep=False).dump(FLAGS, 0x80)
        full, *rest = machine(exe()).run(s)
        quests = {f for f, r in enumerate(rest) if r[0x64 // 8 + 1:] != full[0x64 // 8 + 1:]}
        self.assertEqual(quests, {0x18, 0x21, 0x30})
        self.assertLessEqual(quests | set(warp_bits(OFFLINE)), written)

    def test_quetes_hors_ligne(self):
        """Boss vaincu en ligne : le guichet hors ligne donne les mêmes quêtes qu'après le Principal."""
        done = [0x65, 0x67, 0x6B, 0x7F, 0x8B, 0x8D]          # quêtes préalables lues par 8C22F250
        for form in forms():
            for f, eq in OFFLINE_EQ.items():
                cards = []
                for card in (played_online(form)[0, f], flags((0, eq)), bytes(0x200)):
                    cards.append(bytes(a | b for a, b in zip(card, flags(*[(0, q) for q in done]))))
                s = base_script(OFFLINE)
                for card in cards:
                    s.data(PART2 + AT, card).call(LOAD, keep=False)
                    s.call(QUEST_REFRESH, keep=False).dump(FLAGS, 0x200)
                res = [{n for _d, n in pairs(x) if n >= 0x64} for x in machine(exe()).run(s)]
                self.assertEqual(res[0], res[1], f"{form} : {f:02X}")
                self.assertGreater(res[0], res[2], f"{f:02X} ne débloque aucune quête : essai vide")

    def test_difficultes(self):
        """8C0EC750 : Dark Falz vaincu en ligne (0x35 en Normal, 0x37 au-delà) ouvre la difficulté suivante."""
        stubs = {0x8C0330E4: (0, False), 0x8C122AC8: (0, False), 0x8C119A54: (USER + 0x3000, False),
                 0x8C119B2C: (0, False), 0x8C1B02C0: (0, False), 0x8C227FC8: (0, False)}
        obj, texts = USER + 0x2000, USER + 0x4000

        def maximum(card):
            s = base_script(OFFLINE).data(PART2 + AT, card).call(LOAD, keep=False)
            s.w32(0x8C477C80, texts).w32(texts + 15 * 4, texts + 0x100)      # language_text[15]
            s.call(DIFF_CTOR, obj, keep=False).dump(obj + 0x178, 4)
            return machine(exe(), stubs=stubs).run(s)[0]

        cards = played_online("156 (exécutable)")
        for f in range(0x32, 0x38):
            got = [maximum(cards[d, f]) for d in range(4)]
            self.assertEqual(got, [int(f == 0x35), int(f == 0x37), int(f == 0x37), 0], f"{f:02X}")
        ultimate = bytes(a | b | c for a, b, c in zip(cards[0, 0x35], cards[1, 0x37], cards[2, 0x37]))
        self.assertEqual(maximum(ultimate), 3)
        self.assertEqual(maximum(played_online(None)[0, 0x35]), 0)

    def test_remise_a_zero_de_la_ville(self):
        """Hors ligne, 0x2A sans 0x41 remet l'histoire à zéro une fois (8C1AA108) : les Ruines restent ouvertes."""
        stubs = {a: (0, False) for a in (0x8C186F5C, 0x8C09D790, 0x8C187564, 0x8C0B4F10)}
        s = base_script(OFFLINE).data(PART2 + AT, played_online("156 (exécutable)")[0, 0x2A]).call(LOAD, keep=False)
        s.call(0x8C1AA108, keep=False).dump(WARPS, 4).call(0x8C177D48, 0x41).call(WARP_RULES, keep=False).dump(WARPS, 4)
        self.assertEqual(machine(exe(), stubs=stubs).run(s), [0, 1, 0x81])


@needs(EXE)
class Ecrivains(unittest.TestCase):
    """Les drapeaux d'histoire que le code du jeu pose, comparés à la liste du patch."""

    @classmethod
    def setUpClass(cls):
        cls.const, cls.var = story_flag_sites()

    def test_drapeaux_connus(self):
        # drapeau non constant au site d'appel : scripts (qop_*), outil de mise au point, monuments (0x2C..0x2E lus
        # dans l'objet), Vol Opt rencontré (0x29, registre chargé plus tôt), quêtes hors ligne (0x86.. lus du pool)
        self.assertEqual({w for w in self.var if not w.startswith("qop_")},
                         {"TSeqVarsEdit_toggle_quest_flag", "TOMonumentAncient02_set_state", "TBoss3Volopt_ctor",
                          "offline_quest_apply_unlock_rules"})
        self.assertEqual(self.const[0x28], {"area_machine1_init"})
        story = {f for f in self.const if f < 0x64}
        # 0x28 : défaut, voir test_defaut_mines_atteintes ; 0x41 : posé hors ligne seulement
        self.assertEqual(story - COPIED, {0x28, 0x41})
        self.assertEqual(COPIED - story, {0x29, 0x2C, 0x2D, 0x2E})


@needs_build
class Differentiel(unittest.TestCase):
    """Même suite de commandes tirées au hasard (graine fixe), sur l'original et sur chaque forme du patch."""

    @classmethod
    def setUpClass(cls):
        rng, cls.steps = random.Random(0x158), []
        for _ in range(500):
            f = rng.choice([rng.choice(sorted(COPIED)), rng.randrange(0x80), rng.randrange(0x410)])
            cls.steps.append(dict(
                mode=rng.choice([ONLINE] * 6 + [OFFLINE, 2]), diff=rng.choice([0, 1, 2, 3] * 3 + [4, 0xFFFFFFFF]),
                chal=rng.choice([0] * 7 + [USER]), battle=rng.choice([0] * 7 + [1, 2]),
                card=rng.choice([PART2] * 9 + [0]), remote=rng.random() < 0.25,
                action=rng.choice([0, 0, 0, 1, 2]), flag=f, floor=rng.choice([CITY, FOREST1, 10, 14])))
        cls.base = cls.play(exe())

    @classmethod
    def play(cls, image, extra=None):
        rng = random.Random(7)
        s = base_script().data(PART2, rng.randbytes(AT)).data(PART2 + AT + 0x200, rng.randbytes(PART2_LEN - AT - 0x200))
        for t in cls.steps:
            s.w32(MODE, t["mode"]).w32(DIFF, t["diff"]).w32(CHALLENGE, t["chal"]).w32(0x8C45C904, t["floor"])
            s.w8(BATTLE, t["battle"]).w32(PART2P, t["card"]).clear_log()
            if t["remote"]:
                receive(s, t["flag"], t["action"])
            elif t["action"]:                    # effacement local : 8C1A7614 send_quest_flag_6x75(drapeau, action)
                s.call(0x8C1A7614, t["flag"], t["action"], keep=False)
            else:
                s.call(SET_OR_SEND, t["flag"], keep=False)
            s.dump(FLAGS, 0x200).dump(PART2, PART2_LEN).dump(LOG, 96)
        out = machine(image, extra).run(s)
        sent = [[(e[1], e[3], e[5] & 0xFFFF, e[6]) for e in log_entries(x)] for x in out[2::3]]   # +2 : non initialisé
        return out[0::3], out[1::3], sent

    def model(self):
        """Fiche attendue, écrite d'après la spec (docs/dc/257 §3.1), sans lire le code du patch."""
        card, out = set(), []
        for t in self.steps:
            # une pose locale hors séquence 16 n'envoie pas de 6x75 ; 8C1A7614 en envoie une dans tous les modes
            if (t["mode"] == ONLINE and not t["remote"] and t["action"] == 0 and not t["chal"] and t["battle"] != 1
                    and t["card"] and t["diff"] < 4 and t["flag"] in COPIED):
                card |= {(t["diff"], t["flag"]), (t["diff"], OFFLINE_EQ.get(t["flag"], t["flag"]))}
            out.append(flags(*card))
        return out

    def test_formes(self):
        f0, p0, s0 = self.base
        self.assertEqual(p0, [p0[0]] * len(p0), "l'original n'écrit jamais la fiche")
        want = [p0[0][:AT] + m + p0[0][AT + 0x200:] for m in self.model()]
        self.assertGreater(len(set(want)), 20, "tirage trop pauvre")
        for name, (img, extra) in forms().items():
            with self.subTest(name):
                fl, p2, sent = self.play(img, extra)
                self.assertEqual(fl, f0, "quest_flags en RAM : comportement d'origine")
                self.assertEqual(sent, s0, "commandes envoyées au serveur : comme l'original")
                bad = next((i for i in range(len(want)) if p2[i] != want[i]), None)
                self.assertIsNone(bad, bad is not None and f"pas {bad} : {self.steps[bad]}")

    def test_mutation_vue(self):
        """De Rol Le (0x20) retiré de la liste dans le code du patch : le différentiel le voit."""
        _payload, nm = link156()
        img, at = bytearray(image156()), nm["_ext155_is_progress_flag"]
        o = next(a for a in range(at, nm["_ext155_offline_flag"], 2) if u16(img, a) == 0x8820)   # cmp/eq #0x20,r0
        img[o - BASE] = 0x28
        _f, p2, _s = self.play(bytes(img))
        self.assertNotEqual([x[AT:AT + 0x200] for x in p2], self.model())

    def test_aucune_autre_ecriture(self):
        """Dragon vaincu en ligne : tout le .bss et les données sont comme sans patch ; seule la fiche change."""
        s = base_script().call(SET_OR_SEND, 0x17, keep=False).dump(0x8C28FB30, BSS_END - 0x8C28FB30).dump(PART2, PART2_LEN)
        ram0, card0 = machine(exe()).run(s)
        img, extra = forms()["156 (exécutable)"]
        ram1, card1 = machine(img, extra).run(s)
        payload, _nm = link156()
        ours = set(range(0x8C296E00, 0x8C296E00 + len(payload))) | set(range(0x8C2F91F0, 0x8C2F91F4))
        self.assertEqual({0x8C28FB30 + i for i in range(len(ram0)) if ram0[i] != ram1[i]} - ours, set())
        self.assertEqual((card0, card1[AT:AT + 0x200]), (bytes(PART2_LEN), flags((0, 0x17), (0, 0x18))))

    def test_portee_6x75(self):
        """La 6x75 est servie au salon, en ville et sur les champs : le branchement vaut partout."""
        self.assertEqual(u32(0x8C2F91EC), 0x00070075)


if __name__ == "__main__":
    unittest.main()
