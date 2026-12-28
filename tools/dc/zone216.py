#!/usr/bin/env python3
"""Phase 216 (docs/dc/334-quetes-labo-1.md) : la première quête du Labo, 5-1 « Test/VR Temple 1 », traduite du GC.

  python3 -I tools/dc/zone216.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]

Reprend tools/dc/zone233.py (chaîne 233 → 231 → 215 → 230). Source : q421-gc-e.bin et q421-gc.dat de la copie locale de newserv
(decomp/tools/external/pso-solo-enhancement/newserv/system/quests/government-console-ep2/, données non fiables, hors dépôt ;
accord de l'utilisateur du 2026-12-21). Les fichiers construits ne vont que dans l'image.

- Script : tools/dc/quest216.py (pile du GC -> arguments en ligne du DC ; opcodes remplacés ; opcode neuf F8BC).
- Placements : étage 0 = Labo (objets de la phase 194 ; PNJ de quête parlants : talk 100..999 et étiquette gardés, les
  autres muets ; Elly en 0x07), étage 1 = Temple Alpha (règles du jeu libre, zone190.zone_set ; TObjQuestColALock2 0x2B8
  -> 0x0015 TObjQuestColA, ajouté à la table d'objets de la zone 0x12 ; capsules 0x229 retirées comme en jeu libre).
- Menu hors ligne : une entrée « labo421 » après celle de la Tour (zone184), drapeaux -1/-1 (toujours visible).
- ext/zone216 : opcode F8BC, garde des drapeaux 0x42..0x63 (début, fin, sauvegarde de la fiche).
- Début et fin de quête : HOOK232 = None (défaut) choisit selon la copie de travail de zone190.cpp. Avec la phase 232
  (ext190_quest_hook, ext190_prompt_name_hook, nuls par défaut) : la copie les initialise sur nos fonctions, posés dès le
  chargement de l'extension (résidente, jamais libérée ; aucun mot de plus). Sans elle (HOOK232 = False) : les deux mots
  8C0E82BC et 8C0E846C de la copie du manifeste de ext/zone190 visent ext/zone216/relais216.cpp (pas de noms Ep2 au
  téléporteur en quête).
"""
import importlib.util
import json
import pathlib
import re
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


zone233 = _load("zone233")
zone215 = zone233.zone231.zone215
quest216 = _load("quest216")
zone199 = zone215.zone199
zone154, zone161, zone167, zone184, zone190 = zone215.zone154, zone215.zone161, zone215.zone167, zone215.zone184, zone215.zone190
zone175, zone152, zone144 = zone215.zone175, zone199.zone152, zone199.zone152.zone144
zone194 = _load("zone194")
regles250 = _load("regles250")
equilibrage = _load("equilibrage")
sections460 = _load("sections460")
equilibrage271 = _load("equilibrage271")
srank275 = _load("srank275")

EXT = EP2 / "ext" / "zone216"
HOOK232 = None                           # phase 232 (ext190_quest_hook) : None = selon la copie de zone190.cpp
SETS = zone154.ROOT / "tools" / "external" / "pso-solo-enhancement" / "newserv" / "system" / "quests" / "government-console-ep2"
NUMBER, NAME = 421, "labo421"            # nom de fichier au DC (QUEST/LABO421_<l>.BIN, LABO421_J.DAT)
FLOORS = {0: None, 1: ("map_ruins01_00", 9)}             # étage -> (carte, variante DC) ; 0 : le Labo (phase 194)
QUEST_COL_A, ALOCK2 = 0x0015, 0x02B8
QUEST_COL, QUEST_COL_CREATE = 0x0012, 0x8C034098           # TObjQuestCol (même table), phase 381 : q500 ; mêmes rayon et étiquette au GC
QUEST_COL_A_CREATE = 0x8C0340DC                          # TObjQuestColA_create (table d'objets de la ville, 8C2F4530)
QUEST_DROPPED = [0x0018]                                 # TObjFogCollisionSwitch : brouillard, pas dans la zone 0x12
ELLY = (0xF8, 42)
NPC_TYPES = {**zone194.NPCS, ELLY: 0x07}                 # Elly : FemaleTall (0x06 est une vieille femme ; tous parlent)
TALK = range(100, 1000)                                  # talk_mode : script de la quête (8C120DA0 update_talk)
JOINABLE = "\n\n* Job can be joined\n  while in progress."   # mention du jeu en ligne, retirée hors ligne


