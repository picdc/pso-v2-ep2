#!/usr/bin/env python3
"""Phase 379 (docs/dc/585-terminaux-complets.md) : les terminaux des quêtes du Labo disent la même chose qu'au GC.

Au GC, une capsule (0x229), un terminal (0x8B) ou une sphère (0x2B8, 0x15) peut lancer une étiquette du script de **zone**
(map_ruin, map_space, map_jungle, map_seabed) au lieu de celui de la quête. Le DC n'a pas de script de zone dans ces étages, et son
terminal lance toujours une étiquette de la quête. Ici, le code atteint par ces objets est lu sur le disque GC, traduit par quest216,
puis ajouté à la fin du script de la quête : étiquettes neuves après la dernière de la table, registres que la quête ne nomme pas.
Les placements GC sont récrits avant les règles des étages, qui gardent alors l'objet d'elles-mêmes.

En Ultimate, le GC lit un second jeu de scripts (map_ruin_e_u.bin) : au Temple et au Vaisseau, les monstres y ont leurs autres noms
(phase 466, docs/dc/610). Le code qui diffère est copié aussi, et l'entrée du terminal choisit selon la difficulté.

Rien n'est ajouté à une quête sans tel objet : script et placements identiques à l'octet.
"""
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


quest216 = _load("quest216")
NONE = 0xFFFFFFFF
CAPSULE, COMPUTER, SPHERES = 0x0229, 0x008B, (0x02B8, 0x0015)
EP2_ZONE = 0x12
# Zone GC -> script, lu dans la table de sauts de PsoV3.dol (0x804C8A30) : une arène a celui de sa région.
AREA_SCRIPTS = {**dict.fromkeys((0x13, 0x14, 0x20), "ruin"), **dict.fromkeys((0x15, 0x16, 0x21), "space"),
                **dict.fromkeys((0x17, 0x18, 0x19, 0x1A, 0x1B, 0x1E), "jungle"), **dict.fromkeys((0x1C, 0x1D, 0x1F), "seabed")}
DC_TO_GC_AREA = {v: a for (a, _gv), (z, v) in quest216.GC_AREAS.items() if z == EP2_ZONE}
# Opcodes copiés -> rang des arguments qui sont des registres, rang de celui qui est une étiquette (ou une liste). Tout autre : refus.
OPS = {0x01: ((), None), 0x02: ((), None), 0x08: ((0, 1), None), 0x09: ((0,), None), 0x11: ((0,), None), 0x13: ((), None),
       0x17: ((1,), None), 0x19: ((0,), None), 0x28: ((), 0), 0x29: ((), 0), 0x2A: ((1,), 0), 0x2B: ((1,), 0), 0x2D: ((0,), 2),
       0x3E: ((0, 1), 2), 0x40: ((0,), 1), 0x50: ((), None), 0x51: ((0,), None), 0x54: ((), None), 0x5A: ((), None), 0x5B: ((), None),
       0x5C: ((), None), 0x5E: ((), None), 0x70: ((), None), 0x71: ((), None), 0x72: ((), None), 0x73: ((), None), 0x82: ((), None),
       0x83: ((), None), 0xCD: ((0,), None), 0xF828: ((0, 1), None)}
RUNS = {0xCD: 4}                                           # particle_id lit quatre registres de suite
RET, JMP, LETI, JMPI_EQ, READ_SWITCH = 0x01, 0x28, 0x09, 0x2D, 0xF82D
# go_floor(joueur, étage) n'agit que sur le joueur local de ce numéro. Le GC y met 0 : « Disconnect VR link » n'y marche que pour le
# premier joueur. Écart voulu (phase 380, décision de l'utilisateur) : le numéro du joueur local est lu juste avant.
GET_CLIENT_ID, GO_FLOOR = 0xE6, 0xF828
GET_DIFFICULTY, ULTIMATE = 0xF808, 3                       # get_difficulty_level_v2 : 0 à 3
MARGIN = 8                                                 # comme quest216.free_regs : un opcode peut lire des registres de suite


def _formats(fmts):
    full = dict(fmts)
    for op, (_n, f, _h, _d) in quest216.NEW_OPS.items():
        full.setdefault(quest216.dc_index(op), (f, None))
    return full


def _defined(labels, lab):
    return 0 < lab < len(labels) and labels[lab] != NONE


