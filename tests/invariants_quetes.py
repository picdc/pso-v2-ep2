"""Invariants des quêtes (phase 160, lot 6) : la machine à opcodes, ses fils, ses attentes, le début et la fin de quête.

Machine fait tourner le vrai exécuteur (quest_thread_execute) sur quelques octets de script posés dans l'arène. Quete
charge un vrai TQuestData, avec ses fils dans l'arbre des tâches du vidage (joueur en ville, hors ligne) : une image est un
appel de TMainTask_run_task. Les scripts sont écrits ici ; rien ne vient du disque (voir tests/test_quetes_jouees.py).
Les modèles Python viennent de la lecture du code. Voir docs/dc/273-invariants-quetes.md."""
import functools
import random
import struct

import essais as E
from banc import ARENA, en_flottant, flottant
from common import BASE, exe
from invariants import DRAPEAUX, PERMIS, noms
from invariants_objets import Jeu, regle
from invariants_reseau import FIL, partie, relayer
from invariants_sauvegarde import GCP, HORS_LIGNE, _hw, origine, sdk

OPCODES = 0x8C3235C8                                 # 512 paires {décodeur, traitant} ; F8 n donne l'opcode 100 + n
CODE, ETIQ, REGS, CTX = ARENA + 0x20000, ARENA + 0x24000, ARENA + 0x25000, ARENA + 0x1F000
IMAGE, N_ETIQ = ARENA + 0x28000, 64
PILE, NOM_PERSO = 0x8C4EBF34, 0x8C4EBF74              # quest_call_stack, quest_pl_name
QUETE, TABLEAU, ETAGES = 0x8C4EC020, 0x8C4EC028, 0x8C4EC100
RESULTATS, EN_QUETE, SOURCE = 0x8C4EB5E0, 0x8C4ED300, 0x8C4ED344                     # échec, succès, abandon, sortie
BIN, DAT, BIN_N = 0x8C516468, 0x8C51646C, 0x8C516470
ETAGE, DIFF, SUITE, LOCAL = 0x8C45C904, 0x8C480EC0, 0x8C42D600, 0x8C428D48
RACINE, COUCHES, TAS, FENETRES, PAD = 0x8C45C9C8, 0x8C45C980, 0x8C4EA2E0, 0x8C480920, 0x8C42D6A0
CLE, TELEPORT = 0x8C480F80, 0x8C30B9C8                 # masterkey, warp_prompt_enabled
INVERSES, ULTIMES, VM, VM_N = 0x8C47A868, 0x8C45C920, 0x8C516B60, 0x8C516B64         # warps_reversed, use_ultimate_maps, quest_vm_buffer
FIL_VT, SOUS_FENETRES = 0x8C27B77C, 0x5C
EVENEMENTS = 0x3214                                  # guild_card_file : 256 drapeaux d'événement
A, VIDE = 4, 0xFFFFFFFF                              # bouton A ; registre ou étiquette « rien »
VOITURE, VOITURE_N = 0x8C280E00, 192                 # table virtuelle et place de TObjCityAirCar_Car
FORMATS = {"unnamed": "", "B": "B", "BB": "BB", "BL": "BL", "L": "L", "LL": "LL", "LLS": "LLS", "LB": "LB", "W": "W",
           "BW": "BW", "BBW": "BBW", "BLW": "BLW", "WB": "Wb", "BW_1": "Bw", "S": "S", "LS": "LS", "BS": "BS",
           "W_1": "W", "WB_1": "WB"}                 # b et w : listes précédées de leur compte
LISTE_MAX, TEXTE_MAX = {"b": 18, "w": 17}, 1023      # tampons de pile des décodeurs ; 511 pour LLS


@functools.lru_cache(None)
def formats():
    """{opcode: format des arguments} de l'exécutable d'origine."""
    d = {noms()["qop_getargs_" + n]: f for n, f in FORMATS.items()}
    t = struct.unpack_from("<1024I", exe(), OPCODES - BASE)
    return {k: d[t[2 * k]] for k in range(512) if t[2 * k]}


def op(n, *args):
    """Octets d'une instruction."""
    out = bytes([n]) if n < 0x100 else bytes([0xF8, n - 0x100])
    for c, v in zip(formats()[n], args, strict=True):
        if c == "S":
            out += v + b"\0"
        elif c in "bw":
            out += bytes([len(v)]) + struct.pack(f"<{len(v)}{'B' if c == 'b' else 'H'}", *v)
        else:
            out += (v & VIDE).to_bytes(4, "little")[:{"B": 1, "W": 2, "L": 4}[c]]
    return out


NOP, RET, SYNC, FIN = b"\x00", b"\x01", b"\x02", b"\x03"
ARRET = _hw(0xFFFD)                                  # instruction illégale : l'essai s'arrête là, pile intacte


def s32(x):
    return (x & VIDE) - 2 * (x & 0x80000000)


class Machine:
    """L'exécuteur sur un script d'essai. Les registres ont des gardes : rien ne doit être écrit à côté."""

    def __init__(self, j, code=b"", etiquettes=(), faux=None, graine=0):
        self.j, self.b = j, j.b
        self.rng = random.Random(graine)
        self.gardes = self.rng.randbytes(0x100)
        self.talons(faux)
        self.regs = [self.rng.getrandbits(32) for _ in range(256)]
        self.b.poke(ETIQ, struct.pack(f"<{N_ETIQ}I", *[*etiquettes, *[VIDE] * (N_ETIQ - len(etiquettes))]))
        self.b.poke(REGS - 0x100, self.gardes), self.b.poke(REGS + 0x400, self.gardes)
        self.b.poke(CODE, code)
        self.contexte()

    def talons(self, faux=None):
        self.b.stubs(dict.fromkeys(E.BIOS, 0) | {noms()[n] if isinstance(n, str) else n: v for n, v in (faux or {}).items()})

    def contexte(self, pc=0, ctx=CTX, pile=(), profondeur=0):
        self.b.poke(ctx, struct.pack("<3I5x3x", CODE, ETIQ, REGS) + struct.pack("<3I", 0, 0, 0)[:8]
                    + struct.pack("<II", profondeur, pc) + bytes(12) + struct.pack("<16I", *pile, *[0] * (16 - len(pile))) + bytes(20))

    def __call__(self, code=None, pc=0, suite=False, pas=100000, ctx=CTX):
        """Exécute jusqu'à ce que le fil rende la main ; rend l'issue. suite : même fil, là où il en est."""
        if code is not None:
            self.b.poke(CODE, code)
        if not suite:
            self.contexte(pc)
        self.b.poke(REGS, struct.pack("<256I", *[x & VIDE for x in self.regs]))
        self.x = x = self.j("quest_thread_execute", ctx, pas=pas, suite=suite)
        self.etat, self.ok = x.r[0], x.issue == "retour"
        c = struct.unpack("<33I", self.b.peek(ctx, 0x84))
        self.profondeur, self.pc, self.pile = c[7], c[8], c[12:28]
        self.lus = list(struct.unpack("<256I", self.b.peek(REGS, 0x400)))
        return x

    def deborde(self):
        return self.b.peek(REGS - 0x100, 0x100) != self.gardes or self.b.peek(REGS + 0x400, 0x100) != self.gardes


def traitant(b, n):
    return b.r32(OPCODES + 8 * n + 4)


# ---- décodage ----------------------------------------------------------------------------------------------------
def hasard_arguments(rng, f, gros):
    """Arguments d'un format : au hasard, ou aux bornes des tampons."""
    out = []
    for c in f:
        if c == "S":
            n = (511 if f == "LLS" else TEXTE_MAX) if gros else rng.randrange(40)
            out.append(bytes(rng.choice(b"abcXYZ 019.,'\n\t\x82\xa0") for _ in range(n)))
        elif c in "bw":
            n = LISTE_MAX[c] if gros else rng.randrange(LISTE_MAX[c])
            out.append([rng.getrandbits(8 if c == "b" else 16) for _ in range(n)])
        else:
            n = {"B": 8, "W": 16, "L": 32}[c]
            out.append((1 << n) - 1 if gros else rng.getrandbits(n))
    return out


