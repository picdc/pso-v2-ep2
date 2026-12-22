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
quest216, zone167, zone190 = zone249.quest216, zone249.zone167, zone249.zone190
npc313 = _load("npc313")
zone184, zone152, zone175, zone182 = zone217.zone184, zone217.zone152, zone217.zone175, zone217.zone182

QUESTS = zone216.SETS.parent
EXT = EP2 / "ext" / "quest320" / "ext.json"
TOWER = (17, zone184.MAP)                                 # variante de la Tour (phase 184)
# numéro -> (dossier newserv, nom DC, {étage DC: variante} attendus)
LIST = {216: ("events", "event216", {0: 1, 9: 5, 16: 27}),
        239: ("events", "event239", {0: 1, 5: 0, 6: 0, 7: 0, 8: 0, 16: 27}),
        494: ("vr", "vr494", {0: 1, 2: 11, 3: 14, 5: 3, 6: 2, 7: 4, 8: 0, 9: 5, 10: 19, 16: 27, 17: 17})}
ORDER = [216, 239]                                        # phase 313 : q494 hors de l'image (doc 433 §4 : départs, objets, Tour)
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


@contextlib.contextmanager
def patched():
    """Le temps d'une quête : cartes 27 (Côte de nuit) et 17 (Tour), étages du GC tels quels (pas de renvoi 0x10 -> 15),
    clés TOKeyCave01 gardées à l'étage de règles 9 (comme q201)."""
    old_maps, old_floor, old_rules = dict(zone217.MAPS), zone217.gc_floor, zone190.rules
    old_cls, old_skip = zone217.Rules, dict(zone217.SKIPPED)

    class Rules313(old_cls):
        """Règles de zone217.Rules, plus KEEP_313 (Temple, Vaisseau, jungle) et le terminal au Temple et au Vaisseau."""
        def __enter__(self):
            super().__enter__()
            self.r313 = [(m, m.RULES) for m in (zone175, zone182)]
            for m in (zone175, zone182):
                m.RULES = {**m.RULES, **{t: (t, "keep") for t in KEEP_313},
                           zone217.COMPUTER: (zone217.COMPUTER, zone217.computer_rule(self.labels))}
            self.o313 = {t: zone152.OBJECTS.get(t) for t in KEEP_313}
            zone152.OBJECTS.update({t: (t, "keep") for t in KEEP_313})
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
    zone217.SKIPPED.update(SKIP_313)
    zone217.MAPS[zone249.VARIANT] = zone249.MAP[1]
    zone217.MAPS[TOWER[0]] = TOWER[1]
    zone217.gc_floor = lambda floor: floor
    zone190.rules = lambda floor: ({**old_rules(floor), zone249.KEY: (zone249.KEY, "keep")} if floor == zone249.RULE
                                   else old_rules(floor))
    try:
        yield
    finally:
        zone217.Rules = old_cls
        zone217.SKIPPED.clear()
        zone217.SKIPPED.update(old_skip)
        zone217.gc_floor = old_floor
        zone190.rules = old_rules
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


def quest(n, rom, mapdir, say):
    """{chemin: octets} d'une quête (.dat, .bin des 5 langues) ; Quest GC."""
    _f, nm, _w = LIST[n]
    q, blocks, t, floors = script(n, zone144.op_formats(rom), say)
    kept = {f: v for f, v in floors.items() if not f or (1, f) in blocks}
    if kept != floors:                                   # q494 désigne l'étage 16 sans y rien placer : sans bloc au .dat
        say(f"q{n} : étages désignés sans placements, laissés hors du .dat : {sorted(set(floors) - set(kept))}")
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
            more, q = quest(n, rom, mapdir, say)
            if set(more) & (set(add) | set(iso.files)):
                raise SystemExit(f"q{n} : fichier déjà présent")
            add.update(more)
            done.append((n, q))
        more = npc313.files(iso, say)
        if set(more) & set(add):
            raise SystemExit("modèle du Rappy : fichier déjà présent")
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
    zone154.INCLUDES.append(EXT)
    npc313.configure(zone154, work)                       # phase 313 : Rappy PNJ (0x45)
    for k, v in NPCS.items():
        zone216.NPC_TYPES.setdefault(k, v)
    if gc:
        zone154.QUEST_FILES = quest_files(zone154.QUEST_FILES)
        zone154.QUEST_CHECK = check_quest(zone154.QUEST_CHECK)