# ---------------------------------------------------------------------------------------------
# Source
# ---------------------------------------------------------------------------------------------

def source(number=NUMBER, sets=None):
    """(Quest, {(genre, étage): octets}) de la quête GC (fichiers lus comme données, PRS)."""
    d = pathlib.Path(sets or SETS)
    b, t = d / f"q{number}-gc-e.bin", d / f"q{number}-gc.dat"
    if not b.exists() or not t.exists():
        raise SystemExit(f"{d} : q{number} absente (copie locale de newserv)")
    q = quest216.gc_quest(b.read_bytes())
    raw = zone184.unprs(t.read_bytes())
    blocks = {}
    for kind, floor, data in zone144.parse_dat(raw):
        if (kind, floor) in blocks or kind not in (1, 2, 3):
            raise SystemExit(f"q{number}.dat : bloc ({kind}, {floor}) inattendu")
        blocks[(kind, floor)] = data
    return q, blocks


def dc_texts(q):
    """Titre, résumé, texte du menu et de l'en-tête : ceux du GC, sans la mention du jeu en ligne."""
    return q.title, q.short.replace(JOINABLE, ""), q.long


# ---------------------------------------------------------------------------------------------
# Placements
# ---------------------------------------------------------------------------------------------

def labo_npcs(e):
    """PNJ du Labo : types de la phase 194 ; ceux de la quête (talk 100..999) gardent talk et étiquette (floats +0x38,
    +0x3C), les autres sont muets (ils viseraient le script de zone, absent)."""
    out, talk = [], []
    for i in range(0, len(e) - 0x47, 0x48):
        x = bytearray(e[i:i + 0x48])
        t, room = struct.unpack_from("<H", x)[0], struct.unpack_from("<H", x, 0xC)[0]
        if (t, room) not in NPC_TYPES:
            raise SystemExit(f"PNJ du Labo {t:#x} (salle {room}) sans équivalent")
        mode, label = struct.unpack_from("<2f", x, 0x38)
        struct.pack_into("<HHHHHH", x, 0, NPC_TYPES[(t, room)], 0, 0, 0, 0, 0)
        if int(mode) in TALK and label > 0:
            talk.append((t, int(mode), int(label)))
        else:
            struct.pack_into("<II", x, 0x38, 0, 0)
        struct.pack_into("<I", x, 0x44, 0)
        out.append(bytes(x))
    return out, talk


def npc_talk(e):
    """[(type, salle, talk, étiquette)] des PNJ dont talk ou étiquette n'est pas nul."""
    out = []
    for i in range(0, len(e) - 0x47, 0x48):
        t, room = struct.unpack_from("<H", e, i)[0], struct.unpack_from("<H", e, i + 0xC)[0]
        m, lab = struct.unpack_from("<2f", e, i + 0x38)
        if m or lab:
            out.append((t, room, m, lab))
    return out


def retype(o):
    """Objets de l'étage : 0x2B8 (TObjQuestColALock2, sans type au DC) -> 0x15 TObjQuestColA (rayon p1, étiquette p4)."""
    b, n = bytearray(o), 0
    for i in range(0, len(o) - 0x43, 0x44):
        if struct.unpack_from("<H", b, i)[0] == ALOCK2:
            struct.pack_into("<H", b, i, QUEST_COL_A)
            n += 1
    return bytes(b), n


def field(blocks, floor, mapdir, say):
    """(objets, ennemis, événements) d'un étage de terrain, par les règles du jeu libre (zone190.zone_set, enrobée)."""
    mp, _var = FLOORS[floor]
    o, n = retype(blocks[(1, floor)])
    name = f"q{NUMBER}_{floor}"
    S = {name + "o.dat": o, name + "e.dat": blocks[(2, floor)], name + ".evt": blocks.get((3, floor), bytes(16))}
    kept, dropped = zone175.KEPT, zone175.DROPPED
    zone175.KEPT, zone175.DROPPED = kept + [QUEST_COL_A], dropped + QUEST_DROPPED
    try:
        objs, enes, evt = zone190.zone_set(S, mapdir, floor, mp, name, name, say)
    finally:
        zone175.KEPT, zone175.DROPPED = kept, dropped
    fog = sum(struct.unpack_from("<H", o, i)[0] in QUEST_DROPPED for i in range(0, len(o) - 0x43, 0x44))
    if fog:
        say(f"q{NUMBER} étage {floor} : {fog} TObjFogCollisionSwitch (0x18) retirés (brouillard ; absent de la table de "
            f"la zone 0x12)")
    cols = [x for x in objs if struct.unpack_from("<H", x)[0] == QUEST_COL_A]
    if len(cols) != n:
        raise SystemExit(f"étage {floor} : {n} TObjQuestColALock2, {len(cols)} TObjQuestColA gardés")
    return objs, enes, evt