@regle("OPC-1")
def arguments(j):
    """Chaque opcode : le traitant, remplacé par un talon, reçoit exactement ce que porte le script, et pc avance juste."""
    m = Machine(j)
    for n, f in formats().items():
        h = traitant(m.b, n)
        fin, etat = (RET, 2) if h == traitant(m.b, 2) else (SYNC, 1)
        for gros in (0, 0, 1):
            m.talons({h: 0})
            a = hasard_arguments(m.rng, f, gros)
            debut = NOP * m.rng.randrange(4) + op(n, *a)      # mots et longs à toute adresse, alignée ou non
            x = m(debut + fin)
            appels = [v[1:] for v in x.journal if v[0] == h]
            if m.etat != etat or m.pc != len(debut) + 1:
                yield f"opcode {n:03X} ({f}) : pc {m.pc:X} au lieu de {len(debut) + 1:X}, état {m.etat}"
            if len(appels) != 1 + (n == 0) * (len(debut) - 1):
                yield f"opcode {n:03X} : {len(appels)} appels du traitant"
                continue
            if m.lus != m.regs or m.deborde():
                yield f"opcode {n:03X} : le décodage écrit dans les registres"
            if set(f) & set("Sbw"):                  # listes et textes : on s'arrête à l'entrée du traitant pour les lire
                m.talons()
                mot = m.b.peek(h, 2)
                m.b.poke(h, ARRET)
                r = m.b.run(noms()["quest_thread_execute"], (CTX,), pas=100000, r15=E.SP).r[4:8]
                m.b.poke(h, mot)
            else:
                r = appels[-1]
            k = 0
            for c, v in zip(f, a):
                if c == "S":
                    bon = m.b.peek(r[k], len(v) + 1) == v + b"\0"
                elif c in "bw":
                    k += 1
                    t = f"<{len(v)}{'B' if c == 'b' else 'H'}"
                    bon = r[k - 1] & 0xFF == len(v) and m.b.peek(r[k], struct.calcsize(t)) == struct.pack(t, *v)
                else:
                    bon = not (r[k] ^ v) & {"B": 0xFF, "W": 0xFFFF, "L": VIDE}[c]
                if not bon:
                    yield f"opcode {n:03X} ({f}) : argument {c} faux"
                k += 1


# ---- registres ---------------------------------------------------------------------------------------------------
def quotient(a, b):
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


CALCULS = {                                          # (a, b signés) -> nouveau R[a]
    0x08: lambda a, b: b, 0x18: lambda a, b: a + b, 0x1A: lambda a, b: a - b, 0x1C: lambda a, b: a * b, 0x1E: quotient,
    0x20: lambda a, b: a & b, 0x22: lambda a, b: a | b, 0x24: lambda a, b: a ^ b, 0xE9: lambda a, b: a - b * quotient(a, b),
    0x198: lambda a, b: a << (b & 31), 0x199: lambda a, b: a >> (b & 31)}
IMMEDIATS = {0x09: CALCULS[0x08], **{k + 1: CALCULS[k] for k in (0x18, 0x1A, 0x1C, 0x1E, 0x20, 0x22, 0x24)},
             0xEA: lambda a, b: (a & VIDE) % (b & VIDE)}
BORDS = (0, 1, -1, 2, 7, 0x7FFFFFFF, -0x80000000, 0x10000, -0x8000)


def couples(rng, n=12):
    """Petits domaines, bornes et hasard."""
    return [(a, b) for a in BORDS for b in BORDS] + [(rng.randrange(-20, 20), rng.randrange(-5, 6)) for _ in range(n)] \
        + [(s32(rng.getrandbits(32)), s32(rng.getrandbits(32))) for _ in range(n)]


@regle("OPC-2")
def calculs(j):
    """Affectations et arithmétique contre un modèle ; le résultat seul change, registres 0 et 255 compris."""
    m = Machine(j, graine=1)
    for n, f in [*CALCULS.items(), *IMMEDIATS.items()]:
        for a, b in couples(m.rng):
            if n in (0x1E, 0x1F, 0xE9, 0xEA) and (not b or b == -1 and a == -0x80000000):
                continue                             # division par 0 et débordement : voir OPC-D1
            if n in (0x198, 0x199):
                b &= 31
            d, r = m.rng.choice([(0, 255), (255, 0), m.rng.sample(range(256), 2)])
            m.regs[r], m.regs[d] = b, a
            m(op(n, d, r if n in CALCULS else b) + RET)
            want = [x & VIDE for x in m.regs]
            want[d] = f(a, b) & VIDE
            if m.lus != want or m.etat != 2 or m.deborde():
                yield f"opcode {n:03X}, {a} et {b} : {s32(m.lus[d])} au lieu de {s32(want[d])}"
    for n, f in {0x10: lambda v, r: 1, 0x11: lambda v, r: 0, 0x12: lambda v, r: not v}.items():
        for v in BORDS:
            for r in (0, 255, 77):
                m.regs[r] = v
                m(op(n, r) + RET)
                want = [x & VIDE for x in m.regs]
                want[r] = int(f(v, r))
                if m.lus != want or m.deborde():
                    yield f"opcode {n:03X}, {v} : {m.lus[r]}"
    for d, r in ((0, 255), (255, 0), (3, 4)):        # leta : adresse de R[r] ; le second argument est un mot
        m(op(0x0A, d, r) + RET)
        if m.lus[d] != REGS + 4 * r:
            yield f"leta R{d}, R{r} : {m.lus[d]:X}"


SAUTS = {0x2C: lambda a, b: a == b, 0x2E: lambda a, b: a != b,
         **{0x30 + 4 * k: lambda a, b, f=f: f(a & VIDE, b & VIDE) for k, f in enumerate(
             (int.__gt__, int.__lt__, int.__ge__, int.__le__))},
         **{0x32 + 4 * k: f for k, f in enumerate((int.__gt__, int.__lt__, int.__ge__, int.__le__))}}
CIBLES = [0x400 + 3 * k for k in range(N_ETIQ)]      # l'étiquette k mène à un sync qui lui est propre


def machine_sauts(j, graine, **k):
    m = Machine(j, etiquettes=CIBLES, graine=graine, **k)
    m.b.poke(CODE + CIBLES[0], (SYNC + RET + RET) * N_ETIQ)
    return m


@regle("OPC-3")
def sauts(j):
    """Sauts : signés ou non signés selon l'opcode, vers la bonne étiquette, et sans rien changer aux registres."""
    m = machine_sauts(j, 2)

    def voir(nom, code, but):
        m(code + SYNC)
        want = CIBLES[but] + 1 if but is not None else len(code) + 1
        if (m.pc, m.etat, m.profondeur) != (want, 1, 0) or m.lus != [x & VIDE for x in m.regs]:
            return f"{nom} : pc {m.pc:X} au lieu de {want:X}"
    for k in range(N_ETIQ):
        yield from filter(None, [voir("jmp", op(0x28, k), k)])
    for n, f in SAUTS.items():
        for a, b in couples(m.rng, 8):
            d, r = m.rng.sample(range(256), 2)
            k = m.rng.choice((0, N_ETIQ - 1, m.rng.randrange(N_ETIQ)))
            m.regs[d], m.regs[r] = a, b
            but = k if f(a, b) else None
            yield from filter(None, [voir(f"opcode {n:02X}, {a} et {b}", op(n, d, r, k), but),
                                     voir(f"opcode {n + 1:02X}, {a} et {b}", op(n + 1, d, b, k), but)])
    for n, vrai in ((0x2A, 1), (0x2B, 0)):           # tous allumés ; tous éteints ; une liste vide saute
        for taille in (0, 1, 2, 5, 18):
            for faux in (None, 0, taille - 1):
                l = m.rng.sample(range(256), taille)
                for r in l:
                    m.regs[r] = m.rng.choice((1, -1, 0x100, 0x80000000)) if vrai else 0
                if faux is not None and taille:
                    m.regs[l[faux]] = 0 if vrai else 0x10000
                k = m.rng.randrange(N_ETIQ)
                yield from filter(None, [voir(f"opcode {n:02X}, {taille} registres", op(n, k, l), k if faux is None or not taille else None)])
    for n in (0, 1, 5, 17):                          # switch_jmp : hors de la liste, on continue
        l = [m.rng.randrange(N_ETIQ) for _ in range(n)]
        for v in (-1, 0, n - 1, n, n + 1, -0x80000000, 0x7FFFFFFF):
            m.regs[200] = v
            yield from filter(None, [voir(f"switch_jmp {v} sur {n}", op(0x40, 200, l), l[v] if 0 <= v < n else None)])


TROUS = {*range(0x15, 0x1C), 0x76, 0x77}             # octets du contexte que le jeu ne garde pas


