"""Invariants des menus (phase 160, lot 8) : briques de menu, écrans du titre, menus en jeu, textes.

Le vidage est en ville ; on détruit sa scène et on appelle la vraie mise en route du titre. Ensuite la vraie boucle
d'images (frontend_mode_run) tourne, avec une fausse manette lue par le vrai code du jeu. Sont remplacés : la carte
mémoire (présence, fichiers, place), les lectures du disque, le son et l'affichage. Voir docs/dc/275-invariants-menus.md."""
import random
import re
import struct
import unicodedata

import essais as E
from banc import ARENA, en_flottant, flottant
from invariants import noms
from invariants_objets import SORTIE, Jeu, regle
from invariants_sauvegarde import CLES, GC_VALIDE, PART2P, sdk

TACHES, TL01, RACINE, TAS = 0x8C45C9C8, 0x8C45C988, 0x8C4F36A0, 0x8C4EA2E0
SUIVANT, DEMANDE, ECRAN, MODE = 0x8C334B78, 0x8C4F3940, 0x8C4F3944, 0x8C42D600
ATTENTE = 0x8C4778F4                                 # title_menu_idle_timer
MENU, CTRL = 0x8C4EC8E0, 0x8C480920                   # window_main_menu, window_ctrl
INIT_ECRANS, TEXTES, LANGUE = 0x8C334B84, 0x8C477C80, 0x8C477C88
PERIPH, CLAVIER, FICHIERS, LIBRE, PRETE, ROUTINES = (ARENA + 0x20000 + x for x in (0, 0x80, 0x100, 0x200, 0x240, 0x280))
TOUCHE_CLAVIER = 0x8C42D6A0 + 0x148                  # pad_system.keyboard.press
RIEN = 24                                            # indice sans écran dans frontend_screen_create_requested
TOUCHES = {"A": 4, "B": 2, "X": 0x400, "Y": 0x200, "S": 8, "h": 0x10, "b": 0x20, "g": 0x40, "d": 0x80, ".": 0}
DEFAUT = dict(disques=(0,), sys=0, gcd=0, libre=200, genre=0, reg=0, saisie=0, motif=0, enligne=0, bba=0, lan=0, isp=1, gc=0,
              choix=0, drapeau=0, avis=0, part2=0, serie=0, cle=0, serie2=0, texte=0, flash=4, niveaux=0)


def _hw(*a):
    return struct.pack(f"<{len(a)}H", *a)


# r0 = table[disque][nom[9] & 7] : SYS et GCD en 3 et 7, 2GC en 2 ; et r0 = table[disque]
EXISTE = _hw(0x8459, 0xC907, 0x4408, 0x4400, 0x304C, 0x4008, 0xD101, 0x000B, 0x001E, 0x0009) + struct.pack("<I", FICHIERS)
PAR_DISQUE = _hw(0x4408, 0x6043, 0xD101, 0x000B, 0x001E, 0x0009)
ECRITURES = ARENA + 0x20380                          # [ECRITURES] += 1 ; r0 = 0
COMPTER = _hw(0xD102, 0x6012, 0x7001, 0x2102, 0x000B, 0xE000) + struct.pack("<I", ECRITURES)
PAS_DE_CARTE, PAS_DE_FICHIER = 0xFFFFFF01, 0xFFFFFF05
MUETS = ("snd_update_frame", "vmu_lcd_update", "async_file_reader_update", "debug_dump_task_tree",
         "window_system_load_textures", "load_language_text", "language_load_font_textures", "language_texlist_release",
         "language_text_release", "TMainTask_render_shadows")                  # TMainTask_render reste : il fait avancer les textes
UTILES = ("camera_system_init", "camera_screen_reset", "window_roots_init_default", "pl_model_pool_init", "bank_clear")


def detourner(b, a, routine):
    """Remplace la fonction en a par un saut : r0 = routine ; jmp @r0."""
    b.poke(a, _hw(0xD001, 0x402B, 9, *[9] * (a % 4 == 0)) + struct.pack("<I", routine))


class Ecrans(Jeu):
    """Le titre du jeu, prêt à recevoir un écran, avec une manette."""

    def __init__(self, j, faux=()):
        self.j, self.b, self.tenu = j, j.b, 0
        self.brancher(faux)
        self("TMainTask_tl_delete_children", TACHES)
        for i in range(0, 0x118, 8):                 # les autres lisent le disque
            if self.b.r32(INIT_ECRANS + i) not in [noms()[n] for n in UTILES]:
                self.b.w32(INIT_ECRANS + i, noms()["keyboard_scene_load_stub"])
        self("frontend_mode_common_init")
        self.b.w32(MODE, 2, 0, 15, 2, 0)
        self.b.figer()

    def brancher(self, faux=()):
        """Fausse manette, fausse carte mémoire, pas de disque."""
        for i, (n, c) in enumerate((("buIsExistFile", EXISTE), ("buIsReady", PAR_DISQUE + struct.pack("<I", PRETE)),
                                    ("buGetDiskFree", PAR_DISQUE + struct.pack("<I", LIBRE)))):
            r, a = ROUTINES + 0x20 * i, sdk(n)
            self.b.poke(r, c)
            if n == "buIsReady":                     # 6 octets seulement : on change la constante qu'elle lit
                self.b.w32(0x8C37F830, r)
            else:
                detourner(self.b, a, r)
        self.b.w32(PERIPH + 0x30, PERIPH + 0x40, 0), self.b.w32(PERIPH + 0x40, 1)                    # type : manette
        self.faux = (dict.fromkeys(E.BIOS, 0) | dict.fromkeys(map(sdk, MUETS), 0)
                     | {sdk("njWaitVSync"): 0, sdk("pdGetPeripheral"): PERIPH, sdk("pdKbdGetData"): CLAVIER,
                        sdk("pdKbdGetInfo"): 0, sdk("buStat"): 0} | {sdk(k): v for k, v in dict(faux).items()})
        self.b.stubs(self.faux)
        self.carte()

    def carte(self, disques=(0,), sys=False, gcd=False, libre=200):
        f = [[PAS_DE_FICHIER if d in disques else PAS_DE_CARTE] * 8 for d in range(8)]
        for d in disques:
            f[d][3], f[d][7] = 0 if sys else PAS_DE_FICHIER, 0 if gcd else PAS_DE_FICHIER
        self.b.w32(FICHIERS, *sum(f, []))
        self.b.w32(LIBRE, *[libre if d in disques else PAS_DE_CARTE for d in range(8)])
        self.b.w32(PRETE, *[int(d in disques) for d in range(8)])

    def depart(self):
        super().depart()
        self.tenu = 0

    def presser(self, t):
        self.b.w32(PERIPH + 8, t, ~t, t & ~self.tenu, self.tenu & ~t)
        self.tenu = t

    def lire_touche(self, t, clavier=False):
        """Fait lire la touche au jeu, venue de la manette ou du clavier USB."""
        self.presser(0 if clavier else t)
        self("pad_update_states")
        self.b.w32(TOUCHE_CLAVIER, t if clavier else 0)

    def image(self, t=0):
        """Une image ; rend la sortie demandée : numéro d'écran, ou « s » et numéro de mode."""
        self.presser(t)
        self("frontend_mode_run", pas=3 * 10**7)
        _m, suivant, retour, prochain, fin = struct.unpack("<5I", self.b.peek(MODE, 20))
        if fin:
            return f"s{(None, suivant, retour, prochain)[fin]}"
        return self.b.r32(SUIVANT) if self.b.r32(DEMANDE) else None

    def ouvrir(self, k):
        self.b.w32(SUIVANT, k, ), self.b.w32(DEMANDE, 2)

    def jouer(self, k, touches, n=240):
        """Crée l'écran k et appuie sur les touches, une toutes les 3 images ; la dernière est répétée, un chiffre
        laisse passer autant de fois 3 images. Rend la sortie."""
        self.ouvrir(k)
        r, self.duree = self.image(), 0
        seq = [t for c in touches for t in ("." * int(c) if c.isdigit() else c)]
        for i in range(n):
            if r is not None:
                break
            t = TOUCHES[seq.pop(0) if len(seq) > 1 else seq[0]] if i % 3 == 2 else 0
            r, self.duree = self.image(t), i + 1
        return r

    def regler(self, **k):
        """Pose l'état lu par les écrans : carte mémoire, registre, réseau, sauvegarde ; le reste prend DEFAUT."""
        g, b, p2 = DEFAUT | k, self.b, self.b.r32(PART2P)
        self.carte(g["disques"], g["sys"], g["gcd"], g["libre"])
        for a, n in ((0x8C527C60, "genre"), (0x8C52A7B0, "reg"), (0x8C4F3C30, "saisie"), (0x8C480E24, "motif"),
                     (0x8C4F3924, "enligne"), (0x8C472700, "bba"), (0x8C472AEC, "lan"), (0x8C472704 + 0x120, "isp"),
                     (GC_VALIDE, "gc")):
            b.w32(a, g[n])
        b.w32(0x8C472704 + 0x244, 0)                 # second fournisseur d'accès absent
        for a, n in ((0x8C4778C2, "choix"), (0x8C4F3920, "drapeau"), (0x8C527C80, "avis"), (p2, "part2")):
            b.poke(a, bytes([g[n]]))
        for o, n in ((0x118C, "serie"), (0x119C, "cle"), (0x12B8, "serie2"), (0x12C8, "serie2")):
            b.poke(p2 + o, b"12345678" if g[n] else bytes(8))
        b.poke(0x8C52A7A0, b"12345678ABCDEFGH" if g["texte"] else bytes(16))
        for o, v, m, bit in ((2, 0xC, b"1S", 1), (0x14, 0x18, b"1N", 2), (0x16, 0x1C, b"2N", 4)):
            b.poke(CLES + o, m if g["flash"] & bit else bytes(2))
            b.w32(CLES + v, 5 if g["flash"] & bit else 0)
        if g["niveaux"]:
            for d, f in ((0, 0x35), (1, 0x37), (2, 0x37)):
                self("quest_flag_set_for_difficulty", d, f)

    def memoire(self):
        """Octets libres : tas des objets du jeu, et tas de la console."""
        n, p = 0, self.b.r32(self.b.r32(TAS))
        for _ in range(5000):
            if not p:
                break
            n, p = n + self.b.r32(p + 4), self.b.r32(p)
        self(sdk("syMallocStat"), SORTIE, SORTIE + 4)
        return n, self.b.r32(SORTIE)

    def fermer(self, n=20):
        """Détruit l'écran en cours sans en créer d'autre, et laisse passer n images."""
        self.b.w32(MODE + 16, 0), self.b.w32(SUIVANT, RIEN), self.b.w32(DEMANDE, 1)
        for _ in range(n):
            self.image()


