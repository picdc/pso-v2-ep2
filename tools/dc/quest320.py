#!/usr/bin/env python3
"""Phases 320 à 322 (docs/dc/440 à 442) : quêtes q216 « Singing by the beach », q239 « Beach Laughter » et q494
« MAXIMUM ATTACK 2 Ver2 » dans l'image commune (tools/dc/zone249.py, qui appelle configure).

Chaîne de q201 (zone249) : traduction tools/dc/quest216.py (opcodes neufs F8C5..F8D6 dans ext/quest320), placements par la
chaîne des quêtes du Labo (tools/dc/zone217.py) ; étage 0 = Labo, autres étages selon le script. Menu de la guilde : après
q201, toujours visibles. Sources : quêtes de newserv (events q216, q239 ; vr q494), copie locale, accord de l'utilisateur du
2026-12-21, usage local seulement ; aucun fichier de quête dans le dépôt.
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


zone249 = _load("zone249")
zone217, zone216, zone154, zone144 = zone249.zone217, zone249.zone216, zone249.zone154, zone249.zone144
quest216, zone167, zone190, zone219 = zone249.quest216, zone249.zone167, zone249.zone190, zone249.zone219
npc313 = _load("npc313")
npc448 = _load("npc448")
zone184, zone152, zone175, zone182 = zone217.zone184, zone217.zone152, zone217.zone175, zone217.zone182

QUESTS = zone216.SETS.parent
EXT = EP2 / "ext" / "quest320" / "ext.json"
TOWER = (17, zone184.MAP)                                 # variante de la Tour (phase 184)
# numéro -> (dossier newserv, nom DC, {étage DC: variante} attendus)
LIST = {216: ("events", "event216", {0: 1, 9: 5, 16: 27}),
        239: ("events", "event239", {0: 1, 5: 0, 6: 0, 7: 0, 8: 0, 16: 27}),
        494: ("vr", "vr494", {0: 1, 2: 11, 3: 14, 5: 3, 6: 2, 7: 4, 8: 0, 9: 5, 10: 19, 16: 27, 17: 17})}
ORDER = [216, 239, 494]                                   # dans l'image
# Phase 314 (doc 434) : q494 se construit (départs, objets, Tour) et se charge dans Flycast, mais la Jungle Est (étage 7) n'a
# que 15 Ko de tas libre (seuil 150 Ko) : hors de l'image en attendant la décision (classes Ep1 en quête, doc 434 §5).
# Phase 315 (doc 435) : ext197 vaut aussi en quête de l'épisode 2 ; q494 entre dans l'image.
PENDING = []
# PNJ du Labo de ces quêtes absents des tables des phases 194, 216, 249 : types de l'épisode 1, mêmes codes au DC (MaleOld 0x0D,
# MaleTall 0x0E, Governor 0x1B, CloakRoom 0x1D, Expert 0x1E, Secretary 0x20) ; 0xFE comme dans les autres salles (0x1D).
NPCS = {(0x0D, 30): 0x0D, (0x0D, 40): 0x0D, (0x0E, 30): 0x0E, (0x0E, 40): 0x0E, (0x0E, 10): 0x0E, (0xFE, 50): 0x1D,
        (0x1D, 20): 0x1D, (0x1D, 50): 0x1D, (0x1E, 20): 0x1E, (0x1B, 70): 0x1B, (0x20, 70): 0x20}
LAST = zone249.name()                                     # event201 : les trois entrées suivent q201
# Phase 313 (doc 433) : objets des trois quêtes absents des règles du jeu libre.
# Gardés : classes de la table d'objets de la zone 0x12 (copie de la table du Temple de duel 2, 8C2F7630), même code au GC
# et au DC : 0x24 TOSwitchAttack (8C263DD8, sans ressource), 0x0C TOMineIcon03 (8C13E760, modèle des mines, comme 0x0A et
# 0x0D), 0x8B TObjComputer au Temple (8C086224, déjà gardé en jungle ; étiquette selon zone217.computer_rule).
KEEP_313 = [0x0024, 0x000C]
# Retirés avant les règles : décor sans effet sur le script.
SKIP_313 = {0x0001: "TObjParticle (effet ; numéros de particule du GC, non vérifiés au DC)", 0x0085: "TKomorebi, rayons de soleil (décor de la Forêt)", 0x0220: "TObjFish (décor, classe du GC seulement)"}
# Phase 314 (doc 434), q494. Gardés : 0xDE TODummyKeyCave01 (Vaisseau ; témoin d'interrupteur, base de la table de la zone 0x12,
# 8C263648 ; hors des zones 1 à 10, 16 et 17 il n'a pas de modèle et ne se dessine pas, il garde son son), 0x20F
# TOTrapChainSawDamage (CCA ; ext184_saw_create, modèle de la scie 0x210 de la CCA, ext163).
KEEP_314 = [0x00DE, 0x020F]
SKIP_314 = {0x0225: "TOMekaFish00, poisson mécanique (décor, classe du GC seulement)",
            0x0226: "TOMekaFish01, poisson mécanique (décor, classe du GC seulement)"}
KEEP = KEEP_313 + KEEP_314
GC = None                                                 # dossier des fichiers du GC (configure) : départs du jeu libre


def tower_rules():
    """Tour (étage 0x11, q494) : règles des quêtes de la Tour (zone184.rules) ; téléporteurs selon leur param4, comme au jeu
    libre (zone190.warp_rule) ; sphères 0x15, capsules et terminaux comme en jungle (règles de zone217.Rules, en cours)."""
    warp, boss = zone190.warp_rule(TOWER[0])
    quest = {t: zone152.OBJECTS[t] for t in (zone217.CAPSULE, zone217.COMPUTER, zone216.QUEST_COL) if t in zone152.OBJECTS}
    return {**zone184.rules(), **quest, zone216.QUEST_COL_A: (zone216.QUEST_COL_A, "keep"), 0x0201: (0x0002, warp),
            0x0019: (0x0002, boss)}


@contextlib.contextmanager
def patched():
    """Le temps d'une quête : cartes 27 (Côte de nuit) et 17 (Tour), étages du GC tels quels (pas de renvoi 0x10 -> 15),
    clés TOKeyCave01 gardées à l'étage de règles 9 (comme q201) ; téléporteurs vers la Tour (étage 0x11) admis."""
    old_maps, old_floor, old_rules, old_ready = dict(zone217.MAPS), zone217.gc_floor, zone190.rules, zone190.READY
    old_cls, old_skip = zone217.Rules, dict(zone217.SKIPPED)

    class Rules313(old_cls):
        """Règles de zone217.Rules, plus KEEP (Temple, Vaisseau, jungle) et le terminal au Temple et au Vaisseau."""
        def __enter__(self):
            super().__enter__()
            self.r313 = [(m, m.RULES) for m in (zone175, zone182)]
            for m in (zone175, zone182):
                m.RULES = {**m.RULES, **{t: (t, "keep") for t in KEEP},
                           zone217.COMPUTER: (zone217.COMPUTER, zone217.computer_rule(self.labels))}
            self.o313 = {t: zone152.OBJECTS.get(t) for t in KEEP}
            zone152.OBJECTS.update({t: (t, "keep") for t in KEEP})
            return self

        def __exit__(self, *a):
            for m, r in self.r313:
                m.RULES = r
            for t, v in self.o313.items():
                if v is None:
                    zone152.OBJECTS.pop(t, None)
                else:
                    zone152.OBJECTS[t] = v
            return super().__exit__(*a)
    zone217.Rules = Rules313
    zone217.SKIPPED.update({**SKIP_313, **SKIP_314})
    zone190.READY = old_ready | {TOWER[0]}
    zone217.MAPS[zone249.VARIANT] = zone249.MAP[1]
    zone217.MAPS[TOWER[0]] = TOWER[1]
    zone217.gc_floor = lambda floor: floor
    zone190.rules = lambda floor: ({**old_rules(floor), zone249.KEY: (zone249.KEY, "keep")} if floor == zone249.RULE
                                   else tower_rules() if floor == TOWER[0] else old_rules(floor))
    try:
        yield
    finally:
        zone217.Rules = old_cls
        zone217.SKIPPED.clear()
        zone217.SKIPPED.update(old_skip)
        zone217.gc_floor = old_floor
        zone190.rules = old_rules
        zone190.READY = old_ready
        zone217.MAPS.clear()
        zone217.MAPS.update(old_maps)