@regle("OPC-4")
def appels(j):
    """Appels : 16 niveaux, chacun rend la main au bon endroit, pile gardée d'une image à l'autre, voisins intacts."""
    for n in (0x29, 0x41):
        m = Machine(j, graine=3)
        pas = [(op(0x29, k + 1) if n == 0x29 else op(0x41, 9, [k + 1] * 3)) + op(0x19, 8, 1 << k) + SYNC + RET for k in range(17)]
        pas[16] = SYNC + RET                         # le 17e bloc est au 16e niveau
        debuts = [sum(map(len, pas[:k])) for k in range(17)]
        m.b.poke(ETIQ, struct.pack("<17I", *debuts))
        m.b.poke(NOM_PERSO, b"\xA5" * 32)
        m.regs[8], m.regs[9] = 0, 2
        m(b"".join(pas))
        retours = tuple(debuts[k] + len(pas[k]) - 8 for k in range(16))
        if (m.etat, m.profondeur, m.pile) != (1, 16, retours):
            yield f"opcode {n:02X} : profondeur {m.profondeur}, pile {[hex(v) for v in m.pile]}"
        for k in range(15, -1, -1):
            m.regs = m.lus
            m.b.poke(PILE, b"\xEE" * 64)             # un autre fil a servi entre-temps
            m(suite=True)
            if (m.etat, m.profondeur) != (1, k) or m.lus[8] != 0x10000 - (1 << k):
                yield f"opcode {n:02X}, retour au niveau {k} : profondeur {m.profondeur}, R8 = {m.lus[8]:X}"
        m.regs = m.lus
        m(suite=True)
        if m.etat != 2 or m.b.peek(NOM_PERSO, 32) != b"\xA5" * 32:
            yield f"opcode {n:02X} : état final {m.etat}, ou la pile a débordé"
        m.regs[9], m.regs[8] = 3, 0                  # switch_call hors de la liste : pas d'appel
        if n == 0x41 and (m(op(0x41, 9, [1, 1, 1]) + RET), m.etat, m.profondeur)[1:] != (2, 0):
            yield "switch_call hors de la liste : appel fait"
    m = Machine(j, graine=4)                         # le contexte du fil fait l'aller et retour avec les variables communes
    a, c = m.rng.randbytes(0x84), m.rng.randbytes(0x84)
    b = m.b
    b.poke(CTX, a), b.poke(CTX + 0x100, c), b.poke(CTX + 0x200, b"\x5A" * 0x90)
    j("quest_context_load", CTX), j("quest_context_load", CTX + 0x100, suite=True)
    j("quest_context_save", CTX + 0x200, suite=True)
    vu = b.peek(CTX + 0x200, 0x90)
    ecart = {k for k in range(0x90) if vu[k] != (c + b"\x5A" * 12)[k]}
    if ecart != TROUS:
        yield f"contexte : octets {[hex(k) for k in sorted(ecart ^ TROUS)]} mal gardés"
    if any(b.r32(x) for x in (0x8C4EBF0C, 0x8C4EBF14, 0x8C4EBFC8, 0x8C4EBFCC, 0x8C4EBFD0)):
        yield "les fenêtres du fil restent dans les variables communes"


# ---- drapeaux ----------------------------------------------------------------------------------------------------
def drapeau(d, k):
    """Le drapeau k est le bit 7 - k % 8 de l'octet k // 8 de sa difficulté."""
    return d[k >> 3] >> (7 - k % 8) & 1


def pose(d, k, v):
    d[k >> 3] = d[k >> 3] & ~(0x80 >> k % 8) | v << (7 - k % 8)


@regle("OPC-5")
def drapeaux_de_quete(j):
    """13 à 17, hors ligne : poser, effacer, inverser, copier, lire ; 1024 drapeaux par difficulté, un bit chacun."""
    m = Machine(j, graine=5)
    m.b.w32(SUITE, HORS_LIGNE)
    for diff in range(4):
        m.b.w32(DIFF, diff)
        for k in (0, 6, 7, 8, 1015, 1016, 1022, 1023, *[m.rng.randrange(1024) for _ in range(6)]):
            for n, f in {0x13: lambda o, v: 1, 0x14: lambda o, v: 0, 0x15: lambda o, v: 1 - o, 0x16: lambda o, v: int(v != 0),
                         0x17: lambda o, v: o}.items():
                for v in (0, 1, -1, 0x100):
                    d = bytearray(m.rng.randbytes(0x200))
                    m.b.poke(DRAPEAUX, d)
                    r = m.rng.randrange(256)
                    m.regs[r] = v
                    m(op(n, k, *[r] * (n in (0x16, 0x17))) + RET)
                    want, part = [x & VIDE for x in m.regs], d[0x80 * diff:0x80 * diff + 0x80]
                    if n == 0x17:
                        want[r] = drapeau(part, k)
                    else:
                        pose(part, k, f(drapeau(part, k), v))
                        d[0x80 * diff:0x80 * diff + 0x80] = part
                    if m.b.peek(DRAPEAUX, 0x200) != d or m.lus != want or m.etat != 2:
                        yield f"opcode {n:02X}, difficulté {diff}, drapeau {k} : mauvais effet"
    m.b.w32(DIFF, 1)                                 # 1024 et plus : rien d'écrit ; gget rend 1 (défaut d'origine : -1 lu comme vrai)
    d = m.rng.randbytes(0x200)
    m.b.poke(DRAPEAUX, d)
    for k in (1024, 0x7FFF, 0x8000, 0xFFFF):
        for n in (0x13, 0x14, 0x15, 0x16, 0x17):
            m(op(n, k, *[9] * (n in (0x16, 0x17))) + RET)
            if m.b.peek(DRAPEAUX, 0x200) != d or n == 0x17 and m.lus[9] != 1:
                yield f"opcode {n:02X}, drapeau {k} hors borne"


@regle("OPC-6")
def drapeaux_evenement(j):
    """Drapeaux d'événement de la sauvegarde : 8, 16 et 32 bits, petit-boutiens, sans jamais sortir des 256 octets."""
    m = Machine(j, graine=6)
    a = m.b.r32(GCP) + EVENEMENTS
    for i in (0, 1, 5, 0xFB, 0xFC, 0xFD, 0xFE, 0xFF, 0x100, 0x7FFFFFFF, -1, -0x80000000):
        for n, taille, r_i in ((0xD8, 1, 0), (0xE8, 1, 0), (0x184, 2, 0), (0x185, 4, 0), (0x1A4, 4, 1), (0x1BB, 4, 1)):
            autour = bytearray(m.rng.randbytes(0x110))
            m.b.poke(a - 8, autour)
            v = m.rng.getrandbits(32)
            m.regs[3], m.regs[4] = v, i
            m.b.w32(0x8C4EBFD4, v)
            m(op(n, *([4] if r_i else [i, v & 0xFF] if n == 0xD8 else [i, 3])) + RET)
            if 0 <= i <= 0x100 - taille:
                autour[8 + i:8 + i + taille] = (v & VIDE).to_bytes(4, "little")[:taille]
            if m.b.peek(a - 8, 0x110) != autour or m.lus != [x & VIDE for x in m.regs]:
                yield f"opcode {n:03X}, drapeau {i} : mauvais octets"
        for n, taille, signe in ((0x17F, 1, 0), (0x196, 2, 1), (0x197, 4, 1)):
            d = m.rng.randbytes(0x100)
            m.b.poke(a, d)
            m.regs[3], m.regs[4] = 0x1234, i
            m(op(n, 4, 3) + RET)
            want = int.from_bytes(d[i:i + taille], "little", signed=bool(signe)) if 0 <= i <= 0x100 - taille else 0x1234 if n == 0x17F else 0
            if s32(m.lus[3]) != want or m.b.peek(a, 0x100) != d:
                yield f"opcode {n:03X}, drapeau {i} : {m.lus[3]:X} au lieu de {want:X}"
    for s in (0, 1):                                 # carte de guilde absente : rien d'écrit, pas de faute
        m.b.w32(GCP, 0)
        for n in (0xD8, 0xE8, 0x17F, 0x184, 0x185, 0x196, 0x197, 0x1A4, 0x1BB):
            if m(op(n, *[s] * len(formats()[n])) + RET).issue != "retour" or m.etat != 2:
                yield f"opcode {n:03X} sans sauvegarde : faute"


# ---- quête d'essai -----------------------------------------------------------------------------------------------
def image_de_quete(code, etiquettes=(0,)):
    """Un .bin de quête : en-tête de 0x1D4 octets, script, table des étiquettes."""
    code += bytes(-len(code) % 4)
    t = 0x1D4 + len(code)
    return struct.pack("<4I2H", 0x1D4, t, t + 4 * len(etiquettes), VIDE, 1, 1).ljust(0x1D4, b"\0") + code \
        + struct.pack(f"<{len(etiquettes)}I", *etiquettes)


