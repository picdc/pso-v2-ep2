"""Connexion rapide (phase 157) : les écrans validés d'office, comparés à la vraie saisie du joueur.

Le côté « joueur » exécute les vrais constructeurs et run_task d'origine ; seuls l'allocation, les fenêtres et le son
sont des talons. Valider = bit 2 de l'état du menu (+0x80) ou bouton A, comme le font TWindowMenu et la manette."""
import functools
import random
import struct
import unittest

from common import BASE, exe
from test_code_machine import (BSS_END, LOG, USER, Machine, Script, image157, link157, log_entries, needs_build)

OBJ, MSG, MENU, ENTRIES, TEXT = (USER + 0x1000 * k for k in range(1, 6))
NEXT, REQUEST, GAME_MODE = 0x8C334B78, 0x8C4F3940, 0x8C42D600    # frontend_next_screen, _request ; game_mode
ISP, ISP_LEN = 0x8C472700, 0x600     # network_config_ready, isp_entries, numéros, identifiants, choix, mot de passe
ENTRY, PHONE, NAME, LAN_VALID, SELECTED = 0x8C472704, 0x8C472B0C, 0x8C472BBA, 0x8C472AEC, 0x8C472B00
TITLE, NOTICE_MODE, PRESS = 0x8C4ECF44, 0x8C527C80, 0x8C42D6C8   # ad_title_phase ; mode de l'avis ; boutons
CONN = 0x8C29718C
A_BUTTON = 4
HEAP_ALLOC, CLOSE, SOUND, CREATE_MENU, ADD_ITEM = 0x8C122AC8, 0x8C0DCB58, 0x8C05FF54, 0x8C157008, 0x8C157114
STUBS = {0x8C0330E4: (0, False),     # TObject_ctor
         HEAP_ALLOC: (0, False),     # pas de mémoire : les « new » du fond et du titre sont sautés par le jeu
         0x8C1CCC10: (0, False),     # frontend_camera_set_default
         0x8C119A54: (MSG, False),   # TWindowMessage_create_fit_height
         0x8C119B2C: (0, False), 0x8C11A0C0: (1, False),         # texte posé, texte entièrement affiché
         CREATE_MENU: (MENU, False), ADD_ITEM: (0, False), 0x8C1573F0: (0, False), 0x8C1575B8: (0, False),
         0x8C15751C: (0, False), CLOSE: (0, False), SOUND: (0, False), 0x8C23D620: (0, False),
         0x8C03311C: (0, False)}     # TObject_dtor
ORDER = list(STUBS)
NARGS = {ADD_ITEM: 4, 0x8C119B2C: 3, CREATE_MENU: 2, 0x8C119A54: 2, 0x8C1575B8: 2, HEAP_ALLOC: 2}    # sinon 1
# écran : constructeur, run_task, vtable, écran suivant (indice de 8C1CC4D4) ou None pour change_sequence(31)
SCREENS = {"frais": (0x8C1E5DCC, 0x8C1E5EC0, 0x8C2833E4, 9), "avis": (0x8C23D260, 0x8C23D36C, 0x8C2844F4, 20),
           "fai": (0x8C23DB30, 0x8C23DE20, 0x8C284510, 13), "regles": (0x8C260F10, 0x8C261008, 0x8C28C938, None)}
FIELDS = {"frais": 5, "avis": 5, "fai": 6, "regles": 5}      # mots de l'objet à partir de +0x20
FRAMES = 9                           # plus que l'attente la plus longue (5,5 images)