def quest_dat(blocks, mapdir, say):
    """.dat DC : Labo (étage 0) puis Temple Alpha (étage 1) ; blocs d'autres étages laissés (non désignés par le script)."""
    objs, cnt = zone194.labo_objects(blocks[(1, 0)])
    npcs, talk = labo_npcs(blocks[(2, 0)])
    say(f"q{NUMBER} étage 0 (Labo) : {sum(cnt.values())} objets GC -> {len(objs)}, {len(npcs)} PNJ dont parlants "
        + ", ".join(f"{t:#x} talk {m} étiquette {lab}" for t, m, lab in talk))
    dat = zone144.dat_block(1, 0, b"".join(objs)) + zone144.dat_block(2, 0, b"".join(npcs))
    for floor in sorted(f for f in FLOORS if f):
        o, e, evt = field(blocks, floor, mapdir, say)
        dat += zone144.dat_block(1, floor, b"".join(o)) + zone144.dat_block(2, floor, b"".join(e))
        dat += zone144.dat_block(3, floor, evt)
    left = sorted({f for _k, f in blocks} - set(FLOORS))
    if left:
        say(f"q{NUMBER} : blocs d'étages {left} laissés (aucun map_designate_ex)")
    return dat + bytes(16), talk


# ---------------------------------------------------------------------------------------------
# Script, fichiers, menu
# ---------------------------------------------------------------------------------------------

def script(q, rom, say):
    fmts = zone144.op_formats(rom)
    t = quest216.translate(q, fmts, quest216.end_flag(NUMBER))
    n = quest216.check(bytes(t.code), t.labels, fmts)
    floors = sorted({a[0] for a in designated(t, fmts)})
    if floors != sorted(FLOORS):
        raise SystemExit(f"q{NUMBER} : étages désignés {floors}, attendu {sorted(FLOORS)}")
    say(f"q{NUMBER} « {q.title} » : script GC {len(q.code)} octets -> DC {len(t.code)} octets, {n} instructions, "
        f"{sum(o != 0xFFFFFFFF for o in t.labels)} étiquettes")
    quest216.say_report(t, say)
    return t


def designated(t, fmts):
    """[(étage, zone, variante)] des map_designate_ex du script DC (registres posés juste avant)."""
    full = dict(fmts)
    for op, (_n, f, _h, _d) in quest216.NEW_OPS.items():           # F8BC (216), F8BD..F8C4 (248)
        full.setdefault(quest216.dc_index(op), (f, None))
    regs, out = {}, []
    for _at, op, args in quest216.disasm(bytes(t.code), t.labels, full, getattr(t, "data", ())):
        if op == 0x09:
            regs[args[0]] = args[1]
        elif op == 0xF80D:
            out.append((regs[args[0]], regs[args[0] + 1], regs[args[0] + 3]))
    return out


def files(q, t, dat):
    title, short, long_ = dc_texts(q)
    hq = quest216.Quest.__new__(quest216.Quest)
    hq.title, hq.short, hq.long, hq.number = title, short, long_, q.number
    add = {f"/PSO/{NAME.upper()}_J.DAT": dat}
    for i, l in enumerate(zone144.LANGS):                # cinq langues : copies de l'anglais, octet de langue propre
        add[f"/PSO/QUEST/{NAME.upper()}_{l}.BIN"] = quest216.dc_bin(bytes(t.code), t.labels, i, hq)
    return add


def menu_entry(q):
    title, short, long_ = dc_texts(q)
    return zone144.Quest(name=NAME, title=title, short=short, long=long_)