def assemble(*blocs):
    """Blocs d'instructions, un par étiquette -> (code, étiquettes)."""
    out, lab = b"", []
    for x in blocs:
        lab.append(len(out))
        out += x
    return out, lab


class Quete(Jeu):
    """Une vraie quête chargée dans le vidage, en ville. image() fait passer une image du jeu."""

    def __init__(self, j, *blocs, talons=None):
        super().__init__(j)
        self.b.stubs(dict.fromkeys(E.BIOS, 0) | {sdk("njWaitVSync"): 0} | (talons or {}))
        self.images = 0
        self.image()
        self.avant = self.memoire()
        if blocs:
            self.charger(image_de_quete(*assemble(*blocs)))

    def charger(self, d):
        b = self.b
        b.poke(IMAGE, d + b"\xAA" * 0x400)
        b.w32(BIN, IMAGE), b.w32(BIN_N, len(d)), b.w32(SOURCE, 2)
        self.q = self.r("quest_script_create")
        self(0x8C1503C0)
        self.regs = b.r32(self.q + 0x30)

    def image(self, bouton=0):
        """Le bouton est donné comme une pression ; le rendu, non joué, aurait marqué le texte des bulles comme affiché."""
        b = self.b
        b.w32(PAD + 0x28, bouton)
        w = b.r32(FENETRES)
        for k in range(4):
            f = b.r32(w + SOUS_FENETRES + 4 * k)
            if f and b.peek(f + 0x82, 1) == b"\0":
                t = b.r32(b.r32(f + 0x30))
                b.w32(t, b.r32(t) | 0x10)
        self.images += 1
        return self("TMainTask_run_task", RACINE, pas=3 * 10**7)

    def memoire(self):
        """Octets libres du tas des objets, comme si les voitures volantes de la ville (au hasard) n'existaient pas."""
        h, n, t = self.b.r32(self.b.r32(TAS)), 0, 0
        while h:
            t, n, h = t + self.b.r32(h + 4), n + 1, self.b.r32(h)
            if n > 5000:
                raise ValueError("tas en boucle")
        return t + sum(VOITURE_N for o in self.taches() if self.b.r32(o + 0x18) == VOITURE)

    def repos(self, n=6):
        """Mémoire libre après n images."""
        for _ in range(n):
            self.image()
        return self.memoire()

    def taches(self):
        b, out = self.b, []

        def descend(o, n):
            c = b.r32(o + 0x14)
            while c:
                out.append(c)
                if n > 20 or len(out) > 5000:
                    raise ValueError("arbre des tâches en boucle")
                descend(c, n + 1)
                c = b.r32(c + 0xC)
        for k in range(9):
            descend(b.r32(COUCHES + 4 * k), 0)
        return out

    def fils(self):
        """[(adresse, état, pc)] des fils de quête, dans l'ordre de passage."""
        b = self.b
        return [(o, b.r32(o + 0xA4), b.r32(o + 0x40)) for o in self.taches() if b.r32(o + 0x18) == FIL_VT]

    def reg(self, k, n=None):
        v = struct.unpack(f"<{n or 1}i", self.b.peek(self.regs + 4 * k, 4 * (n or 1)))
        return v if n else v[0]

    def fil(self, k=0):
        return self.r("TQuestThread_create", k)

    def resultats(self):
        return struct.unpack("<4i", self.b.peek(RESULTATS, 16))


# ---- fils --------------------------------------------------------------------------------------------------------
@regle("FIL-1")
def fils(j):
    """Fils : chacun avance d'un sync par image, dans l'ordre de création ; registres partagés ; fin propre, mémoire rendue."""
    boucle = [op(0x19, 10 + k, 1) + op(0x2D, 10 + k, k + 2, 4) + SYNC + op(0x28, k + 1) for k in range(3)]
    q = Quete(j, b"".join(op(4, k) for k in (1, 2, 3)) + op(0x19, 1, 1) + SYNC + op(0x29, 5) + RET, *boucle, RET,
              op(0x19, 1, 5) + SYNC + op(0x19, 1, 5) + RET)
    libre = q.memoire()
    q.fil()
    for f in range(8):                               # un fil créé part à l'image suivante ; fini, il disparaît deux images après
        q.image()
        want = tuple(min(f, k + 2) for k in range(3)), (1, 6, 11)[min(f, 2)]
        vu = q.reg(10, 3), q.reg(1)
        if vu != want:
            yield f"image {f} : registres {vu} au lieu de {want}"
        n = len(q.fils())
        if n != sum(f < k + 4 for k in range(3)) + (f < 4):
            yield f"image {f} : {n} fils"
    if q.memoire() != libre:
        yield f"{libre - q.memoire()} octets perdus par les fils"


@regle("FIL-2")
def fil_de_scene(j):
    """Un fil de thread_stg vit avec l'étage, un fil de thread avec la quête (constaté : le premier peut lire un script libéré)."""
    q = Quete(j, op(4, 1) + op(0xB1, 1) + SYNC + SYNC + FIN, SYNC + op(0x28, 1))
    q.fil()
    vus = []
    for _ in range(6):
        q.image()
        vus.append((len(q.fils()), q.b.r32(QUETE) != 0))
    if vus != [(3, True)] * 4 + [(1, False)] * 2:
        yield f"fils et quête, image par image : {vus}"
    if q.b.r32(q.fils()[0][0] + 0x10) != q.b.r32(COUCHES + 4):
        yield "le fil de scène est resté sous la quête"
    q = Quete(j.neuve(), SYNC + op(0x28, 0))         # changement d'étage : le fil ordinaire continue, le fil de scène disparaît
    q.fil(), q.r("TQuestThread_create_stage", 0)
    q.image()
    avant = [o for o, _e, _pc in q.fils()]
    q("TMainTask_tl_delete_children", RACINE, pas=3 * 10**7)
    if len(avant) != 2 or [o for o, _e, _pc in q.fils()] != avant[:1]:
        yield f"changement d'étage : {len(avant)} fils, puis {len(q.fils())}"


@regle("FIL-3")
def attentes(j):
    """Dialogues, menu et fondus, avec les vraies fenêtres et la manette : le fil attend, puis reprend ; mémoire rendue."""
    q = Quete(j)
    b, repos = q.b, q.repos()
    for nom, code, etats, pas_a in (
            ("window_msg", op(0x5A, b"Un") + op(9, 5, 1) + op(0x5B, b"deux <r5>") + op(0x5E) + op(9, 5, 2) + RET, [4, 4], 1),
            ("message", op(0x50, 0, b"Un") + op(9, 5, 1) + op(0x5C) + op(9, 5, 2) + RET, [4], 1),
            ("disp_msg_qb", op(0xD6, b"Un") + op(9, 5, 1) + op(0x5B, b"deux") + op(0xD7) + op(9, 5, 2) + RET, [5, 5], 1),
            ("list", op(0x51, 6, b"a\nb\nc") + op(9, 5, 2) + RET, [7], 1),
            ("fadein", op(0x52) + op(9, 5, 2) + RET, [8], 0), ("fadeout", op(0x53) + op(9, 5, 2) + RET, [8], 0)):
        q.charger(image_de_quete(code))
        q.fil()
        vus, n = [], 0
        for _ in range(6 if pas_a else 3):           # sans bouton, rien ne bouge
            q.image()
            vus.append(q.fils()[0][1])
        if set(vus) != {etats[0]}:
            yield f"{nom} : sans bouton, états {vus}"
        for _ in range(40):                          # laisse le menu finir de s'ouvrir
            q.image()
        vus = [etats[0]] if pas_a else []
        if nom == "list":                            # troisième choix
            q("TWindowMenu_set_cursor", b.r32(q.fils()[0][0] + 0x30), 2)
        while q.fils() and n < 200:
            q.image(A * (n % 2) * pas_a)
            n += 1
            s = q.fils()[0][1] if q.fils() else 2
            if not vus or vus[-1] != s:
                vus.append(s)
        if q.fils() or q.reg(5) != 2:
            yield f"{nom} : fil bloqué, état {q.fils()[:1]}, R5 = {q.reg(5)}"
        if pas_a and [s for s in vus if s > 2] != etats:
            yield f"{nom} : états {vus}"
        if nom == "list" and q.reg(6) != 2:
            yield f"list : choix {q.reg(6)} au lieu de 2"
        q("quest_session_reset")
        q.image(), q.image()
    q.charger(image_de_quete(op(0xD6, b"Un") + op(9, 5, 1) + RET))      # bouton B : la fenêtre se ferme et le fil finit là
    q.fil()
    q.image()
    q.image(8)
    q.image()
    if q.fils() or q.reg(5) or b.r32(0x8C4EBF10):
        yield f"disp_msg_qb, bouton B : fils {q.fils()}, R5 = {q.reg(5)}"
    q("quest_session_reset")
    q.image()
    q.charger(image_de_quete(op(0x50, 0, b"Un") + op(9, 5, 1) + op(0x5C) + RET))      # texte en cours : A le finit d'abord, sans reprendre
    q.fil()
    q.image()
    b.w32(PAD + 0x28, A)
    q("TMainTask_run_task", RACINE, pas=3 * 10**7)
    if q.fils()[0][1] != 4 or q.reg(5):
        yield f"texte en cours : état {q.fils()}, R5 = {q.reg(5)}"
    q.image(A), q.image()
    if q.reg(5) != 1:
        yield "texte fini : le fil ne reprend pas"
    q("quest_session_reset")
    q.image(), q.image()
    if q.repos(40) != repos:                         # les fenêtres se referment en quelques images
        yield "mémoire perdue par les fenêtres"