class EnVille(Ecrans):
    """Le joueur du vidage, en ville, avec la même fausse manette : menu principal, listes rapides, messages."""

    def __init__(self, j, faux=()):
        self.j, self.b, self.tenu = j, j.b, 0
        self.brancher(faux)
        self.menu, self.ctrl = self.b.r32(MENU), self.b.r32(CTRL)
        self.b.figer()

    def image(self, t=0):
        """Une image des fenêtres : manette, contrôleur, menu principal, fenêtres. Le reste de la ville ne tourne pas :
        ainsi la mémoire ne bouge que par les menus."""
        self.presser(t)
        self("pad_update_states"), self("keyboard_update_state")
        for a in (0x8C45C984, 0x8C45C9A0, RACINE, RACINE + 4):
            self("TObject_run_tasks", self.b.r32(a))

    def rendre(self):
        """Dessine les fenêtres (l'affichage est factice) : les textes avancent."""
        for a in (RACINE, RACINE + 4):
            self("TObject_render_nodes", self.b.r32(a))

    def appuyer(self, touches, pause=2):
        for t in touches:
            self.image(TOUCHES[t])
            for _ in range(pause):
                self.image()

    def attendre(self, n):
        for _ in range(n):
            self.image()

    @property
    def commandes(self):
        """(drapeaux, colonne, ligne, valeurs des lignes) du menu principal."""
        m, r = self.menu, self.b.r32
        return (self.l16(m + 0x20, signe=False), self.l16(m + 0x52), self.l16(m + 0x54),
                [self.l16(c + 0x6A) if (c := r(m + 0x58 + 4 * i)) else None for i in range(6)])

    def choisir(self, valeur):
        """Amène le curseur sur une commande et valide."""
        for _ in range(8):
            _f, _c, k, v = self.commandes
            if v[k] == valeur:
                break
            self.appuyer("b")
        self.appuyer("A")


# --- briques de menu

#                    création (n lignes)                                    curseur  drapeaux d'une ligne
CHIFFRE = 0x20
MENUS = {"TWindowMenu": ("TWindowMenu_create", True, 0x88), "TWindowMenuIconLine": ("TWindowMenuIconLine_create_list", True, 0x84),
         "TWindowMenuInfomation": ("TWindowMenuInfomation_create", False, 0x84)}
CARTE_GUILDE = 0x8C4EC4E8                            # guild_card_file
CLAVIER_JEU = 0x8C477C8C                             # language_keyboard_text : 7 lignes de 16 touches par page
FENETRE, TEXTE = ARENA + 0x3000, ARENA + 0x3100      # position (2 flottants), textes passés aux fonctions


class Liste:
    """Un menu du jeu, seul, mû par la fausse manette, et ce qu'il doit faire d'après la lecture du code."""

    def __init__(self, e, classe, n, choix, refus=(), drapeaux=0, curseur=0):
        self.e, self.b, self.classe, self.n = e, e.b, classe, n
        creer, pos, self.k = MENUS[classe]
        self.b.w32(FENETRE, flottant(100.0), flottant(100.0))
        self.b.poke(TEXTE, b"Titre\0")
        self.w = e.r(creer, *((FENETRE if classe == "TWindowMenu" else TEXTE, n) if pos else (n,)))
        self.choix, self.refus, self.drapeaux, self.curseur = set(choix), set(refus), drapeaux, curseur
        lignes = self.b.r32(self.w + 0x30)
        for i in range(n):
            a = self.b.r32(lignes + 4 * i)
            if classe == "TWindowMenu":              # la validation lit entries[i].flags
                self.b.w32(a, int(i in self.choix))
                self.b.w32(self.b.r32(self.w + 0x90) + 8 * i, 0x10 * (i in self.refus))
            elif classe == "TWindowMenuIconLine":
                self.b.w32(a, int(i in self.choix) | 4 | 0x80 * (i in self.refus))
            else:
                self.b.w32(a, int(i in self.choix) | 0x80 * (i in self.refus))
        self.b.poke(self.w + 0x80, struct.pack("<H", drapeaux))
        self.b.poke(self.w + self.k, struct.pack("<h", curseur))
        for _ in range(4):                           # les touches comptent dès la 3e image
            self.image()

    def image(self, t=0, y=0, clavier=False):
        self.b.poke(PERIPH + 0x1E, struct.pack("<h", y))
        self.e.lire_touche(t, clavier)
        self.e(self.classe + "_run_task", self.w)

    def voisin(self, sens):
        c = self.curseur
        for _ in range(self.n):
            c += sens
            if not 0 <= c < self.n:
                if self.drapeaux & 1:
                    return self.curseur
                c %= self.n
            if c in self.choix:
                return c
        return self.curseur

    def attendu(self, t):
        pause = 0 if self.classe == "TWindowMenuInfomation" else 0x40                # celui-ci n'a pas de pause
        if self.drapeaux & (2 | pause):              # déjà validé, ou en pause
            return
        if t in "hb":
            self.curseur = self.voisin(-1 if t == "h" else 1)
        elif t == "A" and self.curseur not in self.refus:
            self.drapeaux |= 2
        elif t == "B" and not self.drapeaux & 8:
            self.drapeaux |= 4

    def lu(self):
        return self.e.l16(self.w + self.k), self.e.l16(self.w + 0x80, signe=False)


