#!/usr/bin/env python3
"""Phase 249 (docs/dc/364-cote-de-nuit.md) : la Côte de nuit (variante 27 de la zone 0x12) et la quête q201 « Dream Messenger ».

  python3 -I tools/dc/zone249.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]

Reprend tools/dc/image260.py (toute l'image), puis :
- carte map_jungle06_00 (Côte de nuit du GC : rendu, collisions et radar de la Côte, ciel propre ; doc 359 §3) en variante 27,
  lumière de la zone GC 0x22 ; init de zone : celle de la Côte (ext/zone167, variante 5), nom « Seaside at Night » ;
- ext/quest248 (opcodes neufs F8BD..F8C4, phase 248) ;
- q201, traduite par tools/dc/quest216.py (phase 248), placements par la chaîne des quêtes du Labo (tools/dc/zone217.py) :
  étage 0 = Labo, étage 0x10 = Côte de nuit, règles de l'étage 9 du jeu libre (la Côte) ; menu de la guilde : après la
  dernière quête du Labo, toujours visible.
q201 vient des quêtes de newserv (events, copie locale) : accord de l'utilisateur du 2026-12-21 pour les 7 quêtes de la
Côte de nuit, usage local seulement ; aucun fichier de quête dans le dépôt.
"""
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


image260 = _load("image260")
zone219 = _load("zone219")
zone217, zone154, zone161 = zone219.zone217, image260.zone154, image260.zone161
zone216, quest216, zone144, zone167 = zone217.zone216, zone217.quest216, zone217.zone144, zone217.zone216.zone167
zone190 = zone216.zone190
npc280 = _load("npc280")
tec281 = _load("tec281")                         # phase 281 : puissance des techniques du GC (--equilibrage gc)
set283 = _load("set283")                         # phase 283 : placements hors ligne de l'épisode 1 du GC (--equilibrage gc)
carte299 = _load("carte299")                     # phase 299 : carte en grand et curseur de verrouillage au style GC

NUMBER = 201
SETS = zone216.SETS.parent / "events"
MAP = ("map_jungle06", "map_jungle06_00")
VARIANT, LIGHT = 27, 0x22                                 # variante DC ; zone GC de la lumière
FLOOR, RULE = 0x10, 9                                     # étage de la quête ; étage du jeu libre dont on prend les règles (Côte)
EXT = EP2 / "ext" / "quest248" / "ext.json"
SEABED, SEABED_VARIANT, SEABED_LIGHT, SEABED_RULE = ("map_seabed01", "map_seabed01_02"), 28, 0x1C, 10   # phase 339 : quêtes seulement (q224)
LOWER, LOWER_VARIANT, LOWER_LIGHT, LOWER_RULE = ("map_seabed02", "map_seabed02_02"), 29, 0x1D, 11       # phase 381 : quêtes seulement (q497 à q500)
CCA_VARIANT, CCA_RULE = 3, 5                             # q500 : le CCA aux étages 3, 4 et 5 ; partout ailleurs il est à l'étage 5
KEY = 0x00C0                                              # TOKeyCave01 (table GC de la zone 0x22, analysis/gc-tables-creation.tsv) ;
                                                          # classe DC de la zone 0x12, modèle dans GSL_VERSUS02 (base des jungles), comme la 199
NPC_ENEMY = 0x0033                                        # TObjNpcEnemy : deux PNJ de la Côte de nuit, parlants (phase 280)
BOY = (0x09, 30)                                          # PNJ GC 0x09 MaleChild, salle 30 : le garçon de la quête (talk 101) ;
                                                          # type de l'épisode 1, même code au DC (doc 314a)


def name(n=NUMBER):
    return f"event{n}"


def rule_floor(old):
    return lambda floor, var: {VARIANT: RULE, SEABED_VARIANT: SEABED_RULE, LOWER_VARIANT: LOWER_RULE, CCA_VARIANT: CCA_RULE}.get(var) or old(floor, var)


def quest(rom, mapdir, say):
    """{chemin: octets} de q201 (.dat, .bin des 5 langues) ; Quest GC."""
    q, blocks = zone216.source(NUMBER, SETS)
    fmts = zone144.op_formats(rom)
    old_maps, old_floor = dict(zone217.MAPS), zone217.gc_floor
    zone217.MAPS[VARIANT] = MAP[1]
    zone217.gc_floor = lambda floor: floor              # étage GC 16 = étage DC 0x10 ; le renvoi 0x10 -> 15 est celui du Gol Dragon
    old_rules = zone190.rules
    zone190.rules = lambda floor: ({**old_rules(floor), KEY: (KEY, "keep")} if floor == RULE else old_rules(floor))
    try:
        t, floors = zone217.script(NUMBER, q, fmts, say)
        if floors != {0: 1, FLOOR: VARIANT}:
            raise SystemExit(f"q{NUMBER} : étages {floors}, attendus Labo et Côte de nuit")
        dat = zone217.quest_dat(NUMBER, blocks, floors, mapdir, t.labels, say)
    finally:
        zone217.gc_floor = old_floor
        zone190.rules = old_rules
        zone217.MAPS.clear()
        zone217.MAPS.update(old_maps)
    title, short, long_ = zone216.dc_texts(q)
    hq = quest216.Quest.__new__(quest216.Quest)
    hq.title, hq.short, hq.long, hq.number = title, short, long_, q.number
    add = {f"/PSO/{name().upper()}_J.DAT": dat}
    for i, lang in enumerate(zone144.LANGS):
        add[f"/PSO/QUEST/{name().upper()}_{lang}.BIN"] = quest216.dc_bin(bytes(t.code), t.labels, i, hq)
    say(f"q{NUMBER} « {q.title} » : .dat {len(dat)} octets, .bin {len(add[f'/PSO/QUEST/{name().upper()}_E.BIN'])} octets")
    return add, q