def setup(s, isp):
    """État commun : objet et fenêtres neufs, textes « %s », réglages FAI (octets posés tels quels)."""
    s.fill(OBJ, 0x77, 0x800).fill(MSG, 0, 0x100).fill(MENU, 0, 0x100).w32(MENU + 0x90, ENTRIES)
    for k in range(8):                       # entrées {drapeaux, valeur} : valeur = numéro de ligne (voir test_menus)
        s.w32(ENTRIES + 8 * k, 6).w32(ENTRIES + 8 * k + 4, k)
    s.fill(TEXT, 0, 0x300).data(TEXT + 0x2F0, b"%s").w32(0x8C477C80, TEXT)
    for k in range(32):
        s.w32(TEXT + 4 * k, TEXT + 0x100)
    for k in range(0x20):
        s.w32(TEXT + 0x100 + 4 * k, TEXT + 0x2F0)
    s.fill(ISP, 0, ISP_LEN).fill(0x8C527CC0, 0, 0x200).w32(REQUEST, 0).w32(NEXT, 0x55).fill(GAME_MODE, 0, 20)
    s.w8(TITLE, 0).w32(PRESS, 0).w8(NOTICE_MODE, isp.get("mode", 1)).w32(SELECTED, isp.get("selected", 0))
    s.w32(ISP, isp.get("bba", 0)).w32(LAN_VALID, isp.get("lan", 0))
    for e, (name, phones, password, valid) in enumerate(isp.get("entries", [])):
        s.data(NAME + e * 0x1D, name)
        for k, p in enumerate(phones):
            s.data(PHONE + (3 * e + k) * 0x1D, p)
        s.data(ENTRY + e * 0x124, b"id%d" % e).data(ENTRY + e * 0x124 + 0x1D, password)
        s.w32(ENTRY + e * 0x124 + 0x120, valid)
    return s.clear_log()


def snap(s, screen):
    s.dump(OBJ + 0x20, 4 * FIELDS[screen]).dump(NEXT, 4).dump(REQUEST, 4).dump(GAME_MODE, 20)
    return s.dump(ISP, ISP_LEN).dump(TITLE, 1).dump(LOG, 0x600)


SNAP = 7


def play(s, screen, player, line=1):
    """Un écran : constructeur, saisie du joueur si player, puis FRAMES images. Rend le nombre de relevés."""
    ctor, run, _vt, _next = SCREENS[screen]
    snap(s.call(ctor, OBJ, keep=False), screen)
    n = 1
    if player:
        s.call(run, OBJ, keep=False)                                  # texte affiché -> menu ou bouton
        if screen == "avis":
            s.w32(PRESS, A_BUTTON)
        elif screen == "fai":                                         # (menu déjà là : rien pendant cette image)
            s.w8(MENU + 0x80, 2).w8(MENU + 0x88, line).call(run, OBJ, keep=False)
            snap(s, screen)                                           # ligne acceptée : état 1
            n += 1
            s.w8(MENU + 0x88, 1)                                      # « Is this ISP OK? » : YES, ligne 1
        else:
            s.w8(MENU + 0x80, 2).w8(MENU + 0x88, 0)                   # première ligne : Oui
        snap(s.call(run, OBJ, keep=False).w32(PRESS, 0), screen)      # juste après la validation
        n += 1
    for _ in range(FRAMES):
        snap(s.call(run, OBJ, keep=False), screen)
        n += 1
    return n


class Snap:
    def __init__(self, raw):
        self.fields = struct.unpack(f"<{len(raw[0]) // 4}I", raw[0])
        self.next, self.request = raw[1], raw[2]
        self.mode, self.isp, self.title = raw[3], raw[4], raw[5]
        self.log = [(ORDER[e[0]], *e[1:1 + NARGS.get(ORDER[e[0]], 1)]) for e in log_entries(raw[6])]

    def state(self):
        return self.fields, self.next, self.request, self.mode, self.isp, self.title


def session(image, cases):
    """cases : [(écran, réglages, joueur ?, ligne, mot de connexion)] -> liste de listes de Snap."""
    s, sizes = Script(), []
    for screen, isp, player, line, conn in cases:
        setup(s, isp)
        if conn is not None:
            s.w32(CONN, conn)
        sizes.append(play(s, screen, player, line))
    out, res, o = Machine(image, STUBS).run(s), [], 0
    for n in sizes:
        res.append([Snap(out[o + SNAP * k:o + SNAP * (k + 1)]) for k in range(n)])
        o += SNAP * n
    return res