@regle("FIL-4")
def paroles(j):
    """message et mesend : un PNJ parle par son numéro, sinon rien n'attend ; menus bloqués pendant, rendus après, bulle fermée."""
    q = Quete(j)
    b, w = q.b, q.b.r32(FENETRES)

    def drapeaux():
        return b.r32(w + 0x20) & 0x12

    def bulles():
        return [x for x in struct.unpack("<4I", b.peek(w + SOUS_FENETRES, 16)) if x]
    n, total = b.r32(0x8C478374), b.r32(0x8C478370)
    pnj = [e for e in struct.unpack(f"<{total}I", b.peek(0x8C477D40 + 4 * n, 4 * total)) if e and struct.unpack("<H", b.peek(e + 0x20, 2))[0] >= 0x4000]
    for e in pnj:
        b.w32(e + 0x10C, 0)
    b.w32(pnj[-1] + 0x10C, 103)                      # numéro de parole du dernier PNJ de la liste
    repos = drapeaux()
    for nom, code, parle in (("PNJ 103", op(0x50, 103, b"Un") + op(9, 5, 1) + op(0x5B, b"deux") + op(0x5C), 1),
                             ("joueur 0", op(0x50, 0, b"Un") + op(9, 5, 1) + op(0x5B, b"deux") + op(0x5C), 1),
                             ("PNJ absent", op(0x50, 104, b"Un") + op(9, 5, 1) + op(0x5B, b"deux") + op(0x5C), 0),
                             ("window_msg", op(0x5A, b"Un") + op(9, 5, 1) + op(0x5E), 1)):
        q.charger(image_de_quete(code + op(9, 5, 2) + SYNC + RET))
        q.fil()
        q.image()
        if (q.reg(5), q.fils()[0][1]) != ((0, 4) if parle else (2, 1)):
            yield f"{nom} : R5 = {q.reg(5)}, état {q.fils()[0][1]}"
        if parle and drapeaux() != 0x12:
            yield f"{nom} : menus non bloqués pendant la parole"
        if len(bulles()) != (parle and "msg" not in nom):
            yield f"{nom} : {len(bulles())} bulles"
        for k in range(30):
            q.image(A * (k % 2))
            if q.reg(5) == 2:
                break
        if drapeaux():
            yield f"{nom} : menus encore bloqués après"
        for k in range(30):
            q.image()
        if bulles() or q.fils() or b.r32(0x8C4EBF0C):
            yield f"{nom} : bulle, fenêtre ou fil restant"
        q("quest_session_reset")
        q.image(), q.image()
    if repos:
        yield "menus bloqués au départ"


SALES = {*range(0x15, 0x1C), *range(0x2C, 0x30), *range(0x70, 0x78)}      # octets que quest_context_init laisse tels quels


@regle("QUETES-2")
def debut_et_fin(j):
    """Charger, démarrer, finir : registres à 0, gestionnaires et résultats posés puis remis à -1, mémoire rendue, trois fois de suite."""
    q = Quete(j)
    b = q.b
    q("quest_session_reset"), q("quest_floor_handlers_reset")
    libre, images = q.repos(), set()
    for tour in range(3):
        q.charger(image_de_quete(*assemble(
            op(0x95, 0, 1) + op(0xA1, 2) + op(0xA2, 3) + op(0xA5, 4) + op(0xBA, 2) + op(0xC5) + op(0xE5) + op(0xCB, 1, 3, b"Suite") + RET,
            op(0x19, 20, 1) + RET, op(0x19, 21, 1) + RET, RET, RET)))
        if b.r32(QUETE) != q.q or any(q.reg(0, 256)) or b.peek(TABLEAU, 0xD8) != bytes(0xD8):
            yield "quête chargée : registres ou tableau non remis à 0"
        q.fil()
        q.image()
        etages = struct.unpack("<18i", b.peek(ETAGES, 72))
        if etages != (1,) + (-1,) * 17 or q.resultats() != (2, 3, 4, 2) or not b.r32(CLE) or b.r32(TELEPORT):
            yield f"après le fil 0 : étages {etages}, résultats {q.resultats()}"
        if b.peek(TABLEAU, 0xD8) != (bytes(0x24) + b"Suite".ljust(32, b"\0") + struct.pack("<I", 3)).ljust(0xD8, b"\0"):
            yield "tableau de quête : mauvaise entrée"
        b.w32(ETAGE, 0)
        if not q.r("TQuestThread_create_floor_handler"):
            yield "pas de fil pour l'étage 0"
        b.w32(ETAGE, 3)
        if q.r("TQuestThread_create_floor_handler"):
            yield "un fil pour un étage sans gestionnaire"
        b.w32(ETAGE, 0)
        q("quest_run_exit_thread")                   # sortie : le fil tourne aussitôt, sans attendre l'image
        if q.reg(21) != 1:
            yield "le fil de sortie n'a pas tourné"
        for _ in range(5):
            q.image()
        if q.reg(20) != 1 or q.reg(21) != 1 or q.fils():
            yield f"gestionnaire d'étage et sortie : {q.reg(20, 2)}, {len(q.fils())} fils"
        q.fil(1), q.fil(1)
        images.add(b.r32(q.q + 0xAC))
        b.w32(EN_QUETE, 1), b.w32(INVERSES, 1), b.w32(ULTIMES, 1), b.w32(ETAGES, *[7] * 18)
        q("quest_session_reset"), q("quest_floor_handlers_reset")
        q.image(), q.image()
        if b.r32(QUETE) or q.fils() or b.r32(EN_QUETE) or b.r32(CLE) or not b.r32(TELEPORT) \
                or b.r32(INVERSES) or b.r32(ULTIMES) or b.r32(0x8C47A744):
            yield "après la sortie : la quête ou ses drapeaux restent"
        if q.resultats() != (-1,) * 4 or b.peek(ETAGES, 72) != b"\xFF" * 72 or b.peek(TABLEAU, 0xD8) != bytes(0xD8):
            yield f"après la sortie : résultats {q.resultats()}, étages ou tableau"
        if q.r("TQuestThread_create", 0) or q.r("TQuestThread_create_floor_handler"):
            yield "un fil créé sans quête"
        if q.repos() != libre:
            yield f"tour {tour} : mémoire perdue"
    b.poke(IMAGE, image_de_quete(RET * 8) + b"\xAA" * 0x404)             # le contexte, parti d'une mémoire sale
    b.poke(CTX, b"\x5A" * 0x88), b.w32(0x8C4EBFC0, VIDE, VIDE)
    q("quest_context_init", IMAGE, CTX)
    vu, n = b.peek(CTX, 0x88), 0x1D4 + 8
    if struct.unpack("<3I", vu[:12]) != (IMAGE + 0x1D4, IMAGE + n, IMAGE + n + 4) or \
            {k for k in range(12, 0x84) if vu[k]} != SALES or vu[0x84:] != b"\x5A" * 4:
        yield f"quest_context_init : {vu.hex()}"
    if b.peek(IMAGE + n + 4, 0x404) != bytes(0x400) + b"\xAA" * 4 or any(b.peek(0x8C4EBFC0, 6)):
        yield "quest_context_init : registres ou variables non remis à 0"
    d = image_de_quete(RET)                          # origine du script : 0 rien, 2 et 4 tampon du réseau, 3 carte mémoire
    for source, tampon in ((0, BIN), (2, BIN), (4, BIN), (3, VM)):
        b.w32(BIN, 0), b.w32(BIN_N, 0), b.w32(VM, 0), b.w32(VM_N, 0)
        b.poke(IMAGE, d + b"\xAA" * 0x400)
        b.w32(tampon, IMAGE), b.w32(BIN_N if tampon == BIN else VM_N, len(d)), b.w32(SOURCE, source)
        b.poke(TABLEAU, b"\x77" * 0xD8)
        o = q.r("quest_script_create")
        if o != b.r32(QUETE) or bool(o) != bool(source):
            yield f"origine {source} : quête {o:08X}"
        if o and (b.peek(b.r32(o + 0xAC), len(d)) != d or any(b.peek(TABLEAU, 0xD8)) or b.r32(o + 0x10) != b.r32(COUCHES) or b.r32(o + 0xB4)):
            yield f"origine {source} : script mal copié, ou tableau, parent, emplacement"
        q("quest_session_reset")
        q.image(), q.image()
    if len(images) == 3:                             # la première quitte la ville du vidage : place différente
        yield "les images de quête n'ont pas été rendues au tas du système"