def menu(rep, q, say):
    """QtOffTitleList des 5 langues : une entrée après la Tour (zone184), toujours visible."""
    old = zone154.QUEST
    zone154.QUEST = zone184.QUEST
    try:
        out = {p: zone167.append_menu(b, menu_entry(q)) for p, b in rep.items() if "QTOFFTITLELIST" in p}
    finally:
        zone154.QUEST = old
    if len(out) != len(zone144.LANGS):
        raise SystemExit(f"menus trouvés : {sorted(out)}")
    say(f"menu de la guilde : {NAME} au rang {sorted({k for _b, k in out.values()})}, drapeaux -1/-1")
    return {p: b for p, (b, _k) in out.items()}


def quest_files(base):
    def run(S, iso, rom, mapdir, say):
        add, rep = base(S, iso, rom, mapdir, say)
        q, blocks = source()
        t = script(q, rom, say)
        dat, _talk = quest_dat(blocks, mapdir, say)
        more = files(q, t, dat)
        if set(more) & (set(add) | set(iso.files)):
            raise SystemExit("quête du Labo : fichier déjà présent")
        add.update(more)
        rep.update(menu(rep, q, say))
        say(f"quête {NAME} : .dat {len(dat)} octets, .bin {len(more[f'/PSO/QUEST/{NAME.upper()}_E.BIN'])} octets")
        return add, rep
    return run


def check_quest(base):
    def run(iso, rom, S, say):
        ok = base(iso, rom, S, say)
        return ok & check_files(iso, rom, say)
    return run


