"""Essais automatiques d'une fonction du jeu (phase 160, lot 1) : arguments tirés de sa signature, objets fabriqués.

Une variante fixe le contenu de l'arène et la sorte de valeurs. Tout vient de graines fixes : deux lancements donnent
les mêmes essais. Un essai ne compte que si la fonction d'origine rend la main normalement."""
import csv
import functools
import random
import re
import struct

from banc import ARENA, ARENA_SIZE, GARDE, RAM, STACK, dump, flottant
from common import BASE, DECOMP, exe, functions

TEXTE = (BASE, 0x8C26C140)                           # code du jeu (symbols/memory-map.csv, game_text)
ARENES = 48                                          # contenus d'arène ; une variante v utilise arene(v % ARENES)
VARIANTES = 480                                      # essais de la recherche guidée (tests/recensement.py)
PAS = 120000
VT_DEFAUT = 0x8C26D23C                               # TObjAction : 86 méthodes, donne une cible valable aux appels virtuels
OBJ = 0x1000                                         # un faux objet tous les 4 Kio de l'arène
SP = STACK - 64                                      # 16 mots d'arguments de pile au-dessus


def _csv(name):
    with open(DECOMP / "symbols" / name, newline="") as f:
        return list(csv.DictReader(x for x in f if not x.startswith("#")))


@functools.lru_cache(None)
def vtables():
    """classe -> vtable, et méthode -> vtable de la première classe qui la porte."""
    classe, methode = {}, {}
    for r in _csv("vtables.csv"):
        v = int(r["vtable"], 16)
        for c in (r["class"] or "").split():
            classe.setdefault(c, v)
        for i in range(int(r["n_methods"])):
            o = v + 8 + 4 * i - BASE
            if 0 <= o < len(exe()) - 4:
                methode.setdefault(struct.unpack_from("<I", exe(), o)[0], v)
    for r in _csv("class-hierarchy.csv"):
        if r["class"]:
            classe.setdefault(r["class"], int(r["vtable"], 16))
    return classe, methode