class Zone:
    """Script de zone GC traduit : instructions, étiquettes."""
    def __init__(self, name, fmts, raw=None, ultimate=False):
        raw = raw if raw is not None else (EP2 / f"disc/extract/files/map_{name}_e{'_u' * ultimate}.bin").read_bytes()
        t = quest216.translate(quest216.gc_quest(raw), fmts)
        self.name, self.labels = name, t.labels
        self.ins = quest216.disasm(bytes(t.code), t.labels, _formats(fmts), t.data)
        self.at = {a: i for i, (a, _o, _x) in enumerate(self.ins)}

    def block(self, lab):
        """Rangs des instructions de l'étiquette, jusqu'au premier ret ou jmp."""
        k = i = self.at[self.labels[lab]]
        while self.ins[k][1] not in (RET, JMP):
            k += 1
        return range(i, k + 1)

    def reach(self, roots):
        """(étiquettes, rangs d'instruction) atteints depuis roots."""
        todo, labs, used = list(roots), set(), set()
        while todo:
            lab = todo.pop()
            if lab in labs:
                continue
            if not _defined(self.labels, lab):
                raise SystemExit(f"map_{self.name} : étiquette {lab} absente")
            labs.add(lab)
            k = self.at[self.labels[lab]]
            while k not in used:
                if k >= len(self.ins):
                    raise SystemExit(f"map_{self.name} : le code de l'étiquette {lab} sort du script")
                used.add(k)
                _a, op, args = self.ins[k]
                if op not in OPS:
                    raise SystemExit(f"map_{self.name} : opcode {op:#x} non prévu")
                lk = OPS[op][1]
                if lk is not None:
                    todo += args[lk] if isinstance(args[lk], list) else [args[lk]]
                if op in (RET, JMP):
                    break
                k += 1
        return labs, used


def changed(z, u, labs):
    """Étiquettes de labs (atteintes dans u, script Ultimate) dont le code, ou celui qu'elles visent, n'est pas celui de z."""
    def shape(s, lab):
        out, refs = [], []
        for k in s.block(lab):
            _a, op, args = s.ins[k]
            lk, args = OPS.get(op, ((), None))[1], list(args)
            if lk is not None:
                refs += args[lk] if isinstance(args[lk], list) else [args[lk]]
            out.append((op, args))
        return out, refs
    out, refs = set(), {}
    for lab in labs:
        mine, refs[lab] = shape(u, lab)
        if not _defined(z.labels, lab) or shape(z, lab)[0] != mine:
            out.add(lab)
    while True:
        more = {lab for lab in labs if lab not in out and out & set(refs[lab])}
        if not more:
            return out
        out |= more


def objects(o):
    return [o[i:i + 0x44] for i in range(0, len(o) - 0x43, 0x44)]


def target(x):
    """(étiquette de zone, interrupteur ou None) d'un placement GC qui lance le script de zone ; None sinon."""
    ty, (p4, p5, p6) = struct.unpack_from("<H", x)[0], struct.unpack_from("<3i", x, 0x34)
    if ty == CAPSULE and p6 > 0 and not 100 <= p5 <= 999:
        return (p6, p4 if p4 >= 0 else None)
    if (ty == COMPUTER and p6 > 0 or ty in SPHERES and p5 > 0) and p4 > 0:
        return (p4, None)
    return None


def retarget(x, lab):
    """Le placement, visant l'étiquette lab du script de la quête (0 : muet)."""
    x, ty = bytearray(x), struct.unpack_from("<H", x)[0]
    if ty == CAPSULE:
        struct.pack_into("<2i", x, 0x38, 100 if lab else 0, lab)
    elif ty == COMPUTER:
        struct.pack_into("<i", x, 0x34, lab)
        struct.pack_into("<i", x, 0x3C, 0)
    else:
        struct.pack_into("<2i", x, 0x34, lab, 0)
    return bytes(x)


def free_registers(t, fmts):
    """Registres que le script traduit ne nomme pas (marge comprise), hors r0 à r9 et r240 à r255."""
    full, used = _formats(fmts), set()
    for _a, op, args in quest216.disasm(bytes(t.code), t.labels, full, getattr(t, "data", ())):
        for f, v in zip([c for c in full[quest216.dc_index(op)][0] if c != "n"], args):
            for w in (v if isinstance(v, list) else [v]):
                if f == "B":
                    used.update((w + k) & 0xFF for k in range(MARGIN))
    return [r for r in range(10, 240) if r not in used]


def take(free, n):
    """n registres de suite pris dans free (modifié)."""
    for i in range(len(free) - n + 1):
        if free[i + n - 1] - free[i] == n - 1:
            out = free[i:i + n]
            del free[i:i + n]
            return out
    raise SystemExit("terminaux : pas assez de registres libres")


def register_map(zones, free):
    """{registre de zone: registre libre}, commun aux zones de la quête : chaque terminal recharge les siens en commençant."""
    single, runs = set(), set()
    for z, used in zones:
        for k in used:
            _a, op, args = z.ins[k]
            for r in OPS[op][0]:
                v = args[r]
                single.update(v if isinstance(v, list) else [v])
                if op in RUNS:
                    runs.add((v, RUNS[op]))
    out = {}
    for base, n in sorted(runs):
        if any(base + k in out for k in range(n)):
            raise SystemExit("terminaux : suites de registres qui se touchent")
        out.update(zip(range(base, base + n), take(free, n)))
    for r in sorted(single - set(out)):
        out[r] = take(free, 1)[0]
    return out