def script(n, fmts, say):
    folder, _nm, want = LIST[n]
    q, blocks = zone216.source(n, QUESTS / folder)
    with patched():
        t, floors = zone217.script(n, q, fmts, say)
    if floors != want:
        raise SystemExit(f"q{n} : étages {floors}, attendus {want}")
    return q, blocks, t, floors


def free_starts(var, S):
    """Départs (TObjPlayerSet, genre 0) du premier jeu de placements du jeu libre de la variante (même carte)."""
    where = {v0 + m: f for f, (v0, maps) in {**zone190.MAPS, **zone219.zone199.FLOORS}.items() for m in range(len(maps))}
    if var not in where:
        raise SystemExit(f"variante {var} : aucun jeu libre où prendre un départ")
    f, m = where[var], var - {**zone190.MAPS, **zone219.zone199.FLOORS}[where[var]][0]
    name = zone190.gc_table((pathlib.Path(GC) / zone190.GC_TABLE).read_bytes())[f][m][0][0]
    o = S[name + "o.dat"]
    out = [o[i:i + 0x44] for i in range(0, len(o) - 0x43, 0x44)
           if struct.unpack_from("<H", o, i)[0] == 0 and struct.unpack_from("<i", o, i + 0x34)[0] == 0]
    if not out:
        raise SystemExit(f"{name} : aucun départ")
    return name, out