# ---- en ligne ----------------------------------------------------------------------------------------------------
@regle("OPC-7")
def registres_en_ligne(j):
    """sync_register, sync_register2, send_regwork et gset : même registre ou drapeau chez tous ; hors borne, rien."""
    postes = partie(j, 2)
    quetes = []
    for p in postes:
        d = image_de_quete(RET)
        p.b.poke(IMAGE, d + bytes(0x400))
        p.b.w32(BIN, IMAGE), p.b.w32(BIN_N, len(d)), p.b.w32(SOURCE, 2)
        quetes.append(p("quest_script_create", pas=10**7).r[0])
        p.b.poke(DRAPEAUX, bytes(0x200))

    def jouer(k, code):
        p = postes[k]
        p.b.poke(CODE, code)
        p.b.poke(CTX, p.b.peek(quetes[k] + 0x28, 0x84))
        p.b.w32(CTX, CODE)
        if p("quest_thread_execute", CTX).r[0] != 2:
            p.j.fautes.append("script non fini")
        partis[:] = [p.b.peek(FIL + 20, 16)] if p.b.r32(FIL) > FIL + 16 else []
        relayer(postes)
        return [list(struct.unpack("<256i", a.b.peek(a.b.r32(q + 0x30), 0x400))) for a, q in zip(postes, quetes)]
    R, partis = [[0] * 256 for _ in postes], []
    for k in (0, 1):
        for r, v in ((0, 1), (5, -2), (255, 0x12345678), (256, 9), (0xFFFF, 9)):
            for n in (0xD9, 0xEF, 0xF0):
                if n == 0xD9:
                    vu = jouer(k, op(n, r, v) + RET)
                else:
                    vu = jouer(k, op(0x09, 77, v) + op(n, r, 77) + RET)
                    R[k][77] = v
                if r < 256:
                    R[0][r] = R[1][r] = v
                if vu != R:
                    yield f"opcode {n:02X}, console {k}, registre {r} : mauvais registres"
                t = struct.unpack("<BBHBBHHHi", partis[0]) if partis else (0,) * 9
                if (t[0], t[2], t[3], t[4], t[6], t[8]) != (0x60, 16, 0x77, 3, r, v):
                    yield f"opcode {n:02X}, console {k}, registre {r} : envoi {t}"
        jouer(k, op(0x13, 0x55 + k) + op(0x15, 0x155 + k) + op(0x10, 1) + op(0x16, 0x255 + k, 1) + RET)
        if not partis or partis[0][4:6] != b"\x75\x02":
            yield f"drapeau posé par la console {k} : envoi {partis}"
        R = [list(struct.unpack("<256i", a.b.peek(a.b.r32(q + 0x30), 0x400))) for a, q in zip(postes, quetes)]
        for i, p in enumerate(postes):
            if not all(drapeau(p.b.peek(DRAPEAUX + 0x80 * p.b.r32(DIFF), 0x80), f + k) for f in (0x55, 0x155, 0x255)):
                yield f"drapeaux posés par la console {k} : absents de la console {i}"
        jouer(k, op(0x14, 0x55 + k) + RET)           # constaté : gclear reste local, même en ligne
        vu = [drapeau(p.b.peek(DRAPEAUX + 0x80 * p.b.r32(DIFF), 0x80), 0x55 + k) for p in postes]
        if vu != [int(i != k) for i in (0, 1)]:
            yield f"gclear en ligne par la console {k} : {vu}"


# ---- textes ------------------------------------------------------------------------------------------------------
@regle("TEXTE-1")
def balises(j):
    """Balises des textes : registres, couleurs, nom et métier du héros, heure ; balise inconnue ôtée (constaté : `<rue>`, r
    sans nombre, donne R0) ; le reste intact."""
    m = Machine(j)
    b = m.b
    b.w32(0x8C4EBF08, REGS)
    b.poke(NOM_PERSO, b"Dupont\0")
    for r, v in ((0, 0), (7, -5), (255, 123456789), (12, -0x80000000)):
        b.w32(REGS + 4 * r, v)
    b.w32(LOCAL, 0)
    cas = [(b"Bonjour.\nSuite\tC3", b"Bonjour.\nSuite\tC3"), (b"", b""), (b"<r0>,<r7>,<r255>,<r12>", b"0,-5,123456789,-2147483648"),
           (b"a<color 3>b<color 0>c<color 7>", b"a\tC3b\tC0c\tC7"), (b"<r256>x<r-1>y<color 8>z<zut>t", b"xyzt"), (b"<rue>", b"0"),
           (b"<time>", b"01:12"), (b"<pl_name>!", b"Dupont!"), (b"\x82\xa0<r7>\x82\xa2", b"\x82\xa0-5\x82\xa2"), (b"avant <r7", b"avant ")]
    for src, bon in cas:
        b.poke(IMAGE, src + b"\0" * 8), b.poke(IMAGE + 0x1000, b"\xEE" * 0x100)
        x = j("quest_text_expand_tags", IMAGE, IMAGE + 0x1000)
        vu = b.peek(IMAGE + 0x1000, 0x100)
        if x.r[0] != IMAGE + 0x1000 or vu != (bon + b"\0").ljust(0x100, b"\xEE"):
            yield f"{src} : {vu.split(bytes(1))[0]}"
    textes = {}
    for t in (b"hero name", b"name hero", b"hero job", b"name job"):
        b.poke(IMAGE, b"<" + t + b">\0")
        j("quest_text_expand_tags", IMAGE, IMAGE + 0x1000)
        textes[t] = b.peek(IMAGE + 0x1000, 0x40).split(b"\0")[0]
    if textes[b"hero name"] != textes[b"name hero"] or textes[b"hero job"] != textes[b"name job"] or not all(textes.values()) \
            or textes != textes_origine():
        yield f"nom ou métier du héros : {textes}"


@functools.lru_cache(None)
def textes_origine():
    j, out = origine(), {}
    j.b.w32(LOCAL, 0)
    for t in (b"hero name", b"name hero", b"hero job", b"name job"):
        j.b.poke(IMAGE, b"<" + t + b">\0")
        j("quest_text_expand_tags", IMAGE, IMAGE + 0x1000)
        out[t] = j.b.peek(IMAGE + 0x1000, 0x40).split(b"\0")[0]
    return out


# ---- effets, comparés à l'original -------------------------------------------------------------------------------
# Sauts, appels, aléa et opcodes qui bouclent ou attendent le disque : testés ailleurs, ou hors d'atteinte (doc 273).
SANS_EFFET = {0x28, 0x29, 0x40, 0x41, *range(0x2A, 0x40), 0xA0, 0x123, 0x19B, 0x1B1, 0x1B2, 0x1B3, 0x1B4, 0x1B5, 0x1B6}
# NPCPLAYERCHAR.DAT, lu par TGStream_load_file pour créer un PNJ : une routine copie 0x1400 octets de MODELES dans r5.
MODELES = ARENA + 0x30000
COPIE = _hw(0xD105, 0xE705, 0x4718, 0x6216, 0x2522, 0x4710, 0x8FFB, 0x7504, 0x000B, 0xE000, 0x0009, 0x0009) + struct.pack("<I", MODELES)
PREPARE = b"".join((op(0x70), op(0x64), op(0x6B), op(0x98), op(0x9A), op(0xC5), op(0xE5), op(0xD0), op(0xD4), op(0xC7), op(0x72, 0),
                    op(0x90, 5), op(0x93, 1), op(0x82), op(0xEB, 1), op(0xD6, b"Un"), op(0x5A, b"Deux"), op(0xC1, 1, b"Trois")))