def entry(name=b"user", phones=(b"5551234",), password=b"secret", valid=1):
    return name, phones, password, valid


FULL = dict(entries=[entry(b"user1", password=b"pass1"), entry(b"user2", password=b"pass2")])


@functools.lru_cache(None)
def patched(conn=1, with156=False):
    return image157(conn=conn, with156=with156)


@needs_build
class SaisieDuJoueur(unittest.TestCase):
    """Les états et choix écrits par le patch sont ceux que la vraie saisie produit, image par image."""

    def same(self, screen, isp, line=1, conn=1, with156=False):
        want = session(exe(), [(screen, isp, True, line, None)])[0][-FRAMES - 1:]       # après la validation
        got = session(patched(conn, with156), [(screen, isp, False, line, None)])[0]
        self.assertEqual(len(want), len(got))
        for i, (w, g) in enumerate(zip(want, got)):
            self.assertEqual(g.state(), w.state(), f"{screen}, image {i} après la validation")
        self.assertEqual(want[0].fields[0], 2, "l'essai n'a pas validé l'écran")
        # le patch n'ouvre, ne ferme et ne fait sonner aucune fenêtre
        self.assertFalse({a for a, *_x in got[-1].log} & {CLOSE, SOUND, CREATE_MENU, ADD_ITEM, 0x8C119A54})
        return got[-1]

    def check_next(self, end, screen):
        nxt = SCREENS[screen][3]
        if nxt is None:                          # change_sequence(31) : numérotation
            self.assertEqual(struct.unpack("<5I", end.mode), (0, 31, 0, 0, 1))
        else:
            self.assertEqual((end.next, end.request), (nxt, 1))

    def test_frais(self):
        for isp in (FULL, dict(entries=[entry(valid=0), entry()]), dict(lan=1), dict(bba=1, lan=1)):
            self.check_next(self.same("frais", isp), "frais")

    def test_avis(self):
        self.check_next(self.same("avis", FULL), "avis")

    def test_fai(self):
        for with156 in (False, True):
            for conn, line in ((1, 1), (2, 5)):
                end = self.same("fai", FULL, line, conn, with156)
                self.check_next(end, "fai")
                # la numérotation (8C0357EC) lit l'entrée courante isp_entries[2] : c'est bien le FAI demandé
                self.assertEqual(end.isp[4 + 2 * 0x124:][:3], b"id%d" % (conn - 1))
                self.assertEqual(end.isp[0x8C472CE9 - ISP:][:6], b"pass%d\0" % conn)

    def test_regles(self):
        self.check_next(self.same("regles", FULL), "regles")

    def test_menus(self):
        """Lignes des menus d'origine : 0 = Oui (il mène plus loin, 1 = Non revient au menu) ; FAI 1 et 2 en 1 et 5."""
        for screen in ("frais", "regles", "fai"):
            log = session(exe(), [(screen, FULL, True, 1, None)])[0][-1].log
            rows = [e[4] for e in log if e[0] == ADD_ITEM]                          # r7 = valeur de la ligne
            self.assertEqual(rows, [*range(8), 0, 1, 2] if screen == "fai" else [0, 1])
            on = [e[4] for e in log if e[0] == ADD_ITEM and e[3] == 6]              # r6 = 6 : ligne choisissable
            self.assertEqual(on, [1, 5, 1, 2] if screen == "fai" else [0, 1])

    def test_destructeur(self):
        """Destructeur de chaque écran validé d'office : aucun menu ni message à marquer, rien de fermé."""
        for screen, (ctor, run, vt, _n) in SCREENS.items():
            dtor = struct.unpack_from("<I", exe(), vt + 8 - BASE)[0]
            s = setup(Script(), FULL).call(ctor, OBJ, keep=False).call(run, OBJ, keep=False).clear_log()
            s.call(dtor, OBJ, 0, keep=False).dump(LOG, 0x200).dump(MENU, 8).dump(MSG, 8)
            log, menu, msg = Machine(patched(), STUBS).run(s)
            self.assertEqual([ORDER[e[0]] for e in log_entries(log)], [0x8C03311C], screen)
            self.assertEqual((menu, msg), (bytes(8), bytes(8)), screen)

    def test_aucune_autre_ecriture(self):
        """Tout le .bss après le choix du FAI : identique à celui laissé par le joueur."""
        res = []
        for image, player in ((exe(), True), (patched(), False)):
            s = setup(Script(), FULL)
            play(s, "fai", player)
            res.append(Machine(image, STUBS).run(s.dump(0x8C419060, BSS_END - 0x8C419060))[-1])
        self.assertEqual([hex(0x8C419060 + i) for i in range(len(res[0])) if res[0][i] != res[1][i]][:8], [])


    def test_parcours_complet(self):
        """Du choix « en ligne » à la numérotation, par la vraie fabrique d'écrans 8C1CC4D4, sans aucune touche."""
        stubs = dict(STUBS)
        stubs.update({HEAP_ALLOC: (OBJ, False), 0x8C1987FC: (0, False), 0x8C199BF0: (0, False),      # fond, titre
                      0x8C1E7C30: (1, False)})                   # numéro de série et clé déjà sauvés
        runs = {7: "frais", 12: "avis", 14: "fai", 13: "regles"}
        path, card = [7, 9, 8, 12, 20, 10, 14, 13], USER + 0x8000
        for image, bba in ((patched(), 0), (patched(2, True), 0), (patched(), 1)):
            s = setup(Script(), dict(FULL, bba=bba)).fill(card, 0x41, 0x1400).w32(0x8C4EC4E4, card).w8(NOTICE_MODE, 0)
            s.w32(NEXT, path[0])
            for k in path:
                s.w32(REQUEST, 0).call(0x8C1CC4D4, keep=False)   # 8C1CC1F0 remet la demande à 0 avant de créer
                for _ in range(FRAMES if k in runs and not (k == 14 and bba) else 0):
                    s.call(SCREENS[runs[k]][1], OBJ, keep=False)
                s.dump(NEXT, 4)
            *nxt, mode = Machine(image, stubs).run(s.dump(GAME_MODE, 20))
            self.assertEqual(nxt, [*path[1:], 13])
            self.assertEqual(struct.unpack("<5I", mode), (0, 31, 0, 0, 1))
        s.dump(NEXT, 4)
        self.assertEqual(Machine(exe(), stubs).run(s)[0], 7, "contre-épreuve : sans patch, le premier écran attend")