def with_starts(n, blocks, floors, S, say):
    """Étages sans départ (q494 : le script place le joueur, set_player_start_position) : départs du jeu libre de la même
    carte ajoutés, pour la chaîne (zone190.convert) et en secours si le script n'a rien posé."""
    out = dict(blocks)
    for f, var in sorted(floors.items()):
        o = blocks.get((1, f))
        if not f or o is None:
            continue
        if any(struct.unpack_from("<H", o, i)[0] == 0 and struct.unpack_from("<i", o, i + 0x34)[0] == 0
               for i in range(0, len(o) - 0x43, 0x44)):
            continue
        name, recs = free_starts(var, S)
        out[(1, f)] = o + b"".join(recs)
        say(f"q{n} étage {f} : aucun départ ; {len(recs)} départs du jeu libre ({name}) ajoutés")
    return out


def quest(n, rom, mapdir, say, S=None):
    """{chemin: octets} d'une quête (.dat, .bin des 5 langues) ; Quest GC."""
    _f, nm, _w = LIST[n]
    q, blocks, t, floors = script(n, zone144.op_formats(rom), say)
    kept = {f: v for f, v in floors.items() if not f or (1, f) in blocks}
    if kept != floors:                                   # q494 désigne l'étage 16 sans y rien placer : sans bloc au .dat
        say(f"q{n} : étages désignés sans placements, laissés hors du .dat : {sorted(set(floors) - set(kept))}")
    if S is not None:
        blocks = with_starts(n, blocks, kept, S, say)
    with patched():
        dat = zone217.quest_dat(n, blocks, kept, mapdir, t.labels, say)
    title, short, long_ = zone216.dc_texts(q)
    hq = quest216.Quest.__new__(quest216.Quest)
    hq.title, hq.short, hq.long, hq.number = title, short, long_, q.number
    add = {f"/PSO/{nm.upper()}_J.DAT": dat}
    for i, lang in enumerate(zone144.LANGS):
        add[f"/PSO/QUEST/{nm.upper()}_{lang}.BIN"] = quest216.dc_bin(bytes(t.code), t.labels, i, hq)
    say(f"q{n} « {q.title} » : .dat {len(dat)} octets, .bin {len(add[f'/PSO/QUEST/{nm.upper()}_E.BIN'])} octets")
    return add, q


def menu(rep, done, say):
    """Entrées dans les cinq QtOffTitleList, après q201, dans l'ordre ; toujours visibles."""
    old, out, ranks = zone154.QUEST, {}, []
    try:
        for p, b in rep.items():
            if "QTOFFTITLELIST" not in p:
                continue
            prev = LAST
            for n, q in done:
                zone154.QUEST = zone217.After(prev)
                title, short, long_ = zone216.dc_texts(q)
                b, k = zone167.append_menu(b, zone144.Quest(name=LIST[n][1], title=title, short=short, long=long_))
                ranks.append(k)
                prev = LIST[n][1]
            out[p] = b
    finally:
        zone154.QUEST = old
    if len(out) != len(zone144.LANGS):
        raise SystemExit(f"menus trouvés : {sorted(out)}")
    say(f"menu de la guilde : {', '.join(LIST[n][1] for n, _q in done)} aux rangs {min(ranks)} à {max(ranks)}, après {LAST}")
    return out