def arguments_effet(n, g):
    """Trois jeux : joueur 0 et zéros ; petits nombres ; registres bien remplis."""
    rng = random.Random(f"{n} {g}")
    regs = [0 if g == 0 else rng.randrange(12 if g == 1 else 300) for _ in range(256)]
    a = []
    for c in formats()[n]:
        if c == "S":
            a.append(b"Texte <r3>")
        elif c in "bw":
            a.append([rng.randrange(64) for _ in range(3)])
        else:
            a.append(0 if g == 0 else rng.randrange(1, 8 if g == 1 else 64))
    return regs, a


def effet(m, n, g):
    m.regs, a = arguments_effet(n, g)
    x = m(op(n, *a) + SYNC, pas=10**6)
    return x.issue, m.etat if m.ok else None, m.lus, x.ecrits


def machines_effets(j):
    """Deux départs : le vidage, et le vidage après une suite d'opcodes qui éteignent, bloquent ou ouvrent."""
    for prepare in (b"", PREPARE):
        m = Machine(j.neuve())
        m.talons({sdk("njWaitVSync"): 0})
        m.b.poke(noms()["TGStream_load_file"], COPIE), m.b.poke(MODELES, bytes(0x1400))
        m.b.poke(ETIQ, bytes(4 * N_ETIQ))
        m.regs = [0] * 256
        m(prepare + SYNC, pas=10**6)
        m.b.figer()
        yield m


@functools.lru_cache(None)
def effets_origine():
    out = {}
    for k, m in enumerate(machines_effets(origine())):
        for n in formats():
            if n not in SANS_EFFET:
                for g in range(3):
                    out[k, n, g] = effet(m, n, g)
    return out


@regle("OPC-8")
def effets(j):
    """Chaque opcode, six situations : mêmes registres, mêmes octets écrits en mémoire, même état que l'original."""
    bon = effets_origine()
    for k, m in enumerate(machines_effets(j)):
        for n in formats():
            if n in SANS_EFFET:
                continue
            for g in range(3):
                if bon[k, n, g][0] != "retour":      # l'original lui-même déraille avec ces arguments
                    continue
                m.j.fautes, garde = [], m.j.fautes
                vu = effet(m, n, g)
                m.j.fautes = garde
                for quoi, a, c in zip(("issue", "état du fil", "registres", "octets écrits"), vu, bon[k, n, g]):
                    if quoi == "octets écrits" and PERMIS:
                        a, c = ([x for x in struct.iter_unpack("<2I", z) if not any(p <= x[0] < q for p, q in PERMIS)] for z in (a, c))
                    if a != c:
                        yield f"opcode {n:03X}, départ {k}, jeu {g} : {quoi} différents de l'original"


# ---- objets du joueur, appels vers le reste du jeu -----------------------------------------------------------------
@regle("OPC-10")
def objets_par_la_quete(j):
    """Une quête donne, cherche et reprend un objet : le sac du joueur suit, les registres disent l'identifiant ou -1."""
    q = Quete(j)
    b = q.b

    def script(code, **regs):
        """Joue un script ; regs : r100=[…] valeurs posées avant. Rend les 256 registres."""
        if b.r32(QUETE):                             # quest_session_reset remettrait aussi les numéros d'objets à leur début
            b.w32(q.q + 4, b.r32(q.q + 4) | 1)
            q.image(), q.image()
        q.charger(image_de_quete(b"".join(op(9, int(r[1:]) + k & 0xFF, v) for r, l in regs.items() for k, v in enumerate(l)) + code + RET))
        q.fil()
        q.image(), q.image()
        return q.reg(0, 256)

    def sac():
        q.image()
        return [(d[:12], struct.unpack_from("<I", d, 12)[0]) for _e, _f, d in q.sac()]
    arme = (0, 4, 0, 2, 0, 0, 1, -10, 3, 25, 0, 0)
    depart = sac()
    absents = (0, 0x2F, 0)
    r = script(op(0xB7, 100, 50) + op(0xB4, 100, 51) + op(0xB7, 100, 52) + op(0xB7, 200, 53), r100=arme, r200=absents)
    plein = sac()
    neuf = [x for x in plein if x not in depart]
    if len(neuf) != 1 or neuf[0][0] != bytes(v & 0xFF for v in arme) or (r[50], r[51], r[52], r[53]) != (-1, neuf[0][1], neuf[0][1], -1):
        yield f"item_create2 puis item_check : sac {neuf}, registres {r[50:54]}"
    r = script(op(0xB6, 100, 0xF4) + op(0xB7, 100, 49) + SYNC + op(0xB6, 100, 50) + op(0xB6, 100, 0xF5), r100=arme, r245=[7] * 11)
    # L'objet repris reste trouvable jusqu'à la fin de l'image (constaté : voir aussi le doc 271).
    if r[0xF4:] != arme or r[49] == -1 or r[50] != -1 or sac() != depart:
        yield f"item_delete2 : registres {r[0xF4:]}, {r[50]}, {len(sac()) - len(depart)} objet de trop"
    r = script(op(0xB3, 254, 60) + op(0xB7, 254, 61), r254=(3, 1, 0))      # R254, R255, R0
    ajout = [x for x in sac() if x not in depart]
    if len(ajout) != 1 or ajout[0][0][:3] != bytes((3, 1, 0)) or r[60] == -1 or r[61] != ajout[0][1]:
        yield f"item_create, registres repliés : {ajout}, {r[60:62]}"
    while len(sac()) < 30:
        avant = len(sac())
        script(op(0xB4, 100, 51), r100=arme)
        if len(sac()) != avant + 1:
            yield "le sac ne se remplit pas"
            return
    complet = sac()
    r = script(op(0xB4, 100, 51) + op(0xB3, 100, 52), r100=arme)
    if r[51:53] != (-1, -1) or sac() != complet:
        yield f"sac plein : {r[51:53]}"
    argent = b.r32(q.joueur + 0x184) + 0x20
    b.w32(argent, 500)
    for n, want in ((250, 750), (999999, 999999), (-1000, 998999), (-2000000, 998999 - 2000000 & VIDE)):
        script(op(0xB0, 0, n) + op(0xB0, 9, 1))      # joueur 9 absent : rien
        if b.r32(argent) != want:
            yield f"pl_add_meseta {n} : {b.r32(argent)} au lieu de {want}"


def angle(d):
    """Degrés -> tour de 65536, tronqué vers 0."""
    return int(en_flottant(flottant(en_flottant(flottant(d * 65536.0)) / 360.0)))


POS, ANGLE = "position", "angle"
VERS = (                                             # (opcode, fonction appelée, ce que valent r4 à r7 : rang du registre, ou rien de vérifié)
    (0x66, "quest_npc_create_at_6x69", (4, 5, POS, ANGLE)), (0x7C, "quest_npc_create_at_pk_6x69", (4, 6, 5, POS)),
    (0x7F, "quest_npc_create_at_with_id_6x69", (4, 5, 6, POS)), (0x6D, "quest_player_send_stop_at_6x3E", (4, POS, ANGLE)),
    (0x84, "camera_start_pan", (POS, 3, 4)), (0xC0, "TParticleCtrl_spawn_counted", (POS, 3, None, 4)),
    (0x87, "TTecLuker_create_for_player", (3, POS)), (0x76, "player_send_teleport", (None, POS, ANGLE)),
    (0x8A, "object_sets_spawn_group", (0, 1, 2)), (0xC4, "quest_map_designate", (1, 0, 2, 3)), (0x88, "is_room_cleared", (0, 1)),
    (0x7D, "player_send_teleport", (None, POS, ANGLE)), (0xCE, "player_send_teleport", (6, POS, ANGLE)))