def menu(rep, q, say):
    """Entrée de q201 dans les cinq QtOffTitleList, après la dernière quête du Labo ; toujours visible."""
    old, out = zone154.QUEST, {}
    try:
        for p, b in rep.items():
            if "QTOFFTITLELIST" not in p:
                continue
            zone154.QUEST = zone217.After(zone217.name(zone217.QUESTS[-1]))
            title, short, long_ = zone216.dc_texts(q)
            b, k = zone167.append_menu(b, zone144.Quest(name=name(), title=title, short=short, long=long_))
            out[p] = b
    finally:
        zone154.QUEST = old
    if len(out) != len(zone144.LANGS):
        raise SystemExit(f"menus trouvés : {sorted(out)}")
    say(f"menu de la guilde : q{NUMBER} au rang {k}, après {zone217.name(zone217.QUESTS[-1])}")
    return out


def quest_files(base):
    def run(S, iso, rom, mapdir, say):
        add, rep = base(S, iso, rom, mapdir, say)
        more, q = quest(rom, mapdir, say)
        if set(more) & (set(add) | set(iso.files)):
            raise SystemExit(f"q{NUMBER} : fichier déjà présent")
        add.update(more)
        rep.update(menu(rep, q, say))
        return add, rep
    return run


def configure(work, gc=None):
    image260.configure(work, gc)
    zone154.EXTRA_MAPS = zone154.EXTRA_MAPS + [MAP]
    zone154.LIGHT_ZONES = zone154.LIGHT_ZONES + [LIGHT]
    if len(zone154.LIGHT_ZONES) != VARIANT + 1:
        raise SystemExit(f"variante {VARIANT} attendue, {len(zone154.LIGHT_ZONES)} lumières")
    zone154.EXTRA_MAPS = zone154.EXTRA_MAPS + [SEABED]           # phase 339 (docs/dc/499-seabed-02.md)
    zone154.LIGHT_ZONES = zone154.LIGHT_ZONES + [SEABED_LIGHT]
    zone154.STILL_SKY.add(SEABED[1])                             # comme map_seabed01_00 et _01 (phase 199)
    zone154.EXTRA_MAPS = zone154.EXTRA_MAPS + [LOWER]            # phase 381 (docs/dc/608-seabed-bas-02.md)
    zone154.LIGHT_ZONES = zone154.LIGHT_ZONES + [LOWER_LIGHT]
    zone154.STILL_SKY.add(LOWER[1])                              # comme map_seabed02_00 et _01
    zone217.MAPS[LOWER_VARIANT] = LOWER[1]                       # quêtes servies (quest452)
    zone154.INCLUDES.append(EXT)
    npc280.configure(zone154, work)
    zone217.RULE_FLOOR = rule_floor(zone217.RULE_FLOOR)
    zone216.NPC_TYPES.setdefault(BOY, 0x09)
    if gc:
        zone154.QUEST_FILES = quest_files(zone154.QUEST_FILES)
        tec281.configure(work, gc, zone154)
        set283.configure(gc, zone154)
        carte299.configure(work, gc, zone154)       # en dernier : toutes les variantes de la zone 0x12 sont connues
    sys.modules.setdefault("zone249", sys.modules[__name__])
    _load("quest320").configure(work, gc)                 # phase 313 : q216, q239, q494 après q201 (doc 433)
    _load("quest323").configure(work, gc)                 # phase 323 : q222 après celles de quest320 (doc 443)
    _load("quest416").configure()                         # phase 416 : compteurs de quête ; la quête servie n'est pas dans l'image (doc 516)
    _load("quest341").configure(work, gc)                 # phase 341 : quêtes 15, 16, 19 et 22 de l'épisode 1 (doc 540)
    if gc:
        _load("ecrans422").configure(gc, zone154)           # phase 422 : images des écrans de titre, de menus et de création (doc 532)
        _load("episode466").configure(work, gc)               # phase 466 : textes GC du choix de l'épisode, cinq langues (doc 610)
        _load("quest328").configure(gc)                       # phase 328 : recettes de Montague, quêtes 20 et 21 (doc 447)
        _load("zone307").configure(work, gc, zone154)     # phase 307 : décors d.dat des cartes de l'épisode 2 (doc 427)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone249-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