def quest_files(base):
    def run(S, iso, rom, mapdir, say):
        add, rep = base(S, iso, rom, mapdir, say)
        done = []
        for n in ORDER:
            more, q = quest(n, rom, mapdir, say, S)
            if set(more) & (set(add) | set(iso.files)):
                raise SystemExit(f"q{n} : fichier déjà présent")
            add.update(more)
            done.append((n, q))
        more = {**npc313.files(iso, say), **npc448.files(iso, say)}
        if set(more) & set(add):
            raise SystemExit("modèle du Rappy ou des pâtissières : fichier déjà présent")
        add.update(more)
        rep.update(menu({p: rep[p] for p in rep if "QTOFFTITLELIST" in p}, done, say))
        return add, rep
    return run


def check_files(iso, rom, say):
    """Relu dans l'image : 5 langues identiques (hors octet de langue), script conforme et égal à la traduction, menu."""
    fmts, ok = zone144.op_formats(rom), True
    for n in ORDER:
        _f, nm, _w = LIST[n]
        be = iso.read_file(f"PSO/QUEST/{nm.upper()}_E.BIN")
        langs = all((lambda b: b[:0x10] + b[0x11:] == be[:0x10] + be[0x11:] and b[0x10] == i)(
            iso.read_file(f"PSO/QUEST/{nm.upper()}_{lang}.BIN")) for i, lang in enumerate(zone144.LANGS))
        dq = quest216.Quest(be)
        _q, _b, t, floors = script(n, fmts, lambda s: None)
        k = quest216.check(dq.code, dq.labels, fmts, t.data)
        same = bytes(t.code) + bytes(-len(t.code) % 4) == dq.code and t.labels == dq.labels
        blk = {(a, f) for a, f, _d in zone144.parse_dat(iso.read_file(f"{zone154.OURS or '/PSO'}/{nm.upper()}_J.DAT"))}
        _q, blocks = zone216.source(n, QUESTS / LIST[n][0])
        dgood = {f for _a, f in blk} == {f for f in floors if not f or (1, f) in blocks}
        say(f"  {nm} : 5 langues {'oui' if langs else 'NON'} ; {k} instructions, identique à la traduction "
            f"{'oui' if same else 'NON'} ; étages du .dat {sorted({f for _a, f in blk})} {'oui' if dgood else 'NON'}")
        ok &= langs and same and dgood
    rel = iso.read_file("PSO/QTOFFTITLELIST_E.REL")
    names = [rel[i * 0x1D8 + 0x1C0:i * 0x1D8 + 0x1D0].split(b"\0")[0].decode() for i in range(len(rel) // 0x1D8)]
    want = [LAST] + [LIST[n][1] for n in ORDER]
    k = names.index(LAST) if LAST in names else -1
    mgood = k >= 0 and names[k:k + len(want)] == want and len(names) <= 64
    say(f"  menu : {len(names)} entrées ; {', '.join(want[1:])} après {LAST} : {'oui' if mgood else 'NON'}")
    return ok and mgood


def check_quest(base):
    def run(iso, rom, S, say):
        ok = base(iso, rom, S, say)
        return ok & check_files(iso, rom, say)
    return run


def configure(work, gc=None):
    global GC
    GC = gc
    zone154.INCLUDES.append(EXT)
    npc313.configure(zone154, work)                       # phase 313 : Rappy PNJ (0x45)
    npc448.configure(zone154, work)                       # phase 448 : pâtissières (0xFD)
    for k, v in NPCS.items():
        zone216.NPC_TYPES.setdefault(k, v)
    if gc:
        zone154.QUEST_FILES = quest_files(zone154.QUEST_FILES)
        zone154.QUEST_CHECK = check_quest(zone154.QUEST_CHECK)