@needs_build
class Repli(unittest.TestCase):
    """Sans réglage utilisable, l'écran d'origine s'affiche, à l'octet près."""

    def normal(self, screen, isp, conn=1, image=None):
        a = session(exe(), [(screen, isp, True, 1, None)])[0]
        b = session(image or patched(conn), [(screen, isp, True, 1, None)])[0]
        self.assertEqual([x.state() for x in b], [x.state() for x in a], (screen, isp))
        self.assertEqual(b[-1].log, a[-1].log)
        self.assertIn(CREATE_MENU if screen == "fai" else 0x8C119A54, {e[0] for e in b[0].log})

    def test_aucune_connexion(self):
        self.normal("frais", {})
        self.normal("fai", {})

    def test_avis_du_menu_titre(self):
        self.normal("avis", dict(FULL, mode=0))

    def test_fai_absent(self):
        self.normal("fai", dict(entries=[entry(b""), entry()]), conn=1)
        self.normal("fai", dict(entries=[entry(), entry(phones=())]), conn=2)
        self.normal("fai", dict(entries=[entry(phones=(b"\xff" * 7,))]), conn=1)       # flash vierge

    def test_ecrans_non_choisis(self):
        """--ecrans : un écran non demandé garde son comportement, un écran demandé est validé."""
        for chosen in (["fai"], ["frais", "avis"], ["regles"]):
            image = image157(screens=chosen)
            for screen in SCREENS:
                if screen in chosen:
                    self.assertEqual(session(image, [(screen, FULL, False, 1, None)])[0][0].fields[0], 2)
                else:
                    self.normal(screen, FULL, image=image)

    def test_adaptateur_haut_debit(self):
        """8C472700 = 1 : le constructeur saute lui-même le choix du FAI, avant notre branchement."""
        for image in (exe(), patched()):
            first = session(image, [("fai", dict(FULL, bba=1), False, 1, None)])[0][0]
            self.assertEqual((first.next, first.request, first.fields[0]), (13, 1, 0))