@regle("OPC-11")
def vers_le_jeu(j):
    """Opcodes à registres consécutifs : la bonne fonction du jeu reçoit positions, angle et numéros ; envois 6x67 et 6x40."""
    m = Machine(j, graine=11)
    b, vraies = m.b, {}
    b.w32(LOCAL, 0)
    b.poke(noms()["TGStream_load_file"], COPIE), b.poke(MODELES, bytes(0x1400))

    def entree(code, but):
        """Exécute code et s'arrête à l'entrée de la fonction but ; rend (registres SH-4, pile) ou None."""
        a = noms()[but]
        vraies.setdefault(a, b.peek(a, 2))
        b.poke(a, ARRET), b.poke(CODE, code + SYNC)
        m.contexte()
        b.poke(REGS, struct.pack("<256I", *[x & VIDE for x in m.regs]))
        x = b.run(noms()["quest_thread_execute"], (CTX,), pas=10**6, r15=E.SP)
        fin = x.issue == "illégale" and x.ou == a and (x.r[4:8], struct.unpack("<2i", b.peek(x.r[15], 8)))
        b.poke(a, vraies[a])
        return fin
    for n, but, sens in VERS:
        for r in (0, 20, 249 if n in (0x76, 0x8A, 0xC4, 0x88) else 200, 254 if n in (0x76, 0x8A, 0xC4, 0x88) else 1):
            v = [-1234, 77, 5000, 270, 3, 5, 2]      # x, y, z, degrés, puis numéros
            if n in (0x8A, 0xC4, 0x88):
                v = [2, 1, 7, 9, 0, 0, 0]
            for k, x in enumerate(v):
                m.regs[r + k & 0xFF] = x
            code = op(n, *{"B": (r,), "BB": (100, r), "LL": (r, 0), "LB": (0, r)}[formats()[n]])
            vu = entree(code, but)
            if not vu:
                yield f"opcode {n:02X}, registre {r} : {but} non appelée"
                continue
            for k, c in enumerate(sens):
                got = s32(vu[0][k])
                if c == POS:
                    bon = b.peek(vu[0][k], 12) == struct.pack("<3f", *v[:3])
                elif c is None:
                    bon = True
                else:
                    want = angle(v[3]) if c == ANGLE else v[c]
                    bon = not (got ^ want) & (0xFFFF if c != ANGLE else VIDE)
                if not bon:
                    yield f"opcode {n:02X}, registre {r} : argument {k + 1} de {but} faux ({got})"
            if but in ("quest_npc_create_at_pk_6x69", "quest_npc_create_at_with_id_6x69") and vu[1][0] != angle(v[3]):
                yield f"opcode {n:02X} : angle {vu[1][0]}"
    b.w32(ETAGE, 7)                                  # 6x67 : événement à l'étage courant ou donné ; 6x40 : marche vers x, z
    m.regs[20:24] = [-50, 999, 60, 0]
    for code, but, want in ((op(0xB8, 0x123), "send_subcommand", struct.pack("<BBHIII", 0x67, 4, 0, 7, 0x123, 0)),
                            (op(0xE3, 4, 0x77), "send_subcommand", struct.pack("<BBHIII", 0x67, 4, 0, 4, 0x77, 0)),
                            (op(0xA8, 20, 0), "send_or_dispatch_subcommand", struct.pack("<BBHffI", 0x40, 4, 0, -50, 60, 0))):
        vu = entree(code, but)
        if not vu or b.peek(vu[0][0], 16) != want:
            yield f"opcode {code[0]:02X} : envoi {b.peek(vu[0][0], 16).hex() if vu else None}"
    for rendu in (0, 1):                             # salle vidée ou non
        m.talons({"is_room_cleared": rendu})
        m.regs[100] = 5
        if m(op(0x88, 100, 20) + RET).issue != "retour" or m.lus[100] != rendu:
            yield f"if_zone_clear : {m.lus[100]} au lieu de {rendu}"
    m.talons()
    for i in (0, 5, 6, VIDE):                        # tableau de quête : six entrées
        d = m.rng.randbytes(0x100)
        b.poke(TABLEAU - 0x10, d)
        m(op(0xCB, i, 0x1234, b"Un titre") + RET)
        want = bytearray(d)
        if i < 6:
            want[0x10 + 36 * i:0x10 + 36 * i + 36] = b"Un titre".ljust(32, b"\0") + struct.pack("<I", 0x1234)
        if b.peek(TABLEAU - 0x10, 0x100) != want:
            yield f"set_quest_board_handler {i} : mauvaise entrée"
        b.poke(TABLEAU - 0x10, d)
        m(op(0xCC, i) + RET)
        want = bytearray(d)
        if i < 6:
            want[0x10 + 36 * i:0x10 + 36 * i + 36] = bytes(36)
        if b.peek(TABLEAU - 0x10, 0x100) != want:
            yield f"clear_quest_board_handler {i} : mauvaise entrée"
    p = b.r32(0x8C42D92C)                            # joueur 0 : points de vie sous 1/n du maximum
    for vie, maxi, n in ((50, 100, 2), (49, 100, 2), (51, 100, 2), (24, 100, 4), (25, 100, 4), (1, 100, 0), (100, 100, 1), (99, 100, 1)):
        b.poke(p + 0x330, struct.pack("<h", vie)), b.poke(p + 0x198, struct.pack("<h", maxi))
        m.regs[9] = n
        m(op(0x69, 9, 0) + RET)
        if m.lus[9] != int(n > 0 and vie * n < maxi):
            yield f"p_hpstat {vie}/{maxi}, 1/{n} : {m.lus[9]}"
    m.regs[9] = 2
    m(op(0x69, 9, 5) + op(0x6A, 10, 5) + op(0x6A, 11, 0) + RET)
    if m.lus[9:12] != [0, 0, 0]:
        yield f"joueur absent ou vivant : {m.lus[9:12]}"


# ---- défauts d'origine -------------------------------------------------------------------------------------------
@regle("OPC-9")
def defauts(j):
    """Défauts d'origine, constatés : opcode vide, 17e appel, `>` seul, étage négatif, write1/2/4, division par 0."""
    m = Machine(j, etiquettes=[0, VIDE], graine=9)
    b = m.b

    def brut(nom, *args, pas=20000):
        return b.run(noms()[nom], args, pas=pas, r15=E.SP)
    vides = [k for k in range(512) if k not in formats() and not b.r32(OPCODES + 8 * k)]
    for k in vides[:3] + vides[-3:]:                 # entrée vide : le jeu appelle l'adresse 0
        m.contexte()
        b.poke(CODE, (bytes([k]) if k < 256 else bytes([0xF8, k & 0xFF])) + RET)
        if brut("quest_thread_execute", CTX).issue == "retour":
            yield f"opcode vide {k:03X} : le fil continue"
    b.poke(NOM_PERSO, b"\xA5" * 8)                   # 17e appel : le retour va sur quest_pl_name
    b.poke(ETIQ, struct.pack("<18I", *[4 * k for k in range(18)]))
    b.poke(CODE, b"".join(op(0x29, k + 1) + RET for k in range(17)) + SYNC)
    m.contexte()
    brut("quest_thread_execute", CTX)
    if b.r32(NOM_PERSO) != 4 * 16 + 3 or b.peek(NOM_PERSO + 4, 4) != b"\xA5" * 4:
        yield f"17e appel : {b.peek(NOM_PERSO, 8).hex()}"
    b.w32(0x8C4EBF08, REGS)
    b.poke(IMAGE, b"a>b\0")
    if brut("quest_text_expand_tags", IMAGE, IMAGE + 0x1000).issue != "limite":
        yield "« > » sans « < » ne bloque plus"
    for k in (18, 0x7FFFFFFF):
        for nom in ("quest_set_floor_handler", "quest_clear_floor_handler"):
            if brut(nom, k, 1).issue != "limite":
                yield f"{nom}({k}) : ne bloque plus"
    autour = b.peek(ETAGES - 8, 88)
    if brut("quest_set_floor_handler", -1, 0x77).issue != "retour" or b.peek(ETAGES - 8, 88) != autour[:4] + struct.pack("<I", 0x77) + autour[8:]:
        yield "étage -1 : autre effet que l'original"
    for n, taille in ((0x1B3, 1), (0x1B4, 2), (0x1B5, 4)):      # le premier argument est ignoré : l'adresse s'écrit elle-même
        m.regs[3], m.regs[4] = IMAGE + 0x100, IMAGE + 0x200
        b.poke(IMAGE + 0x100, bytes(0x200))
        m(op(n, 3, 4) + RET)
        want = bytearray(0x200)
        want[0x100:0x100 + taille] = struct.pack("<I", IMAGE + 0x200)[:taille]
        if b.peek(IMAGE + 0x100, 0x200) != want:
            yield f"opcode {n:03X} : autre effet que l'original"
    for n in (0x1E, 0xE9, 0x1F, 0xEA):               # division par 0 : pas de faute, même résultat que l'original
        for v in (7, -7, 0):
            m.regs[3], m.regs[4] = v, 0
            m(op(n, 3, 4 if n in (0x1E, 0xE9) else 0) + RET)
            if m.etat != 2 or m.lus[3] != divisions_par_zero()[n, v]:
                yield f"opcode {n:02X}, {v} par 0 : {m.lus[3]:X}"


@functools.lru_cache(None)
def divisions_par_zero():
    m, out = Machine(origine()), {}
    for n in (0x1E, 0xE9, 0x1F, 0xEA):
        for v in (7, -7, 0):
            m.regs[3], m.regs[4] = v, 0
            m(op(n, 3, 4 if n in (0x1E, 0xE9) else 0) + RET)
            out[n, v] = m.lus[3]
    return out
