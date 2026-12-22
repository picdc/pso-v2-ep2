#!/usr/bin/env python3
"""Phase 328 (docs/dc/447-recettes-montague.md) : recettes de Montague ajoutées aux quêtes 20 et 21 du Ver.2, en cinq langues
(tools/dc/zone249.py appelle configure après celui de quest323).

  python3 -I tools/dc/quest328.py --gc-files disc/extract/files --dc DOSSIER [--rom decomp/build/baserom.bin]    (écrit le compte rendu)

Le script d'origine est gardé à l'octet. Ajouts : du code à la fin, des étiquettes à la fin de la table, et une seule étiquette
déplacée, END (426), la sortie de la chaîne de tests : elle mène aux tests neufs, qui finissent par le saut d'origine.

Chaque recette copie les deux blocs d'une recette d'origine du même script (FIRST : « je prends le matériau », puis son
étiquette de réussite : fondu, dialogue, arme) et n'y change que le matériau, l'arme et le message de fin. Ce message est celui du
GC dans la même langue. Aucun fichier de quête n'est dans le dépôt : tout est lu dans le disque du DC et dans celui du GC.
"""
import argparse
import importlib.util
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


zone154, quest216 = _load("zone154"), _load("quest216")
zone144 = quest216._load("zone144") if hasattr(quest216, "_load") else _load("zone144")
items176 = _load("items176")

QUESTS, LANGS = (20, 21), "EFGJS"
CHAIN, END, FIRST = 420, 426, 430                          # étiquettes : premier test, sortie des tests, blocs de la première recette
NONE = 0xFFFFFFFF
LETI, SWITCH, JMP, RET, CHECK, DELETE, CREATE, WINDOW, WINDOW_END = 0x09, 0x33, 0x28, 0x01, 0xB7, 0xB6, 0xB4, 0x5A, 0x5E
PART = (3, items176.PARTS_GROUP)                           # 030Dxx
# armes GC (groupe, variante) des recettes 6 à 19, dans l'ordre du GC. 6 à 11 : le Ver.2 anglais les a, les autres langues non ;
# mêmes codes au GC et au DC. 12 à 19 : armes de la phase 327. Les six premières (0 à 5) sont dans les dix scripts du Ver.2.
OLD = [(0x62, 0), (0x60, 0), (0x53, 0), (0x54, 0), (0x67, 0), (0x4D, 0)]
OLD_GROUP = 0x0E                                           # matériaux DC 030E00 à 030E05
GC_ORDER = [(0x91, 0), (0x8E, 0), (0xA0, 0), (0xA2, 0), (0xA2, 1), (0xA2, 2), (0x96, 0), (0xA1, 0)]
# quête 21 allemande du Ver.2 : le test de 030D05 (SHIELD OF DELSABER) range son résultat en r64 et lit r204, l'échange ne se fait
# jamais. L'instruction d'origine reste ; la recette est refaite dans les tests ajoutés.
BROKEN = ((3, 0x0D, 5), (1, 2, 0x1A), (1, 2, 0x1A))
COUNT = 20


def recipes():
    """[(matériau DC, objet DC, objet GC)] : la recette 5 (défaut allemand), puis 6 à 19."""
    dc = {(c, v): (0, g, k) for c, v, g, k in items176.MONTAGUE}
    return [BROKEN] + [((3, OLD_GROUP, i), (0, *w), (0, *w)) for i, w in enumerate(OLD)] + \
        [((*PART, items176.PARTS[i][1]), dc[w], (0, *w)) for i, w in enumerate(GC_ORDER)]


def known(prog):
    """Matériaux qu'un script échange déjà : les trois leti d'un item_check dont le résultat est bien celui que lit le saut."""
    out = set()
    for k, (_a, o, x) in enumerate(prog):
        if o == CHECK and prog[k + 1][1] == SWITCH and prog[k + 1][2][0] == x[1] and [y[1] for y in prog[k - 3:k]] == [LETI] * 3:
            out.add(tuple(y[2][1] for y in prog[k - 3:k]))
    return out