@regle("MENU-1")
def _curseur(j):
    """Le curseur va à la ligne suivante qu'on peut choisir, et reste dans la liste ; A et B répondent."""
    e = EnVille(j)
    rng = random.Random(1601)
    cas = [(1, {0}), (2, {0, 1}), (5, set(range(5))), (6, {0, 2, 5}), (4, {3}), (4, set()), (33, set(range(33)))]
    for classe in MENUS:
        for n, choix in cas:
            for f in (0, 1, 8, 0x10, 0x40):
                e.depart()
                refus = {i for i in range(n) if rng.random() < 0.3}
                m = Liste(e, classe, n, choix, refus, f, rng.choice(sorted(choix) or [0]))
                for t in rng.choices("hhhbbbAB", k=14) + (["h"] * n if n < 33 else []) + ["B", "A"]:
                    m.image(TOUCHES[t], clavier=rng.random() < 0.3)
                    m.attendu(t)
                    m.image()
                    if m.lu() != (m.curseur, m.drapeaux):
                        yield f"{classe} {n} lignes, choix {sorted(choix)}, {f:X} : {t} donne {m.lu()}, attendu {(m.curseur, m.drapeaux)}"
                        break
                if m.drapeaux & 2 and m.classe == "TWindowMenu" and e.r("TWindowMenu_get_cursor_item", m.w) != \
                        e.b.r32(e.b.r32(m.w + 0x30) + 4 * m.curseur):
                    yield f"{classe} : la ligne rendue n'est pas celle du curseur {m.curseur}"


@regle("MENU-2")
def _repetition(j):
    """Une touche tenue : un pas, une attente, puis un pas par image ; relâchée, elle s'arrête. Le manche compte aussi."""
    e = EnVille(j)
    for classe in MENUS:
        for touche, y, f, vu in ((0x20, 0, 0, 1), (0x10, 0, 0, -1), (0, 127, 0, 1), (0, -128, 0, -1), (0, 127, 0x10, 0),
                                 (0x20, 0, 0x10, 1), (0, 20, 0, 0)):
            e.depart()
            m = Liste(e, classe, 30, range(30), drapeaux=f, curseur=15)
            pos = [15]
            for _ in range(12):
                m.image(touche, y)
                pos.append(m.lu()[0])
            for _ in range(3):
                m.image()
                pos.append(m.lu()[0])
            faits = [(b - a) for a, b in zip(pos, pos[1:])]
            if faits != (voulu := [vu * x for x in [1, 0, 0, 0, 0, 0] + [1] * 6 + [0] * 3]):
                yield f"{classe} touche {touche:X} manche {y} drapeaux {f:X} : pas {faits}, attendu {voulu}"