@needs_build
class Hasard(unittest.TestCase):
    """Réglages FAI tirés au hasard (graine fixe) : le patch valide si et seulement si le jeu accepterait la ligne."""

    @classmethod
    def setUpClass(cls):
        rng, cls.cases = random.Random(157), []

        def text(n):
            return rng.choice([b"", b"\xff", b"\x00x", bytes(rng.randrange(1, 256) for _ in range(rng.randrange(1, n)))])

        for _ in range(400):
            isp = dict(selected=rng.randrange(2), lan=rng.randrange(2), bba=int(rng.random() < 0.1), entries=[
                (text(0x1C), [text(0x1C) for _ in range(3)] if rng.random() < 0.8 else [], text(0x11), rng.randrange(3))
                for _ in range(2)])
            cls.cases.append((isp, rng.choice([1, 1, 1, 2, 2, 2, 0, 3, 0xFFFFFFFF])))

    def compare(self, image):
        """[(accepté par le jeu, validé par le patch, même état)] pour l'écran du FAI."""
        jeu = session(exe(), [("fai", i, True, 5 if c == 2 else 1, None) for i, c in self.cases])
        ours = session(image, [("fai", i, False, 1, c) for i, c in self.cases])
        out = []
        for (isp, c), w, g in zip(self.cases, jeu, ours):
            accepted = c in (1, 2) and not isp["bba"] and w[1].fields[0] == 1
            done = g[0].fields[0] == 2
            if accepted:
                same = [x.state() for x in g] == [x.state() for x in w[-FRAMES - 1:]]
            else:                                # écran normal : comme l'original juste après le constructeur
                same = g[0].state() == w[0].state() and g[0].log == w[0].log
            out.append((accepted, done, same))
        return out

    def test_fai(self):
        res = self.compare(patched())
        self.assertEqual([i for i, (a, d, same) in enumerate(res) if a != d or not same], [])
        self.assertGreater(sum(a for a, _d, _s in res), 20)
        self.assertGreater(sum(not a for a, _d, _s in res), 20)

    def test_frais(self):
        jeu = session(exe(), [("frais", i, True, 1, None) for i, _c in self.cases])
        ours = session(patched(), [("frais", i, False, 1, None) for i, _c in self.cases])
        for (isp, _c), w, g in zip(self.cases, jeu, ours):
            if w[-1].next == 9:                  # « Oui » mène à la suite, pas à TAdIspNotFound (6)
                self.assertEqual([x.state() for x in g], [x.state() for x in w[-FRAMES - 1:]], isp)
            else:
                self.assertEqual((w[-1].next, g[0].state(), g[0].log), (6, w[0].state(), w[0].log), isp)

    def test_mutations_vues(self):
        """Constantes changées dans le code du patch : chacune est vue."""
        _payload, nm = link157()
        at, end = nm["_conn157_isp_select"], nm["_conn157_server_rules"]
        for old, new, what in ((0xE005, 0xE004, "ligne 5 -> 4"), (0xE002, 0xE003, "état 2 -> 3")):
            img = bytearray(patched())
            hits = [a for a in range(at, end, 2)
                    if struct.unpack_from("<H", img, a - BASE)[0] & 0xF0FF == old]
            self.assertTrue(hits, what)
            for a in hits:
                img[a - BASE] = new & 0xFF
            self.assertTrue(any(x != y or not same for x, y, same in self.compare(bytes(img))), what)


if __name__ == "__main__":
    unittest.main()
