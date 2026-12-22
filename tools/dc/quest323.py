#!/usr/bin/env python3
"""Phase 323 (docs/dc/443-quete-q222.md) : quête q222 « Seat of the Heart » dans l'image commune (tools/dc/zone249.py appelle
configure après celui de quest320).

Même chaîne que q216 et q239 (tools/dc/quest320.py) : traduction tools/dc/quest216.py (opcodes neufs F8D7..F8E0, ext/quest323),
placements tools/dc/zone217.py, menu de la guilde après la dernière quête de quest320, toujours visible. Source : newserv (vr
q222), copie locale, usage local seulement ; aucun fichier de quête dans le dépôt.

Étages (DC) : 0 Labo, 2 Temple Beta (variante 12), 4 Vaisseau Beta (15), 5 CCA (3), 0xE arène du Gol Dragon (8 ; étage 15 du GC,
qui est le salon au DC ; 0x10, sa place en jeu libre, est ici la Côte de nuit), 0x10 Côte de nuit (27), 0x11 Tour (17).
"""
import contextlib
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


quest320 = _load("quest320")
zone217, zone216, zone190 = quest320.zone217, quest320.zone216, quest320.zone190
zone184, zone154, zone152, zone144 = quest320.zone184, quest320.zone154, quest320.zone152, quest320.zone144
quest216, zone167 = quest320.quest216, quest320.zone167

EXT = EP2 / "ext" / "quest323" / "ext.json"
NUMBER, FOLDER, NAME = 222, "vr", "vr222"
WANT = {0: 1, 2: 12, 4: 15, 5: 3, 0xE: 8, 0x10: 27, 0x11: 17}
ARENA, ARENA_GC = 0xE, 0xF                                # arène du Gol Dragon : étage DC de cette quête, étage GC
TOWER = quest320.TOWER[0]
# PNJ du Labo propres à q222. 0x25 TObjNpcARM00 et 0x27 TObjNpcHFW00 : mêmes types au DC (table de la ville 8C2F9A18, modèles
# chargés avec la zone). Les autres n'ont pas de modèle au DC, remplacés selon leur rôle : 0xF3 Karen -> 0x07 (comme Elly), 0xF7
# Nol -> 0x01, 0xFC soldat -> 0x19, 0xFD guichetier -> 0x1D (comme aux autres salles).
NPCS = {(0x25, 42): 0x25, (0x27, 70): 0x27, (0xF3, 42): 0x07, (0xF7, 10): 0x01, (0xFC, 10): 0x19, (0xFD, 40): 0x1D}
# Objets de q222 hors des règles de q216, q239 et du jeu libre, gardés : étage DC -> types (même code au GC et au DC).
# Temple : TOVS2Wreck01, 02, 05, 06 (8C257644…), débris du duel 2, tous dans bm_o_vs2.bml comme 0x1A3 et 0x1A4 déjà gardés.
# Vaisseau et Tour : 0x23 TOAttackableCol, 0x24 TOSwitchAttack, 0x25 TOSwitchTimer (sans modèle), 0x83 TObjLazerFence4 (chargé par la table du duel 1, 8C2F8B48).
KEEP = {2: [0x01A1, 0x01A2, 0x01A5, 0x01A6], 4: [0x0023, 0x0025, 0x0083], 0x11: [0x0023, 0x0024]}
# Retirés, étage DC -> {type: raison}.
DROP = {2: {0x0153: "TOTrapAncient01, piège : modèle bm_o_trap_ancient01 absent de l'archive du Temple"}}
# CCA : 0x20F TOTrapChainSawDamage. ext184_saw_create ne charge sa table hors de la Tour que depuis la phase 314
# (ext/zone184, quest320.KEEP_314) : gardé si elle est là, retiré sinon.
SAW = 0x020F
if SAW not in getattr(quest320, "KEEP_314", ()):
    DROP[5] = {SAW: "TOTrapChainSawDamage, scie : attend ext/zone184 de la phase 314"}