@regle("MENU-3")
def _defilement(j):
    """Liste plus haute que sa fenêtre : la ligne du curseur est toujours visible, le défilement reste dans la liste."""
    e = EnVille(j)
    for n, h in ((33, 128.0), (33, 60.0), (8, 100.0), (3, 200.0)):
        e.depart()
        m = Liste(e, "TWindowMenu", n, range(n))
        mis = [e.r("TWindowMenu_add_item", m.w, TEXTE, 4, 100 + i) for i in range(n + 1)]
        if mis != [1] * n + [0]:
            yield f"{n} lignes : ajouts acceptés {sum(mis)}"
        e("TWindowMenu_set_size_scrollable", m.w, fargs=(flottant(300.0), flottant(h)))
        for t in "b" * (n + 2) + "h" * (n // 2):
            m.image(TOUCHES[t])
            m.attendu(t)
            m.image()
            y, bas = en_flottant(e.b.r32(m.w + 0x7C)), n * 20 - 2 - (h - 26.0)
            c = m.lu()[0]
            if e.r("TWindowMenu_get_selected_value", m.w) != 100 + m.curseur:
                yield f"{n} lignes : la valeur choisie n'est pas celle de la ligne {m.curseur}"
            if c != m.curseur or not (-0.01 <= y <= max(bas, 0) + 0.01 and y - 0.01 <= c * 20 and (c * 20 + 18 <= y + h - 26 + 0.01)):
                yield f"{n} lignes, hauteur {h} : curseur {c} (attendu {m.curseur}), défilement {y}"
                break

    # liste refaite après un achat ou un dépôt : le curseur garde sa place, ou prend la dernière ligne.
    # D'origine, une liste vide le met à -1 (8C1CE288) : chaque écran y met donc une ligne « rien ».
    for avant, apres, c in ((5, 5, 2), (5, 4, 4), (5, 1, 4), (1, 1, 0), (3, 5, 2)):
        e.depart()
        w = e.r("TWindowMenuIconLine_create_list", TEXTE, 5)
        for n, refaite in ((avant, 0), (apres, 1)):
            if refaite:
                e.b.poke(w + 0x84, struct.pack("<h", c))
                e("TWindowMenuIconLine_save_cursor", w), e("TWindowMenuIconLine_clear_items", w)
            for i in range(n):
                e("TWindowMenuIconLine_add_no_item", w, i)
        e("TWindowMenuIconLine_restore_cursor", w)
        if e.l16(w + 0x82, 2) != (apres, min(c, apres - 1)):
            yield f"liste de {avant} lignes refaite à {apres}, curseur {c} : {e.l16(w + 0x82, 2)}"


@regle("MENU-4")
def _nombre(j):
    """Saisie de nombre : la valeur reste entre le minimum et le maximum, et les chiffres affichés sont les siens."""
    e, b = EnVille(j), j.b
    rng = random.Random(1604)
    for mini, maxi, depart in ((1, 1, 1), (1, 9, 5), (1, 10, 10), (1, 99, 98), (0, 999, 0), (1, 42, 7), (5, 999999, 5), (0, 100000, 1), (0, 0, 0)):
        for f in (0, 1, 8, 0x10):
            e.depart()
            w = ARENA + 0x4000                       # l'objet et de quoi voir un débordement
            b.poke(w, b"\xA5" * 0x100)
            b.w32(FENETRE, flottant(100.0), flottant(100.0))
            e("TWindowInputNumber_ctor", w, FENETRE, mini, maxi, depart)
            b.poke(w + 0x68, struct.pack("<H", f))
            v, c, chiffres = depart, 0, len(str(maxi)) if maxi else 1
            for t in rng.choices("hhhbbbggdB", k=40) + ["A", "B", "h"]:
                for x in (t, "."):
                    e.lire_touche(TOUCHES[x], rng.random() < 0.3)
                    e("TWindowInputNumber_run_task", w)
                if f & 2:
                    pass
                elif t in "hb":
                    v += 10**c * (1 if t == "h" else -1)
                    v = mini if v > maxi else maxi if v < mini else v
                elif t in "gd":
                    c += 1 if t == "g" else -1
                    c = min(max(c, 0), chiffres - 1) if f & 1 else c % chiffres
                elif t == "A":
                    f |= 2
                elif not f & 8:
                    f |= 4
                lu = (b.r32(w + 0x74), b.peek(w + 0x6B, 1)[0], e.l16(w + 0x68))
                aff = [b.r32(b.r32(b.r32(w + 0x30) + 4 * i) + CHIFFRE) for i in range(6)]
                if lu != (v, c, f) or aff != [v // 10**i % 10 for i in range(6)]:
                    yield f"{mini}..{maxi}, {t} : valeur, chiffre, drapeaux {lu}, attendu {(v, c, f)} ; affiche {aff}"
                    break
            if b.peek(w + 0x7C, 0x84) != b"\xA5" * 0x84:
                yield "la fenêtre de nombre écrit après elle"


class Saisie:
    """Un TextInput du jeu et son modèle : liste de caractères et curseur."""

    def __init__(self, e, largeur, lignes):
        self.e, self.b, self.o = e, e.b, ARENA + 0x5000
        self.b.w32(self.o, *[0] * 6)
        e("text_buffer_ctor", self.o)
        e("text_buffer_reserve", self.o, largeur, lignes)
        self.d, self.cap = self.b.r32(self.o), self.b.r32(self.o + 0x14)
        self.largeur, self.lignes, self.t, self.c = largeur, lignes, [], 0
        self.suite = self.b.peek(self.d + 2 * self.cap + 2, 0x40)                                    # ce qui suit le tampon

    def tient(self, t):
        x, lignes = 0, 1
        for i, c in enumerate(t):
            g = c if c < 0x100 else 0x100            # 2 octets au-delà
            assert g < 0x100
            if i >= self.cap:
                return False
            if self.lignes:
                w = LARGEURS(self.e, c)
                x += w
                if x > self.largeur:
                    x, lignes = w, lignes + 1
        return not self.lignes or lignes <= self.lignes

    def lu(self):
        d, c, _w, _h, n, _cap = struct.unpack("<6I", self.b.peek(self.o, 24))
        return list(self.e.l16(d, max(n, 0) + 2, signe=False))[:n + 1] if n < 2000 else None, c, n

    def juste(self):
        return self.lu() == (self.t + [0], self.c, len(self.t)) and self.b.peek(self.d + 2 * self.cap + 2, 0x40) == self.suite


def _sjis(c):
    """Code Shift-JIS d'un caractère, 0 s'il n'en a pas."""
    try:
        return int.from_bytes(c.encode("shift_jis"), "big")
    except UnicodeEncodeError:
        return 0


_LARGEUR = {}


def LARGEURS(e, c):
    """Largeur d'un caractère, demandée au jeu (la table de la police est en mémoire)."""
    if c not in _LARGEUR:
        _LARGEUR[c] = e.r("font_char_width", e.r("sjis_to_glyph_index", c)) & 0xFF
    return _LARGEUR[c]


@regle("SAISIE-1")
def _texte(j):
    """Le texte saisi ne dépasse jamais son tampon ni son cadre ; ajout, effacement et curseur suivent le modèle."""
    e, b = EnVille(j), j.b
    rng = random.Random(1611)
    _LARGEUR.clear()
    for largeur, lignes in ((8, 0), (16, 0), (1, 0), (0x90, 1), (0xC6, 3), (0xC6, 5)):
        e.depart()
        s = Saisie(e, largeur, lignes)
        if s.cap != (largeur // 7 * lignes or largeur) or e.l16(s.o + 8, 4) != (largeur, 0, lignes * 20, 0):
            yield f"capacité {s.cap} pour {largeur}"
        for k in range(400):
            a = rng.choice("iiiiiiiiiIde" if k % 100 < 70 else "iIdddddde")
            if a == "i":
                c = rng.choice(b"AzW.i1 ~")
                e("text_input_insert_char", s.o, c)
                if s.tient(t := s.t[:s.c] + [c] + s.t[s.c:]):
                    s.t, s.c = t, s.c + 1
            elif a == "I":
                mot = bytes(rng.choices(b"abcWi", k=rng.randrange(12)))
                b.poke(TEXTE, mot + b"\0")
                e("text_input_insert_string", s.o, TEXTE)
                for c in mot:
                    if not s.tient(t := s.t[:s.c] + [c] + s.t[s.c:]):
                        break
                    s.t, s.c = t, s.c + 1
            elif a == "d":
                e("text_input_delete_at_cursor", s.o)
                del s.t[s.c:s.c + 1]
            else:                                    # le curseur bouge : c'est la fenêtre qui l'écrit
                s.c = rng.randint(0, len(s.t))
                b.w32(s.o + 4, s.c)
            if not s.juste():
                yield f"{largeur} x {lignes}, {a} : {s.lu()}, attendu {s.t} curseur {s.c}"
                break
        n = len(s.t)                                 # place faite au milieu du texte : la suite est décalée, rien ne se perd
        if 2 < n < s.cap - 3:
            e("text_input_make_room", s.o, n // 2, 3)
            if e.l16(s.d + 2 * (n // 2 + 3), n - n // 2 + 1) != tuple(s.t[n // 2:] + [0]) or s.lu()[2] != n + 3:
                yield f"place faite dans {s.t} : {s.lu()}"
            e("text_input_delete_chars", s.o, n // 2, 3)
            if not s.juste():
                yield f"trois caractères retirés : {s.lu()}, attendu {s.t}"
        vide = e.r("text_input_is_blank", s.o)
        if vide != int(all(c == 0x20 for c in s.t)):
            yield f"texte {s.t} dit {'vide' if vide else 'non vide'}"
        e("text_input_clear", s.o)
        if s.lu() != ([0], 0, 0):
            yield "le texte effacé ne l'est pas"
    s = Saisie(e, 16, 0)                             # signes de voisement japonais : ils se fondent dans le kana d'avant
    for kana in [chr(c) for c in range(0x3041, 0x30F7) if not 0x3094 <= c < 0x30A1]:
        for signe, code in (("\u3099", 0x814A), ("\u309A", 0x814B)):
            e("text_input_clear", s.o)
            e("text_input_insert_char", s.o, c := _sjis(kana)), e("text_input_insert_char", s.o, code)
            fondu = unicodedata.normalize("NFC", ("ウ" if kana == "う" else kana) + signe)                  # « う゛ » devient « ヴ »
            voulu = [_sjis(fondu)] if len(fondu) == 1 and _sjis(fondu) else [c, code]
            if s.lu()[0] != voulu + [0]:
                yield f"{kana} et {code:X} : {s.lu()}, attendu {voulu}"


class Clavier:
    """Le clavier logiciel du jeu, conduit à la manette : on va à la case d'un caractère, on appuie sur A."""

    def __init__(self, e, ctl, mou=0x2C):
        b = self.b = e.b
        self.e, self.base, self.mou = e, b.r32(ctl + 0x24), b.r32(ctl + mou)
        plan = b.r32(CLAVIER_JEU)
        self.page = e.l16(b.r32(b.r32(plan + 8)), 7 * 16, signe=False)

    @property
    def case(self):
        c, li = self.b.peek(self.mou + 0x6E, 2)
        return c, li

    @property
    def texte(self):
        d, _c, _w, _h, n, _cap = struct.unpack("<6I", self.b.peek(self.base + 0x74, 24))
        return bytes(c & 0xFF for c in (self.e.l16(d, n, signe=False) if n > 1 else [self.e.l16(d)] if n else []))

    def touche(self, t):
        self.e.image(TOUCHES[t]), self.e.image()

    def aller(self, code):
        """Amène le curseur sur la touche de ce code (un caractère, ou 0 pour « entrée »)."""
        but = self.page.index(code)
        for t, axe, voulu, tour in (("h", 1, but // 16, 7), ("g", 0, but % 16, 16)):
            for _ in range(tour):
                if self.case[axe] == voulu or self.page[self.case[0] + 16 * self.case[1]] == code and axe == 0:
                    break
                self.touche(t)

    def taper(self, mot):
        for c in mot:
            self.aller(c)
            self.touche("A")


@regle("SAISIE-2")
def _clavier(j):
    """Clavier logiciel : on tape chaque caractère, jamais plus que le maximum ; B efface ; le curseur reste sur les touches."""
    e, b = EnVille(j), j.b
    rng = random.Random(1612)
    cases = b.peek(b.r32(b.r32(CLAVIER_JEU) + 4), 112)        # forme des touches
    for maxi, n in ((8, 11), (16, 18)):
        e.depart()
        o = e.r("THeap_heap_alloc", b.r32(TAS), 0x30)
        b.w32(E.SP, 0)
        e("TKeyBoardControl_ctor", o, e.ctrl, maxi, 0, 0)
        e.attendre(4)
        k = Clavier(e, o)
        mot = bytes(rng.choices([c for c in k.page if 0x21 <= c < 0x7F], k=n) if maxi == 8 else b"ABCDEFGHIJKLMNabcd")
        k.taper(mot)
        if k.texte != mot[:maxi]:
            yield f"maximum {maxi}, tapé {mot} : {k.texte}"
        for i in range(1, maxi + 3):
            k.touche("B")
            if k.texte != mot[:max(maxi - i, 0)]:
                yield f"maximum {maxi}, {i} fois B : {k.texte}"
                break
        k.taper(mot[:3]), k.aller(0)
        if e.r("TKeyBoardControl_is_entered", o):
            yield "la saisie est finie avant la touche d'entrée"
        k.touche("A")
        p = e.r("TKeyBoardControl_get_text_copy", o)
        if not e.r("TKeyBoardControl_is_entered", o) or b.peek(p, 4) != mot[:3] + b"\0":
            yield f"après l'entrée : {b.peek(p, 4)}, attendu {mot[:3]}"
        for _ in range(60):                         # curseur au hasard : une touche large se passe d'un pas, les bords se rejoignent
            t = rng.choice("hbgd")
            c, li = k.case
            large = cases[16 * li + c]
            if t in "gd":
                c = (c + ({2: 2, 6: 2, 5: 3, 4: 4}.get(large, 1) if t == "d" else -{3: 2, 5: 2, 6: 3, 7: 4}.get(large, 1))) % 16
            else:
                li = (li + (1 if t == "b" else -1)) % 7
            k.touche(t)
            if k.case != (c, li):
                yield f"curseur, touche {t} : {k.case}, attendu {(c, li)}"
                break
    e.depart()                                       # la touche 22 montre la page des signes, puis rend les lettres
    o = e.r("THeap_heap_alloc", b.r32(TAS), 0x30)
    b.w32(E.SP, 0)
    e("TKeyBoardControl_ctor", o, e.ctrl, 16, 0, 0)
    e.attendre(4)
    k = Clavier(e, o)
    k.taper([0x61, 22, 0x41, 0x43, 22, 0x64])
    if k.texte != b"a!#d":
        yield f"page des signes : {k.texte}"


# --- textes

GROUPES = 37
# indices constants lus dans le code (language_text[groupe][indice]), et, au groupe 11, les 22 commandes du menu principal
DEMANDES = {
    3: "312 353", 7: "19", 8: "312 353 495-497", 9: "41-42",
    11: "0-5 23-28 30-34 81-145 147-165 171-172 177-206 208 210-225 227-285 289-290 297-299 301-308 314-315 321-325 327-331 333-340 "
        "342-346",
    13: "3-7", 14: "4-5", 15: "0 4-6", 16: "0-1", 17: "0 6-13 18-20", 19: "0-2", 20: "4-5", 21: "1", 22: "1", 23: "0-1", 24: "0-2 4-8",
    25: "1", 26: "0", 27: "0 3-5", 28: "0-8", 29: "0-2", 30: "0-11", 31: "0-2 4-8", 32: "0-1", 33: "0-2", 34: "0-1",
    35: "1-9 11-12 14-22 24 26 28-31", 36: "0-4 6-8 10-20 26-27 31-33 53-54 57-58 62-63 104-118"}
# tampon du code : (taille, morceaux écrits bout à bout) ; un morceau est un texte (groupe, indice, ce que valent ses %) ou une longueur
PORTS, FICHES = [(30, i) for i in (4, 5, 6, 7)], [(30, 8), (30, 9)]
TAMPONS = {
    "avis du serveur (8C23D520)": (0x5DC, [(27, 5), (27, 4)]), "avis du serveur, hors ligne": (0x5DC, [(27, 3)]),
    "conversion (8C266354)": (0x200, [(30, 0), (30, 3), (30, 10, PORTS, FICHES), (30, 11, PORTS, FICHES)]),
    "place sur la carte, création": (0x1F4, [(16, 0, 3)]), "place sur la carte, copie": (0x250, [(16, 1, 3)]),
    "sauvegarde de la carte de guilde": (0x1F4, [(25, 1, 1, 1)]), "salle d'essayage (8C1CB684)": (0x100, [(17, 18, 6)]),
    "téléphone du fournisseur": (0xBB, [(28, 3, 39)]), "téléphone absent": (0xBB, [(28, 3, [(28, 8)])]),
    "nom chez le fournisseur": (0x42, [(28, 4, 28)]), "nom absent": (0x42, [(28, 4, [(28, 8)])]),
    "numéro de série à confirmer": (96, [(31, 7), 8]), "clé à confirmer": (96, [(31, 8), 8]),
    "numéro de série à confirmer (saisie)": (96, [(24, 7), 8]), "clé à confirmer (saisie)": (96, [(24, 8), 8]),
    "connexion perdue": (0x100, [(36, 7, 31)]), "joueur qui arrive": (0x83, [(36, 16, 16)]), "inactivité": (0x100, [(36, 31, 3)]),
    "résultat, temps (8C264804)": (48, [(11, 0x14F), 25]), "résultat, meilleur temps": (48, [(11, 0x150), 13]),
    "résultat, écart": (48, [(11, 0x151), 16]), "résultat, titre": (48, [(11, 0x152), 32]), "résultat, rang": (48, [(11, 0x153), 16]),
    "pierre tombale, échecs": (48, [(11, 0x148), 7]), "pierre tombale, équipe": (48, [(11, 0x147), 22]),
    "records du défi, étape": (24, [(11, 0x14E), 14]), "records du défi, ligne": (32, [(11, 0x14B), 3]),
    **{f"classe {i}": (30, [1, (6, i)]) for i in range(9)}}


def _indices(s):
    for x in s.split():
        a, _, b = x.partition("-")
        yield from range(int(a), int(b or a) + 1)


def fautes_textes(lire, japonais=False):
    """Règles d'un jeu de textes ; lire(groupe, indice) rend les octets, sans le 0 final, ou None."""
    def longueur(m):
        if isinstance(m, int):
            return m
        if isinstance(m, list):
            return max(map(longueur, m))
        t = lire(*m[:2]) or b""
        return len(re.sub(rb"%-?\d*[sdc]", b"", t)) + sum(map(longueur, m[2:]))
    for g, s in DEMANDES.items():
        for i in _indices(s):
            t = lire(g, i)
            if t is None:
                yield f"texte {g}/{i} absent ou sans fin"
            elif re.search(rb"[\x00-\x08\x0b-\x1f]", t):
                yield f"texte {g}/{i} : caractère de commande"
            elif re.search(rb"\t(?![JECP])", t) and not japonais:
                yield f"texte {g}/{i} : code inconnu après une tabulation"
    for nom, (taille, morceaux) in TAMPONS.items():
        n = sum(map(longueur, morceaux)) + 1
        if n > taille:
            yield f"{nom} : {n} octets dans un tampon de {taille}"


@regle("TEXTE-2")
def _textes(j):
    """Chaque texte demandé existe, est terminé, et tient dans le tampon qui le reçoit (langue du vidage)."""
    b = j.b
    racine = b.r32(TEXTES)
    debuts = struct.unpack(f"<{GROUPES}I", b.peek(racine, 4 * GROUPES))
    bornes = sorted({*debuts, racine})

    def lire(g, i):
        fin = next(x for x in bornes if x > debuts[g])
        p = b.r32(debuts[g] + 4 * i) if debuts[g] + 4 * i < fin else 0
        if not 0x8C010000 <= p < 0x8CFF0000:
            return None
        t = b.peek(p, 0x400)
        return t[:t.index(0)] if 0 in t else None
    yield from fautes_textes(lire)
    if b.r32(CLAVIER_JEU) != debuts[12]:
        yield "le clavier n'est pas le groupe 12"
    e = Jeu(j)
    for langue, lue in ((0, 0), (1, 1), (4, 4), (5, 1), (100, 1)):                                   # langue fausse de la sauvegarde
        e.depart()
        b.poke(b.r32(CARTE_GUILDE) + 0x3207, bytes([langue]))
        e("language_init")
        if b.r32(LANGUE) != lue:
            yield f"langue {langue} de la sauvegarde : {b.r32(LANGUE)}"


# --- menus en jeu

# commande du menu principal : (colonne d'où on la choisit, constructeur de sa fenêtre)
COMMANDES = {0: (None, "TWindowSubCustom"), 19: (None, "TWindowSubTechnique"), 4: (None, "TWindowSubOption"), 5: (None, "TWindowSubGameEnd"),
             6: (1, "TWindowSubEquip"), 7: (1, "TWindowSubItem"), 18: (1, "TWindowSubMag"), 11: (3, "TWindowSubShortCut"),
             12: (3, "TWindowSubSymbolChat"), 9: (3, "TWindowSubComCard"), 13: (3, "TWindowSubShortMail"), 14: (3, "TWindowSubLog")}


def _ouvrir(e, v):
    """Start, puis la commande v ; rend ce qui cloche."""
    e.appuyer("S", 8)
    pere, classe = COMMANDES[v]
    if pere is not None:
        e.choisir(pere), e.attendre(8)
    e.choisir(v), e.attendre(10), e.rendre()
    f, _c, _l, valeurs = e.commandes
    sous = e.b.r32(e.menu + 0x74)
    if f & 7 != 7 or v not in valeurs or not sous or e.methode(sous, 1) != noms()[classe + "_run_task"]:
        return f"commande {v} ({classe}) pas ouverte : {e.commandes}"


@regle("JEU-1")
def _menu_principal(j):
    """Menu principal : chaque commande s'ouvre et se parcourt ; B ramène au jeu ; la mémoire est rendue."""
    e = EnVille(j)
    e.appuyer("SB", 12)
    e.b.figer()
    avant = e.memoire()
    for v, (pere, classe) in COMMANDES.items():
        e.depart()
        for touches in ("bd", "gh"):
            if x := _ouvrir(e, v):
                yield x
                break
            e.appuyer(touches), e.rendre()
            n = 0
            while e.commandes[0] & 1 and n < 8:
                e.appuyer("B", 8)
                n += 1
            e.attendre(16)
            if e.commandes[0] & 7 or n > 4:
                yield f"{classe} : après {n} fois B, menu {e.commandes}"
            if e.memoire() != avant:
                yield f"{classe} : mémoire {e.memoire()}, avant {avant}"
                break
    for pere, refusees in ((None, ()), (1, (20, 21)), (3, ())):                                     # le curseur fait le tour
        e.depart()
        e.appuyer("S", 8)
        if pere is not None:
            e.choisir(pere), e.attendre(8)
        _f, haut, k, v = e.commandes
        bas = max(i for i in range(6) if v[i] is not None)
        for t in "hhh" + "b" * 8 + "hhhhhhh":
            e.appuyer(t, 1)
            k = (bas if k == haut else k - 1) if t == "h" else (haut if k == bas else k + 1)
            if e.commandes[1:] != (haut, k, v):
                yield f"page de {pere}, {t} : {e.commandes}, curseur attendu {k}"
                break
        for x in refusees:                           # grisées en ville : plan et tableau de quête
            e.choisir(x), e.attendre(8)
            if e.commandes[0] != 3 or e.commandes[1] != haut:
                yield f"commande {x} grisée, mais {e.commandes}"


@regle("JEU-2")
def _singe(j):
    """Menu principal : après des touches au hasard, Start ferme tout et la mémoire est rendue."""
    e = EnVille(j)
    e.appuyer("SB", 12)
    e.b.figer()
    avant = e.memoire()
    rng = random.Random(1622)
    for v, (_p, classe) in COMMANDES.items():
        e.depart()
        if x := _ouvrir(e, v):
            yield x
            continue
        touches = "".join(rng.choices("AAAhbgdBXY", k=30))
        e.appuyer(touches), e.rendre()
        if e.b.r32(MODE + 16):                       # « quitter la partie » confirmé : c'est la sortie
            if v != 5:
                yield f"{classe} : quitte le jeu"
            continue
        for n in range(6):                           # la fenêtre de chat ou la liste rapide ont pu s'ouvrir après
            e.attendre(20)
            n, s = e.memoire()
            objets = 256 if v in (6, 7, 18) else 0   # s'équiper ou retirer un objet change la mémoire
            if not e.commandes[0] & 7 and s == avant[1] and abs(n - avant[0]) <= objets:
                break
            e.appuyer("S", 12)
        else:
            yield f"{classe}, touches {touches} : menu {e.commandes}, mémoire {(n, s)}, avant {avant}"


@regle("JEU-3")
def _chat(j):
    """Chat et mots rapides : Y ouvre, Y ou Start ferme, X passe aux mots, B en sort ; le texte tapé reste dans son tampon."""
    e, b = EnVille(j), j.b
    e.appuyer("YS", 12)
    b.figer()
    avant, chat = e.memoire(), b.r32(b.r32(0x8C45C984) + 0x14)
    while chat and e.methode(chat, 1) != noms()["TWindowChat_run_task"]:
        chat = b.r32(chat + 0xC)
    ferme = {"": 1, "Y": 0, "YB": 0, "YY": 1, "YS": 1, "YX": 0, "YXB": 1, "YXS": 1, "YXbdAB": 1, "YXhgbA": 0, "YYYS": 1}
    for touches, voulu in ferme.items():
        e.depart()
        e.appuyer(touches, 10), e.rendre()
        if e.l16(chat + 0x22) >> 1 & 1 != voulu or e.commandes[0] & 1:
            yield f"touches {touches} : chat {'ouvert' if voulu else 'fermé'}, menu {e.commandes}"
        elif voulu and e.memoire() != avant:
            yield f"touches {touches} : mémoire {e.memoire()}, avant {avant}"
    e.depart()
    e.appuyer("Y", 10)
    c = Clavier(e, chat, 0x28)
    d, cap = b.r32(c.base + 0x74), b.r32(c.base + 0x88)
    apres = b.peek(d + 2 * cap + 2, 64)
    c.taper(b"a"), e.appuyer("A" * 160, 1)
    if not 0 < len(c.texte) <= cap or set(c.texte) != {0x61} or b.peek(d + 2 * cap + 2, 64) != apres:
        yield f"161 lettres tapées, capacité {cap} : {len(c.texte)} gardées"
    n = len(c.texte)
    c.touche("B")
    if len(c.texte) != n - 1:
        yield f"B : {n} lettres, puis {len(c.texte)}"
    e.appuyer("S", 10)
    if not e.l16(chat + 0x22) & 2:
        yield "Start ne ferme pas le chat plein"


# --- erreurs de la carte mémoire pendant la sauvegarde

CONTROLE, MENU_SAUVE, ESSAIS = 0x8C4EC624, 0x8C4EC634, 0x8C4EC63C                    # tâche, menu de l'invite, refus de suite
SANS_CARTE, NON_FORMATEE, ILLISIBLE = 0xFFFFFF01, 0xFFFFFF03, 0xFFFFFF10
RETOUR_SAUVE = "s15"


class Sauvegarde(Ecrans):
    """Le mode « contrôle de la sauvegarde » (8C1846A0), avec de vraies fenêtres et une carte qu'on fait mentir."""
    CARTE = {"buGetDiskInfo": 0, "buGetLastError": 0, "buLoadFile": 0,}

    def __init__(self, j):
        self.j, self.b, self.tenu = j, j.b, 0
        self.brancher(dict.fromkeys(("TAdBack_load_assets", "TAdBack_release_assets", "snd_play_bgm", "snd_stop_bgm", "text_system_init",
                                     "vibration_play_pattern", "njSetFogTable", "send_logout_if_connected"), 0) | self.CARTE)
        self.b.poke(ROUTINES + 0x60, COMPTER)
        for n, r in (("buGetFileInfo", ROUTINES), ("buSaveFile", ROUTINES + 0x60), ("buDeleteFile", ROUTINES + 0x60)):
            detourner(self.b, sdk(n), r)
        self("TMainTask_tl_delete_children", TACHES)
        self.b.w32(MODE, 2, 0, 15, 2, 0)
        self("char_file_update_vmu_image", pas=10**7)
        self("game_mode_vmu_save_check_init")
        self.b.w32(MODE, 2, 0, 15, 2, 0)
        self.b.figer()

    def codes(self, **k):
        self.faux = self.faux | {sdk(n): v for n, v in (self.CARTE | k).items()}
        self.b.stubs(self.faux)

    def image(self, t=0):
        self.presser(t)
        self("game_mode_vmu_save_check_run", pas=10**7)
        _m, suivant, retour, prochain, fin = struct.unpack("<5I", self.b.peek(MODE, 20))
        return f"s{(None, suivant, retour, prochain)[fin]}" if fin else None

    @property
    def etape(self):
        o = self.b.r32(CONTROLE)
        return self.b.r32(o + 0x34) if o else None

    def jusqu_a(self, f, n=60, t=0):
        for i in range(n):
            if f():
                return True
            self.image(t if i == 0 else 0)
        return f()


# --- écrans du titre

ECRANS = ("TitleMenu VmuSpace OverwriteNotice StartMenu NetModeSelect DifficultySelect IspNotFound OnlineFeeNotice IspPassword "
          "LoginPassword SerialEntry HardwareRegister ServerNotice ServerRules IspSelect PSOPlay SerialRegister PSOConv "
          "GuildCardSave GuildCardLoad HunLicence FlashRegClear PasswordEntry Options").split()
# sorties vues par l'exécution : (écran, sortie, touches, réglages) ; « s9 » : change de mode (9). Touches : voir Ecrans.jouer
GRAPHE = [
    (0, 12, "99SA", {}), (0, "s29", "9ABShA", {}), (1, 0, "B", dict(libre=0)), (1, 2, ".", dict(sys=1)),
    (1, 3, "S", dict(disques=(3,), motif=1)), (1, 19, ".", {}), (2, 0, "A1A", dict(sys=1)), (2, 1, "A", {}),
    (2, 19, "AShA", dict(sys=1)), (3, 0, "B", {}), (3, 1, "A", dict(libre=0)), (3, 19, "A", {}), (4, 0, "B", {}),
    (4, 5, "bA", {}), (4, 7, "A", {}), (5, 4, "B", dict(niveaux=1)), (5, "s15", "B", {}), (6, 4, "A", {}),
    (7, 4, "A", {}), (7, 6, "AghA", dict(isp=0)), (7, 9, "AghA", dict(lan=1)), (8, 12, ".", {}), (9, 8, ".", {}), (10, 0, "AAB", {}),
    (10, 4, "AAB", dict(saisie=1)), (10, 11, "A", dict(flash=7)), (10, 14, "A", dict(saisie=1, serie2=1)),
    (11, 1, "B", dict(libre=14, flash=6)), (11, 2, "B", dict(sys=1)), (11, 3, "h", dict(choix=1, flash=6)),
    (11, 4, "h", dict(genre=1, choix=1)), (11, 10, "S", dict(genre=2)), (11, 18, "B", dict(genre=1)),
    (11, 19, "S", dict(flash=6)), (11, 23, "B", dict(genre=1, choix=2)),
    (11, "s9", "1", dict(genre=1, enligne=1, choix=1)), (12, 10, "A", {}), (12, 20, "A", dict(avis=1)),
    (13, 4, "A", {}), (13, "s31", "AAbA", {}), (14, 4, "B", {}), (14, 13, "A", dict(bba=1)), (15, 0, "ASB", {}),
    (15, 16, "A", {}), (16, 0, "AB", dict(gc=1)), (16, 4, "AB", dict(reg=2)), (16, 11, "A", {}), (17, 11, ".", {}),
    (17, 15, "AA", dict(gc=1)), (17, 16, "A", dict(choix=1)), (18, "s6", ".", {}), (19, 17, ".", {}),
    (20, 4, "AB", dict(flash=0)), (20, 10, ".", {}), (20, 16, ".", dict(flash=5)), (21, 0, "9", {}), (22, 4, "AB", {}), (23, 0, "B", {})]
# écran : où mène B (ou « No ») ; les autres n'ont pas de retour, B y passe à la suite
RETOUR = {3: 0, 4: 0, 5: 4, 6: 4, 7: 4, 10: 0, 13: 4, 14: 4, 15: 0, 22: 4, 23: 0}

# écrans que la connexion rapide (document 259) fait passer tout seuls : mot à remplacer, fonction d'origine
SAUTABLES = {7: (0x8C1E5E58, 0x8C1E600C), 12: (0x8C23D304, 0x8C23D49C), 13: (0x8C260FA0, 0x8C26112C), 14: (0x8C23DDB4, 0x8C23E120)}


def _attendues(e, k, sortie):
    """Sorties admises : celle de l'original ; toute sortie connue de l'écran si une modification le passe exprès."""
    mot, origine = SAUTABLES.get(k, (0, 0))
    return {b for a, b, *_ in GRAPHE if a == k} if mot and e.b.r32(mot) != origine else {sortie}


@regle("ECRAN-1")
def _graphe(j):
    """Écrans du titre : chacun se crée, tourne, et prend toutes les sorties relevées ; il rend toute sa mémoire."""
    e = Ecrans(j)
    e.fermer()
    avant = e.memoire()
    methodes = {v: n for n, v in noms().items()}
    for k, nom in enumerate(ECRANS):
        if not any(a == k for a, *_ in GRAPHE):
            yield f"écran {k} sans sortie"
        e.depart()
        e.ouvrir(k), e.image()
        o = e.b.r32(ECRAN)                           # TAdDifficultySelect n'a pas de traitant à lui : il a des états
        if not o or (k != 5 and methodes.get(e.methode(o, 1)) != f"TAd{nom}_run_task"):
            yield f"écran {k} : ce n'est pas TAd{nom}"
    for k, sortie, touches, reglages in GRAPHE:
        e.depart()
        e.regler(**reglages)
        r = e.jouer(k, touches, n=130)
        if r not in _attendues(e, k, sortie):
            yield f"écran {k} (TAd{ECRANS[k]}), touches {touches}, {reglages} : sortie {r}, attendue {sortie}"
            continue
        e.fermer()
        if e.memoire() != avant:
            yield f"écran {k} vers {sortie} : mémoire {e.memoire()}, avant {avant}"
    e.depart()                                       # titre laissé seul 80 s : démonstration (mode 6)
    e.ouvrir(0)
    for _ in range(50):
        e.image()
    e.b.w32(ATTENTE, e.b.r32(ATTENTE) + 30 * 80 - 60)
    r = [e.image() for _ in range(100)]
    if r[0] is not None or r[-1] != "s6":
        yield f"titre laissé seul : sortie {r[0]} puis {r[-1]}"


@regle("ECRAN-2")
def _retour(j):
    """B ou « No » ramène en arrière ; après des touches et des réglages au hasard, chaque écran a encore une sortie."""
    e = Ecrans(j)
    rng = random.Random(1642)
    for k, but in RETOUR.items():
        e.depart()
        e.regler(niveaux=1)
        r = e.jouer(k, "9B", n=130)
        if r not in _attendues(e, k, but):
            yield f"écran {k} (TAd{ECRANS[k]}) : B mène à {r}, pas à {but}"
    connues = {(a, b) for a, b, *_ in GRAPHE} | {(22, "s31")}
    choix = dict(disques=((), (0,), (0, 1), (3,)), libre=(0, 14, 200), genre=(0, 1, 2), reg=(0, 1, 2), saisie=(0, 1, 2),
                 flash=range(8), choix=(0, 1, 2))
    for k in range(len(ECRANS)):
        for _ in range(1):
            e.depart()
            g = {n: rng.choice(choix.get(n, (0, 1))) for n in DEFAUT if rng.random() < 0.6}
            e.regler(**g)
            touches = "2" + "".join(rng.choices("AAABBShbgd", k=8)) + ("99SAS" if k == 0 else "B" * 9 + "A") * 12
            r = e.jouer(k, touches, n=400)
            if (k, r) not in connues:
                yield f"écran {k} (TAd{ECRANS[k]}), touches {touches[:9]}, {g} : sortie {r}"


def _fenetres(e):
    o, n = e.b.r32(e.b.r32(RACINE) + 0x14), 0
    while o and n < 99:
        o, n = e.b.r32(o + 0xC), n + 1
    return n


@regle("ECRAN-3")
def _saisie_serie(j):
    """Numéro de série et clé tapés au clavier logiciel : 8 caractères gardés, confirmation, suite du jeu.
    D'origine, la confirmation crée deux fois son menu : le premier reste, jamais détruit (8C1E6F5C, 8C266BA8)."""
    e = Ecrans(j, faux=dict(serial_register_check_code=1, serial_entry_check_code=1))
    for k in (10, 16):
        e.depart()
        e.fermer()
        avant, vides = e.memoire(), _fenetres(e)
        e.regler(gc=int(k == 16))
        e.ouvrir(k)
        o = 0
        for i in range(90):
            e.image(TOUCHES["A"] if i % 10 == 9 and not (o and e.b.r32(o + 0x34)) else 0)
            o = e.b.r32(ECRAN)
            if o and e.b.r32(o + 0x34):
                break
        if not o or not e.b.r32(o + 0x34):
            yield f"écran {k} : pas de clavier"
            continue
        for mot in (b"123456789", b"abcdefgh"):
            c = Clavier(e, e.b.r32(o + 0x34))
            for _ in c.texte:
                c.touche("B")
            c.taper(mot)
            if c.texte != mot[:8]:
                yield f"écran {k} : tapé {mot}, gardé {c.texte}"
            c.aller(0), c.touche("A")
            for _ in range(12):
                e.image()
        r, menus = None, _fenetres(e)
        for t in "bA....A....A" * 2:
            for i in range(3):
                r = e.image(TOUCHES[t] * (i == 0)) if r is None else r
        if r != 11 or (k == 16 and e.b.peek(0x8C52A7A0, 16) != b"12345678abcdefgh"):
            yield f"écran {k} : sortie {r}, numéro {e.b.peek(0x8C52A7A0, 16)}"
        e.fermer()
        perdu = avant[0] - e.memoire()[0]
        if menus > 3 or _fenetres(e) - vides > 1 or not 0 <= perdu <= 176:
            yield f"écran {k} : {menus} fenêtres à la confirmation, {_fenetres(e) - vides} restées, {perdu} octets perdus"
    e.depart()                                       # écran 22 : le mot de passe à enregistrer mène à la connexion (mode 31)
    r = e.jouer(22, "4A", n=24)
    c = e.b.r32(e.b.r32(ECRAN) + 0x30)
    if r is None and c:
        c = Clavier(e, c)
        c.taper(b"abc"), c.aller(0)
        for t in "A........A":
            r = e.image(TOUCHES[t]) if r is None else r
    if r != "s31":
        yield f"écran 22, mot de passe tapé : sortie {r}"


@regle("ERR-1")
def _erreurs_carte(j):
    """Chaque erreur de carte de la sauvegarde affiche son invite sans rien écrire ; « Oui » reprend, « Non » sort."""
    e = Sauvegarde(j)
    sys = dict(sys=1)
    cas = {"sans carte": (20, dict(buGetDiskInfo=SANS_CARTE), {}, 0), "non formatée": (20, dict(buGetDiskInfo=NON_FORMATEE), {}, 0),
           "fichier absent": (22, {}, {}, 0), "autre personnage": (23, {}, sys, 0),
           "erreur d'écriture": (24, dict(buGetLastError=ILLISIBLE), sys, 5), "carte pleine": (21, {}, dict(sys=1, libre=0), 5)}
    for nom, (etape, codes, carte, refus) in cas.items():
        for choix in ("non", "oui"):
            e.depart()
            e.codes(**codes), e.carte(**carte)
            e.b.w32(ESSAIS, refus)
            if not e.jusqu_a(lambda: e.etape in range(20, 25)) or e.etape != etape or not e.b.r32(MENU_SAUVE):
                yield f"{nom} : étape {e.etape}, pas l'invite {etape}"
                break
            faites = e.b.r32(ECRITURES)
            if faites and etape < 24 and not refus:
                yield f"{nom} : {faites} écritures avant l'invite"
            for t in "......B..":                    # B ne fait rien : il faut choisir
                e.image(TOUCHES[t])
            if e.etape != etape:
                yield f"{nom} : B quitte l'invite (étape {e.etape})"
            if choix == "non":
                e.image(TOUCHES["b"]), e.image()
                r = e.image(TOUCHES["A"])
                for _ in range(60):
                    r = r or e.image()
                if r != RETOUR_SAUVE or e.b.r32(ECRITURES) != faites:
                    yield f"{nom}, « Non » : sortie {r}, {e.b.r32(ECRITURES) - faites} écritures de plus"
            else:                                    # la carte est revenue : tout s'écrit
                e.codes(), e.carte(sys=1)
                e.b.w32(ESSAIS, 5)
                r = e.image(TOUCHES["A"])
                for _ in range(90):
                    r = r or e.image()
                if r != RETOUR_SAUVE or e.b.r32(ECRITURES) - faites != 2:
                    yield f"{nom}, « Oui » : sortie {r}, {e.b.r32(ECRITURES) - faites} écritures, attendu 2"
    # d'origine : si le fichier ne se lit pas alors que la carte est là, le jeu réessaie sans fin et sans message
    e.depart()
    e.codes(buLoadFile=ILLISIBLE), e.carte(sys=1)
    if e.jusqu_a(lambda: e.etape in range(6, 26), 90) or e.b.r32(ECRITURES):
        yield f"fichier illisible : étape {e.etape}, {e.b.r32(ECRITURES)} écritures"
    e.codes(), e.b.w32(ESSAIS, 5)
    if not e.jusqu_a(lambda: e.etape is None, 120):
        yield "la carte redevenue lisible, la sauvegarde ne reprend pas"