@functools.lru_cache(None)
def vivants():
    """vtable -> objets de cette classe présents dans le vidage (mot +0x18, voisins plausibles)."""
    w = struct.unpack("<4194304I", dump())
    vt = {v for v in vtables()[0].values()} | {v for v in vtables()[1].values()}
    out = {}
    for i in range(0x41B000 // 4, len(w)):
        if w[i] in vt and i % 2 == 0:
            o = RAM + 4 * i - 0x18
            if all(x == 0 or RAM <= x < RAM + 0x1000000 for x in w[i - 4:i]):
                out.setdefault(w[i], []).append(o)
    return out


@functools.lru_cache(None)
def signatures():
    """adresse -> (type rendu, [types des paramètres]) ; variadiques et structures par valeur comprises telles quelles."""
    out = {}
    for r in _csv("signatures.csv"):
        m = re.match(r"\s*(.*?)\s*[\w:~.]+\s*\((.*)\)\s*$", r["signature"])
        if m:
            ps = [p.strip() for p in re.split(r"[|,]", m[2]) if p.strip() not in ("", "void")]
            out[int(r["address"], 16)] = (m[1].strip(), [re.sub(r"\s*\w+$", "", p).strip() or p for p in ps])
    return out


def fonctions_du_jeu():
    return [a for a, (_n, k) in sorted(functions().items()) if TEXTE[0] <= a < TEXTE[1] and k >= 4]


# ---- arène ---------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def arene(v):
    if v >= ARENES:
        return arene(v % ARENES)
    rng = random.Random(f"arene {v}")
    n = ARENA_SIZE // 4
    if v < 2:
        w = [0] * n
    else:
        zero = (0.3, 0.55, 0.15, 0.4, 0.7)[v % 5]
        w = []
        for _ in range(n):
            x = rng.random()
            if x < zero:
                w.append(0)
            elif x < zero + (1 - zero) * 0.35:
                w.append(objet(rng))
            elif x < zero + (1 - zero) * 0.55:
                w.append(rng.randrange(12))
            elif x < zero + (1 - zero) * 0.75:
                w.append(rng.randrange(120) | rng.randrange(120) << 16)
            elif x < zero + (1 - zero) * 0.95:
                w.append(flottant(rng.choice([1.0, 0.5, -1.0, rng.uniform(-50, 50), rng.uniform(0, 1), rng.uniform(-900, 900)])))
            else:
                w.append(rng.getrandbits(32))
    for o in range(OBJ // 4, n, OBJ // 4):
        w[o + 6] = VT_DEFAUT
        w[o + 4] = w[o + 5] = 0                      # parent et enfants : listes vides
        w[o + 2] = w[o + 3] = 0
    return struct.pack(f"<{n}I", *w)


def objet(rng):
    return ARENA + OBJ * rng.randrange(1, ARENA_SIZE // OBJ)


ENTIERS = [0, 1, 2, 3, 4, 5, 7, 10, 15, 31, 50, 100, 127, 200, 255, 0xFFFFFFFF]


@functools.lru_cache(None)
def indices(fn):
    """Constantes et décalages de champ que fn utilise (lus dans son code) : elles mènent aux branches rares."""
    val, dec = {0, 1}, set()
    for pc in atteignables(fn):
        o, = struct.unpack_from("<H", exe(), pc - BASE)
        h, d = o >> 12, o & 255
        if h == 14 or o >> 8 == 0x88:
            val.add(d - 256 if d & 128 else d)
            dec.add(d)
        elif h in (1, 5):
            dec.add(4 * (o & 15))
        elif o >> 8 in (0x80, 0x84):
            dec.add(o & 15)
        elif o >> 8 in (0x81, 0x85):
            dec.add(2 * (o & 15))
        elif h == 9 and pc + 4 + 2 * d - BASE < len(exe()) - 2:
            x, = struct.unpack_from("<h", exe(), pc + 4 + 2 * d - BASE)
            val.add(x)
            dec.add(x)
    return sorted(val), sorted(x for x in dec if 0x1C <= x < OBJ - 4)


def arguments(fn, v):
    """(entiers r4.., flottants fr4.., mots de pile, vtable de l'objet 1 ou None, champs à y poser)."""
    rng = random.Random(f"{fn:x} {v}")
    rendu, ps = signatures().get(fn, ("", None))
    classe, methode = vtables()
    if ps is None:
        ps = ["?"] * 4
    ints, flts, vt = [], [], None
    for k, p in enumerate(ps):
        if p in ("f32", "float") and len(flts) < 8:
            flts.append(flottant([0.0, 1.0][v] if v < 2 else rng.choice([0.0, 1.0, -1.0, 0.5, rng.uniform(-100, 100), rng.uniform(0, 1)])))
            continue
        ptr = p.endswith("*")
        if k == 0 and (ptr or p == "?"):
            t = p.rstrip("* ")
            vt = classe.get(t) or methode.get(fn)
            live = vivants().get(vt, []) if v % ARENES in (2, 3, 4) else []
            ints.append(live[(v // ARENES * 3 + v % ARENES - 2) % len(live)] if live else ARENA + OBJ)
        elif ptr or (p == "?" and rng.random() < 0.5):
            ints.append(0 if v > 1 and rng.random() < 0.1 else ARENA + OBJ * (k + 2) if v < 2 else objet(rng))
        else:
            ints.append(v if v < 2 else rng.choice(indices(fn)[0]) + rng.choice([0, 0, 0, 1, -1]) if rng.random() < 0.5
                        else rng.choice(ENTIERS) if rng.random() < 0.8 else rng.randrange(0x400))
    if not ints:
        ints = [0]
    pile = ints[4:] + ([rng.choice(ENTIERS[:8]) for _ in range(4)] if fn not in signatures() else [])
    champs = []
    if v > 1:
        val, dec = indices(fn)
        for x in dec:
            if rng.random() < 0.4:
                y = rng.choice(val)
                champs.append((x, struct.pack("<h", max(-32768, min(32767, y))) if x & 3 else struct.pack("<i", y)))
    return ints[:4], flts, pile[:16], vt, champs


BIOS = (0x8C001000, 0x8C001002, 0x8C001004, 0x8C001006, 0x8C0010F0, 0x8C001008)    # cibles des vecteurs 8C0000B0..E0


def regler(banc):
    """Réglage commun aux essais : matériel factice, appels au BIOS sans effet (rendent 0)."""
    banc.materiel_factice()
    banc.stubs(dict.fromkeys(BIOS, 0))
    return banc


def preparer(banc, v):
    """Pose l'arène de la variante v (état de départ)."""
    from banc import lib
    lib().sh4_reset(banc.c)
    banc.poke(ARENA, arene(v))
    banc.poke(SP, bytes(64))


def poser(banc, e, v):
    """Pose ce qui dépend de la fonction ; à appeler après preparer(banc, v)."""
    _i, _f, pile, vt, champs = e
    banc.poke(ARENA + OBJ, arene(v)[OBJ:2 * OBJ])
    for x, b in champs:
        banc.poke(ARENA + OBJ + x, b)
    banc.w32(ARENA + OBJ + 0x18, vt or VT_DEFAUT)
    banc.poke(SP, struct.pack(f"<{len(pile)}I", *[x & 0xFFFFFFFF for x in pile]).ljust(64, b"\0"))


def jouer(banc, fn, e, pas=PAS, ecrits=True):
    return banc.run(fn, e[0], e[1], pas=pas, r15=SP, ecrits=ecrits)


def vu(fn, x):
    """Ce que l'appelant voit : valeur rendue selon la signature, octets changés, écritures au matériel, registres à conserver."""
    t = signatures().get(fn, ("?", None))[0]
    r0 = None if t in ("void", "f32", "float") else x.r[0]
    f0 = x.f[0] if t in ("f32", "float", "?") else None
    return (x.issue, r0, f0, x.materiel, x.n_ecrits, x.ecrits)


def conserve(x):
    """Registres que l'appelé doit rendre : r8..r14, r15."""
    return [f"r{i}" for i in range(8, 15) if x.r[i] != GARDE[i - 8]] + ([] if x.r[15] == SP else ["r15"])


# ---- instructions atteignables, mutations --------------------------------------------------------------------
@functools.lru_cache(None)
def sauts():
    return {int(r["jump"], 16): [int(x, 16) for x in r["targets"].split()] for r in _csv("jump-tables.csv")}


def atteignables(fn, img=None, borne=0x4000):
    """Adresses des instructions de fn, en suivant les branchements."""
    img = exe() if img is None else img
    vus, pile = set(), [fn]
    while pile:
        pc = pile.pop()
        while pc not in vus and BASE <= pc < BASE + len(img) - 2 and abs(pc - fn) < borne:
            vus.add(pc)
            o, = struct.unpack_from("<H", img, pc - BASE)
            h, n = o >> 12, o >> 8 & 15
            if h == 8 and n in (9, 11, 13, 15):
                d = o & 255
                pile.append(pc + 4 + 2 * (d - 256 if d & 128 else d))
                if n >= 13:
                    vus.add(pc + 2)
                    pc += 4
                    continue
            elif h == 10:
                d = o & 0xFFF
                pile.append(pc + 4 + 2 * (d - 4096 if d & 2048 else d))
                vus.add(pc + 2)
                break
            elif o == 0x000B or o & 0xF0FF in (0x402B, 0x0023):
                vus.add(pc + 2)
                pile += sauts().get(pc, [])
                break
            elif h == 11 or o & 0xF0FF in (0x400B, 0x0003):
                vus.add(pc + 2)
                pc += 4
                continue
            pc += 2
    return vus


def mutation(o):
    """Opcode abîmé, ou None s'il n'y a pas de faute parlante : test inversé, borne décalée, ±1, écriture perdue."""
    h, n, d = o >> 12, o >> 8 & 15, o & 15
    if h == 8 and n in (9, 11, 13, 15):
        return o ^ 0x0200
    if h == 3:
        return {0x2: o ^ 4, 0x6: o ^ 4, 0x3: o ^ 4, 0x7: o ^ 4, 0xC: o ^ 4, 0x8: o ^ 4}.get(d)
    if h == 2 and d in (0, 1, 2):
        return 0x0009
    if h == 1:
        return 0x0009
    if h == 2 and d in (9, 11):
        return o ^ 2
    if h == 7:
        return o & 0xFF00 | (o + 1) & 255 if n != 15 else None
    if h == 14:
        return o & 0xFF00 | (o + 1) & 255
    if h == 15:
        return {0: o | 1, 1: o ^ 1, 2: o ^ 2, 3: o ^ 1, 5: o ^ 1, 10: 0x0009}.get(d)
    if h == 12 and n in (9, 11):
        return o ^ 0x0200
    if h == 4 and o & 255 in (0x00, 0x01, 0x08, 0x09, 0x18, 0x19):
        return o ^ 1
    return None