def check_files(iso, rom, say):
    """Relu dans l'image : 5 .bin (langue seule différente), script DC conforme, .dat, PNJ parlants, menu."""
    q, blocks = source()
    fmts = zone144.op_formats(rom)
    be = iso.read_file(f"PSO/QUEST/{NAME.upper()}_E.BIN")
    ok = True
    for i, l in enumerate(zone144.LANGS):
        b = iso.read_file(f"PSO/QUEST/{NAME.upper()}_{l}.BIN")
        ok &= b[:0x10] + b[0x11:] == be[:0x10] + be[0x11:] and b[0x10] == i
    langs = ok
    dq = quest216.Quest(be)
    try:
        n = quest216.check(dq.code, dq.labels, fmts)
        good = True
    except SystemExit as e:
        n, good = 0, False
        say(f"  {e}")
    ok &= good
    t = quest216.translate(q, fmts, quest216.end_flag(NUMBER))
    same = bytes(t.code) + bytes(-len(t.code) % 4) == dq.code and t.labels == dq.labels
    ok &= same
    blk = {(k, f): d for k, f, d in zone144.parse_dat(iso.read_file(f"{zone154.OURS or '/PSO'}/{NAME.upper()}_J.DAT"))}
    want = sorted((NPC_TYPES[(t_, r)], m, lab) for t_, r, m, lab in npc_talk(blocks[(2, 0)]) if int(m) in TALK and lab > 0)
    got = sorted((t_, m, lab) for t_, _r, m, lab in npc_talk(blk[(2, 0)]))
    cols = [blk[(1, 1)][i + 0x34:i + 0x38] for i in range(0, len(blk[(1, 1)]), 0x44)
            if struct.unpack_from("<H", blk[(1, 1)], i)[0] == QUEST_COL_A]
    labels = sorted(struct.unpack("<I", c)[0] for c in cols)
    dgood = sorted(blk) == [(1, 0), (1, 1), (2, 0), (2, 1), (3, 1)] and got == want and labels == [2000]
    ok &= dgood
    rel = iso.read_file("PSO/QTOFFTITLELIST_E.REL")
    names = [rel[i * 0x1D8 + 0x1C0:i * 0x1D8 + 0x1D0].split(b"\0")[0] for i in range(len(rel) // 0x1D8)]
    k = names.index(NAME.encode()) if NAME.encode() in names else -1
    flags = struct.unpack_from("<hh", rel, k * 0x1D8 + 0x1D0) if k >= 0 else None
    mgood = k > 0 and names[k - 1] == zone184.QUEST.name.encode() and flags == (-1, -1)
    ok &= mgood
    say(f"  quête {NAME} : 5 langues {'conformes' if langs else 'NON'} ; script DC {n} instructions, opcodes et étiquettes "
        f"{'conformes' if good else 'NON'}, identique à la traduction : {'oui' if same else 'NON'} ; .dat blocs "
        f"{sorted(blk)}, PNJ parlants {len(got)} sur {len(want)}, sphère 0x15 étiquettes {labels} : {'oui' if dgood else 'NON'} ; menu rang {k} après "
        f"{names[k - 1].decode() if k > 0 else '?'} drapeaux {flags} : {'oui' if mgood else 'NON'}")
    return ok


# ---------------------------------------------------------------------------------------------
# Extension
# ---------------------------------------------------------------------------------------------

def hooks_before_232(work):
    """Avant la phase 232 : dans la copie de travail du manifeste de ext/zone190 (faite par la phase 193), les mots de début
    et de fin de quête visent nos relais (relais216.cpp), qui appellent ceux de la 190 puis la garde."""
    w = pathlib.Path(work)
    p = w / "zone190_193.json"
    man = json.loads(p.read_text(encoding="utf-8"))
    want = {"8C0E82BC": ("ext190_quest_begin", "ext216_quest_begin"), "8C0E846C": ("ext190_quest_end", "ext216_quest_end")}
    done = 0
    for h in man["hooks"]:
        if h["at"] in want and h.get("target") == want[h["at"]][0]:
            h["target"] = want[h["at"]][1]
            h["comment"] = h.get("comment", "") + " ; phase 216 : relais de la garde des drapeaux"
            done += 1
    if done != 2:
        raise SystemExit(f"{p} : mots de début et de fin de quête introuvables ({done})")
    man["sources"] = man["sources"] + [str(EXT / "relais216.cpp")]
    p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def hooks_232(work):
    """Après la phase 232 : la copie de zone190.cpp pose les deux pointeurs sur nos fonctions."""
    p = pathlib.Path(work) / "zone190_193.cpp"
    s = p.read_text(encoding="utf-8")
    subs = [(r"void \(\*ext190_quest_hook\)\(long( \w+)?\)( = 0)?;",
             "void ext216_quest_hook(long begin);\nvoid (*ext190_quest_hook)(long begin) = ext216_quest_hook;"),
            (r"const char \*\(\*ext190_prompt_name_hook\)\(long( \w+)?\)( = 0)?;",
             "const char *ext216_prompt_name(long line);\n"
             "const char *(*ext190_prompt_name_hook)(long line) = ext216_prompt_name;")]
    for a, b in subs:
        s, n = re.subn(a, b.replace("\\", "\\\\"), s, count=1)
        if n != 1:
            raise SystemExit(f"{p} : {a} introuvable (phase 232 absente ? HOOK232 = False)")
    p.write_text(s, encoding="utf-8")


def configure(work, gc=None):
    zone233.configure(work, gc)
    if any(t == QUEST_COL_A for t, _f in zone154.OBJ_CREATE):
        raise SystemExit("table d'objets de la zone 0x12 : 0x15 déjà présent")
    zone154.OBJ_CREATE = zone154.OBJ_CREATE + [(QUEST_COL_A, QUEST_COL_A_CREATE), (QUEST_COL, QUEST_COL_CREATE)]
    zone152.OBJECTS[QUEST_COL_A] = (QUEST_COL_A, "keep")
    zone152.OBJECTS[QUEST_COL] = (QUEST_COL, "keep")
    zone154.INCLUDES.append(EXT / "core.json")
    regles250.configure(work, zone154)               # phase 250 : bloc des règles GC (--regle-off N)
    equilibrage.configure(work)                      # phase 257 : --equilibrage ep|gc|gc:LISTE
    equilibrage271.configure(work, zone154)          # phases 271 à 273 : en gc seulement
    sections460.configure(work, zone154)             # phases 460 et 462 : --butin-sections classe|gc
    srank275.configure(work, zone154)                # phase 275 : groupes d'arme 0x89..0x8D (ep et gc)
    with232 = HOOK232
    if with232 is None:
        with232 = "ext190_quest_hook" in (pathlib.Path(work) / "zone190_193.cpp").read_text(encoding="utf-8")
    (hooks_232 if with232 else hooks_before_232)(work)
    print(f"phase 216 : début et fin de quête par {'les crochets de la phase 232' if with232 else 'relais216.cpp (sans la 232)'}")
    if gc:
        zone154.QUEST_FILES = quest_files(zone154.QUEST_FILES)
        zone154.QUEST_CHECK = check_quest(zone154.QUEST_CHECK)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone216-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