def attach(n, t, blocks, floors, fmts, gc_floor=lambda f: f, say=print, zones=None):
    """Ajoute à t (quête traduite) le code de zone visé par ses placements ; rend les blocs GC récrits.
    floors : {étage DC: variante}. zones : {nom: Zone} déjà lues (rempli au besoin ; « nom_u » : script Ultimate)."""
    zones = {} if zones is None else zones
    want, out, mute = {}, dict(blocks), 0                  # (zone, étiquette, interrupteur) -> étiquette neuve
    for floor, var in sorted(floors.items()):
        name = AREA_SCRIPTS.get(DC_TO_GC_AREA.get(var)) if floor else None
        if name is None:
            continue
        for x in objects(blocks.get((1, gc_floor(floor)), b"")):
            g = target(x)
            if g is None:
                continue
            if name not in zones:
                zones[name], zones[name + "_u"] = Zone(name, fmts), Zone(name, fmts, ultimate=True)
            if _defined(zones[name].labels, g[0]) and (g[1] is None or g[1] <= 0xFF):
                want.setdefault((name, *g), None)
    if want:
        used = {m: zones[m].reach([lab for z, lab, _s in want if z == m]) for m in sorted({k[0] for k in want})}
        other = {}                                         # {zone: étiquettes du script Ultimate à copier}
        for m in list(used):
            u = zones[m + "_u"]
            labs = changed(zones[m], u, u.reach([lab for z, lab, _s in want if z == m])[0])
            if labs:
                other[m] = labs
                used[m + "_u"] = (labs, {k for lab in labs for k in u.block(lab)})
        free = free_registers(t, fmts)
        gate = take(free, 2) if other or any(s is not None for _z, _l, s in want) else None
        regs = register_map([(zones[m], u) for m, (_labs, u) in used.items()], free)
        full, before = _formats(fmts), len(t.code)
        taken = {v for b in blocks.values() for i in range(0, len(b) - 3, 4) for v in struct.unpack_from("<i", b, i)}
        taken |= {int(v) for b in blocks.values() for i in range(0, len(b) - 3, 4) for v in struct.unpack_from("<f", b, i) if 0 < v < 65536}

        def new_label():
            while len(t.labels) in taken:                  # un placement nomme déjà ce numéro, vide jusqu'ici
                t.labels.append(NONE)
            t.labels.append(NONE)
            return len(t.labels) - 1

        def emit(op, *args):
            t.code += quest216.encode(op, full[quest216.dc_index(op)][0], list(args))
        num = {(m, lab): new_label() for m, (labs, _u) in used.items() for lab in sorted(labs)}
        for m, (labs, _u) in used.items():
            if m.endswith("_u"):                           # code commun : une seule copie, celle du script normal
                num.update({(m, lab): v for (z, lab), v in list(num.items()) if z == m[:-2] and lab not in labs})
        for m, (labs, u) in used.items():
            z, starts = zones[m], {}
            for lab in labs:
                starts.setdefault(z.labels[lab], []).append(lab)
            for k in sorted(u):
                a, op, args = z.ins[k]
                for lab in starts.get(a, ()):
                    t.labels[num[m, lab]] = len(t.code)
                rr, lk = OPS[op]
                args = list(args)
                for r in rr:
                    args[r] = [regs[v] for v in args[r]] if isinstance(args[r], list) else regs[args[r]]
                if lk is not None:
                    args[lk] = [num[m, v] for v in args[lk]] if isinstance(args[lk], list) else num[m, args[lk]]
                if op == GO_FLOOR:
                    emit(GET_CLIENT_ID, args[0])
                emit(op, *args)
        locked = None
        for key in want:
            m, lab, switch = key
            ultimate = lab in other.get(m, ())
            if switch is None and not ultimate:
                want[key] = num[m, lab]
                continue
            if switch is not None and locked is None:
                locked = new_label()
                t.labels[locked] = len(t.code)
                emit(RET)
            want[key] = new_label()
            t.labels[want[key]] = len(t.code)
            if switch is not None:                         # capsule à interrupteur : rien tant qu'il n'est pas mis, comme au GC
                emit(LETI, gate[0], switch)
                emit(READ_SWITCH, gate[0])
                emit(JMPI_EQ, gate[1], 0, locked)
            if ultimate:
                emit(GET_DIFFICULTY, gate[0])
                emit(JMPI_EQ, gate[0], ULTIMATE, num[m + "_u", lab])
            emit(JMP, num[m, lab])
        quest216.check(bytes(t.code), t.labels, fmts, getattr(t, "data", ()))
        say(f"q{n} : terminaux du GC, scripts {', '.join(f'map_{m} ({len(labs)} étiquettes)' for m, (labs, _u) in used.items())} ; "
            f"{len(want)} entrées, +{len(t.code) - before} octets de code, {len(regs) + 2 * bool(gate)} registres")
    for floor, var in floors.items():
        name = AREA_SCRIPTS.get(DC_TO_GC_AREA.get(var)) if floor else None
        key = (1, gc_floor(floor))
        if name is None or key not in blocks:
            continue
        objs = objects(blocks[key])
        for i, x in enumerate(objs):
            g = target(x)
            if g is not None:
                lab = want.get((name, *g)) or 0
                mute += not lab
                objs[i] = retarget(x, lab)
        out[key] = b"".join(objs) + blocks[key][len(objs) * 0x44:]
    if mute:
        say(f"q{n} : {mute} objet(s) muet(s), étiquette absente du script de zone")
    return out