# Ennemis retirés : le PNJ muet de la Tour (étiquette 0) n'a ni classe ni modèle au DC.
DROP_ENE = {0x11: {0x00F6: "TObjNpcNgcBase, PNJ muet bm_n_delta_w_body : modèle du GC seul"}}


def without(o, types, size=0x44):
    """(fiches sans ces types, {type: nombre retiré})."""
    out, n = [], {}
    for x in (o[i:i + size] for i in range(0, len(o) - size + 1, size)):
        t = struct.unpack_from("<H", x)[0]
        if t in types:
            n[t] = n.get(t, 0) + 1
        else:
            out.append(x)
    return b"".join(out), n


def source():
    """(Quest, blocs) ; l'étage 15 du GC est déjà à sa place du DC (0xE)."""
    q, blocks = zone216.source(NUMBER, quest320.QUESTS / FOLDER)
    if any(f == ARENA for _k, f in blocks):
        raise SystemExit(f"q{NUMBER} : étage {ARENA:#x} déjà employé")
    return q, {(k, ARENA if f == ARENA_GC else f): b for (k, f), b in blocks.items()}


def tower_rules():
    """Tour : règles de la phase 314 (quest320.tower_rules) si elle est là, les mêmes sinon."""
    if hasattr(quest320, "tower_rules"):
        return quest320.tower_rules()
    warp, boss = zone190.warp_rule(TOWER)
    quest = {t: zone152.OBJECTS[t] for t in (zone217.CAPSULE, zone217.COMPUTER) if t in zone152.OBJECTS}
    return {**zone184.rules(), **quest, zone216.QUEST_COL_A: (zone216.QUEST_COL_A, "keep"), 0x0201: (0x0002, warp),
            0x0019: (0x0002, boss)}


@contextlib.contextmanager
def patched():
    """Le temps de la quête : quest320.patched, l'arène du Gol Dragon à l'étage 0xE, les règles de la Tour."""
    old_boss = dict(zone217.BOSS_FLOORS)
    old_after = dict(zone190.BOSS_AFTER)
    zone217.BOSS_FLOORS[ARENA] = zone190.BOSSES[zone190.GOL]
    zone190.BOSS_AFTER[4] = ARENA                         # téléporteur de boss du Vaisseau
    try:
        with quest320.patched():
            old_rules, old_ready = zone190.rules, zone190.READY

            def rules(floor):
                base = tower_rules() if floor == TOWER else old_rules(floor)
                return {**base, **{t: (t, "keep") for t in KEEP.get(floor, ())}}
            zone190.rules = rules
            zone190.READY = old_ready | {TOWER}
            try:
                yield
            finally:
                zone190.rules, zone190.READY = old_rules, old_ready
    finally:
        zone190.BOSS_AFTER.clear()
        zone190.BOSS_AFTER.update(old_after)
        zone217.BOSS_FLOORS.clear()
        zone217.BOSS_FLOORS.update(old_boss)


def script(fmts, say):
    q, blocks = source()
    with patched():
        t, floors = zone217.script(NUMBER, q, fmts, say)
    if floors != WANT:
        raise SystemExit(f"q{NUMBER} : étages {floors}, attendus {WANT}")
    return q, blocks, t, floors


def quest(rom, mapdir, say):
    """{chemin: octets} de la quête (.dat, .bin des 5 langues) ; Quest GC."""
    q, blocks, t, floors = script(zone144.op_formats(rom), say)
    for kind, drop, size, what in ((1, DROP, 0x44, "objets"), (2, DROP_ENE, 0x48, "ennemis")):
        for f, why in drop.items():
            blocks[(kind, f)], n = without(blocks[(kind, f)], why, size)
            for k, v in sorted(n.items()):
                say(f"q{NUMBER} étage {f:#x} : {v} {what} {k:#x} retirés ({why[k]})")
    with patched():
        dat = zone217.quest_dat(NUMBER, blocks, floors, mapdir, t.labels, say)
    title, short, long_ = zone216.dc_texts(q)
    hq = quest216.Quest.__new__(quest216.Quest)
    hq.title, hq.short, hq.long, hq.number = title, short, long_, q.number
    add = {f"/PSO/{NAME.upper()}_J.DAT": dat}
    for i, lang in enumerate(zone144.LANGS):
        add[f"/PSO/QUEST/{NAME.upper()}_{lang}.BIN"] = quest216.dc_bin(bytes(t.code), t.labels, i, hq)
    say(f"q{NUMBER} « {q.title} » : .dat {len(dat)} octets, .bin {len(add[f'/PSO/QUEST/{NAME.upper()}_E.BIN'])} octets")
    return add, q