class Bin:
    """.bin DC : en-tête, code, étiquettes (décalages dans le code, NONE = absente)."""
    def __init__(self, raw):
        c, t, s = struct.unpack_from("<3I", raw)
        if c != quest216.HEAD or s != len(raw) or (s - t) % 4:
            raise SystemExit(f"quest328 : en-tête inattendu ({c:#x}, {t:#x}, {s:#x}, {len(raw):#x})")
        self.head, self.code = raw[:c], raw[c:t]
        self.labels = list(struct.unpack_from(f"<{(s - t) // 4}I", raw, t))

    def bytes(self):
        code = self.code + bytes(-len(self.code) % 4)
        t = len(self.head) + len(code)
        return struct.pack("<3I", len(self.head), t, t + 4 * len(self.labels)) + self.head[12:] + code + \
            struct.pack(f"<{len(self.labels)}I", *self.labels)


def ops(b, fmts):
    return quest216.disasm(b.code, b.labels, fmts)


def block(b, prog, label):
    """(octets, [(décalage dans le bloc, opcode, arguments)]) de l'étiquette au premier ret compris."""
    at = b.labels[label]
    k = next((i for i, x in enumerate(prog) if x[0] == at), None)
    if k is None:
        raise SystemExit(f"quest328 : étiquette {label} hors d'une instruction")
    e = next(i for i in range(k, len(prog)) if prog[i][1] == RET)
    return b.code[at:prog[e][0] + 1], [(a - at, o, x) for a, o, x in prog[k:e + 1]]


def patched(raw, listing, regs, jumps=(), text=None):
    """Bloc copié : valeurs des leti {registre: valeur}, étiquettes [(ancienne, neuve)], message de la fenêtre."""
    out, done, left = bytearray(raw), set(), dict(jumps)
    cut = None
    for i, (a, o, x) in enumerate(listing):
        if o == LETI and x[0] in regs:
            struct.pack_into("<I", out, a + 2, regs[x[0]])
            done.add(x[0])
        elif o == SWITCH and x[2] in left:
            struct.pack_into("<H", out, a + 6, left.pop(x[2]))
        elif o == WINDOW:
            cut = (a + 1, listing[i + 1][0])
    if done != set(regs) or left or (text is None) != (cut is None):
        raise SystemExit(f"quest328 : bloc inattendu (registres {sorted(done)}, étiquettes {left}, message {cut})")
    if text is not None:
        out[cut[0]:cut[1]] = text + b"\0"
    return bytes(out)


def windows(gc_raw):
    """{objet créé (type, groupe, variante), codes GC: message « arme reçue »} du script GC."""
    q = quest216.gc_quest(gc_raw)
    out, regs, text = {}, {}, None
    for _a, o, x in quest216.decode(q):
        name = quest216.GC_OPS[o]["name"]
        if name == "leti":
            regs[x[0]] = x[1]
        elif name == "arg_pushs":
            text = x[0]
        elif name == "window_msg" and {200, 201, 202} <= set(regs):
            out.setdefault((regs[200], regs[201], regs[202]), text)
    return out