def last():
    """Entrée du menu que suit q222 : la dernière quête de quest320."""
    return quest320.LIST[quest320.ORDER[-1]][1]


def menu(rep, q, say):
    old, out, rank = zone154.QUEST, {}, None
    title, short, long_ = zone216.dc_texts(q)
    try:
        for p, b in rep.items():
            if "QTOFFTITLELIST" in p:
                zone154.QUEST = zone217.After(last())
                out[p], rank = zone167.append_menu(b, zone144.Quest(name=NAME, title=title, short=short, long=long_))
    finally:
        zone154.QUEST = old
    if len(out) != len(zone144.LANGS):
        raise SystemExit(f"menus trouvés : {sorted(out)}")
    say(f"menu de la guilde : {NAME} au rang {rank}, après {last()}")
    return out


def quest_files(base):
    def run(S, iso, rom, mapdir, say):
        add, rep = base(S, iso, rom, mapdir, say)
        more, q = quest(rom, mapdir, say)
        if set(more) & (set(add) | set(iso.files)):
            raise SystemExit(f"q{NUMBER} : fichier déjà présent")
        add.update(more)
        rep.update(menu({p: b for p, b in rep.items() if "QTOFFTITLELIST" in p}, q, say))
        return add, rep
    return run


def check_files(iso, rom, say):
    """Relu dans l'image : 5 langues identiques (hors octet de langue), script égal à la traduction, étages du .dat, menu."""
    fmts, nm = zone144.op_formats(rom), NAME.upper()
    be = iso.read_file(f"PSO/QUEST/{nm}_E.BIN")
    langs = all((lambda b: b[:0x10] + b[0x11:] == be[:0x10] + be[0x11:] and b[0x10] == i)(
        iso.read_file(f"PSO/QUEST/{nm}_{lang}.BIN")) for i, lang in enumerate(zone144.LANGS))
    dq = quest216.Quest(be)
    _q, _b, t, floors = script(fmts, lambda s: None)
    k = quest216.check(dq.code, dq.labels, fmts, t.data)
    same = bytes(t.code) + bytes(-len(t.code) % 4) == dq.code and t.labels == dq.labels
    blk = {f for _a, f, _d in zone144.parse_dat(iso.read_file(f"{zone154.OURS or '/PSO'}/{nm}_J.DAT"))}
    rel = iso.read_file("PSO/QTOFFTITLELIST_E.REL")
    names = [rel[i * 0x1D8 + 0x1C0:i * 0x1D8 + 0x1D0].split(b"\0")[0].decode() for i in range(len(rel) // 0x1D8)]
    mgood = last() in names and names[names.index(last()) + 1:][:1] == [NAME] and len(names) <= 64
    say(f"  {NAME} : 5 langues {'oui' if langs else 'NON'} ; {k} instructions, identique à la traduction "
        f"{'oui' if same else 'NON'} ; étages du .dat {sorted(blk)} {'oui' if blk == set(floors) else 'NON'} ; "
        f"menu ({len(names)} entrées), après {last()} : {'oui' if mgood else 'NON'}")
    return langs and same and blk == set(floors) and mgood


def check_quest(base):
    def run(iso, rom, S, say):
        ok = base(iso, rom, S, say)
        return ok & check_files(iso, rom, say)
    return run


def configure(work, gc=None):
    zone154.INCLUDES.append(EXT)
    for k, v in NPCS.items():
        zone216.NPC_TYPES.setdefault(k, v)
    if gc:
        zone154.QUEST_FILES = quest_files(zone154.QUEST_FILES)
        zone154.QUEST_CHECK = check_quest(zone154.QUEST_CHECK)