def extend(raw, gc_raw, fmts):
    """.bin DC avec les recettes qui lui manquent ; [(matériau, étiquettes, message)]"""
    b = Bin(raw)
    prog, msgs = ops(b, fmts), windows(gc_raw)
    had = known(prog)
    todo = [x for x in recipes() if x[0] not in had]
    if len(had) + len(todo) != COUNT:
        raise SystemExit(f"quest328 : {len(had)} recettes d'origine et {len(todo)} ajoutées, {COUNT} attendues")
    miss = [gc for _p, _a, gc in todo if gc not in msgs]
    if miss:
        raise SystemExit(f"quest328 : armes sans message au GC {miss}")
    # la sortie de la chaîne : un jmp, gardé tel quel à la fin des tests neufs
    tail, end = block(b, prog, END)
    if [o for _a, o, _x in end] != [JMP, RET]:
        raise SystemExit("quest328 : la sortie des tests n'est pas un saut")
    test, tl = block(b, prog, CHAIN)
    if [o for _a, o, _x in tl] != [LETI, LETI, LETI, CHECK, SWITCH, JMP, RET] or tl[4][2][2] != FIRST:
        raise SystemExit("quest328 : premier test inattendu")
    take, kl = block(b, prog, FIRST)
    good = next(x[2] for _a, o, x in kl if o == SWITCH)
    give, gl = block(b, prog, good)
    if [o for _a, o, _x in kl].count(DELETE) != 1 or [o for _a, o, _x in gl].count(CREATE) != 1:
        raise SystemExit("quest328 : blocs de la première recette inattendus")
    code, labels, rep = bytearray(b.code), list(b.labels), []
    n0 = len(labels)
    test_at = lambda k: n0 + 3 * k                         # noqa: E731
    labels += [NONE] * (3 * len(todo))
    labels[END] = len(code)
    for k, (part, arm, gc) in enumerate(todo):
        me, a, g = test_at(k), test_at(k) + 1, test_at(k) + 2
        labels[me] = len(code)
        t = bytearray(patched(test, tl, dict(zip((201, 202, 203), part)), [(FIRST, a)]))
        at = next(x for x, o, _y in tl if o == JMP)
        last = k == len(todo) - 1
        if last:
            code += t[:at] + tail
        else:
            struct.pack_into("<H", t, at + 1, test_at(k + 1))
            code += t
        rep.append((part, me, a, g, msgs[gc]))
    for k, (part, arm, gc) in enumerate(todo):
        me, a, g = test_at(k), test_at(k) + 1, test_at(k) + 2
        labels[a] = len(code)
        code += patched(take, kl, dict(zip((201, 202, 203), part)), [(good, g)])
        labels[g] = len(code)
        code += patched(give, gl, dict(zip((200, 201, 202), arm)), text=msgs[gc])
    b.code, b.labels = bytes(code), labels
    return b.bytes(), rep


def files(read_dc, gc_dir, fmts, say=lambda s: None):
    """{nom du fichier DC: octets}"""
    out = {}
    for n in QUESTS:
        for lang in LANGS:
            nm = f"PSO/QUEST/QUEST{n}_{lang}.BIN"
            raw = read_dc(nm)
            out[nm], rep = extend(raw, (pathlib.Path(gc_dir) / "Quest" / f"quest{n}_{lang.lower()}.bin").read_bytes(), fmts)
            say(f"quête {n} {lang} : {len(raw)} -> {len(out[nm])} octets, {len(rep)} recettes, étiquettes {rep[0][1]} à {rep[-1][3]}")
    return out


def quest_files(base, gc):
    def run(S, iso, rom, mapdir, say):
        add, rep = base(S, iso, rom, mapdir, say)
        more = files(iso.read_file, gc, zone144.op_formats(rom), say)
        if set(more) & {p.lstrip("/") for p in (*add, *rep)}:
            raise SystemExit("quest328 : quêtes 20 et 21 déjà modifiées")
        rep.update(more)
        return add, rep
    return run


def check_quest(base, gc):
    def run(iso, rom, S, say):
        good = base(iso, rom, S, say)
        fmts, seen = zone144.op_formats(rom), 0
        for n in QUESTS:
            for lang in LANGS:
                b = Bin(iso.read_file(f"PSO/QUEST/QUEST{n}_{lang}.BIN"))
                seen += len(known(ops(b, fmts))) == COUNT
        say(f"  recettes de Montague : {seen} scripts à {COUNT} recettes sur {len(QUESTS) * len(LANGS)}")
        return good & (seen == len(QUESTS) * len(LANGS))
    return run


def configure(gc):
    zone154.QUEST_FILES = quest_files(zone154.QUEST_FILES, gc)
    zone154.QUEST_CHECK = check_quest(zone154.QUEST_CHECK, gc)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--gc-files", required=True)
    ap.add_argument("--rom", default=str(EP2 / "decomp" / "build" / "baserom.bin"))
    ap.add_argument("--dc", required=True, help="dossier des QUEST2x_*.BIN d'origine")
    a = ap.parse_args()
    files(lambda n: (pathlib.Path(a.dc) / n.rsplit("/", 1)[1]).read_bytes(), a.gc_files,
          zone144.op_formats(open(a.rom, "rb").read()), print)
    return 0


if __name__ == "__main__":
    sys.exit(main())
