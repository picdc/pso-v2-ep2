#!/usr/bin/env python3
"""Phase 341 (docs/dc/540-quetes-ep1.md) : les quatre quêtes hors ligne de l'épisode 1 que le GC a et que la Ver.2 n'avait pas.
Appelé par tools/dc/zone249.py (configure), après les quêtes de la Côte de nuit.

- Scripts : disc/extract/files/Quest/quest<N>_<langue>.bin, traduits par quest216, chaque langue à part (textes d'origine).
- Placements : quest<N>_j.dat du GC, pris à l'octet (même format, toutes les classes sont dans les tables du DC).
- Menu : les entrées 16 et 19 y sont déjà ; la 15, reprise par la phase 144, revient après la 14 ; la 22 va après la 21.
- Déblocage : ext/quest341. Rien du disque n'est dans le dépôt.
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


quest320 = _load("quest320")
zone154, zone144, zone217, zone167 = quest320.zone154, quest320.zone144, quest320.zone217, quest320.zone167
quest216 = quest320.quest216

EXT = EP2 / "ext" / "quest341" / "ext.json"
QUESTS = (15, 16, 19, 22)
AFTER = {15: "quest14", 22: "quest21"}                      # entrées ajoutées au menu -> celle qui les précède
ENTRY = 0x1D8
GC = None                                                  # dossier des fichiers du GC


def flags(n):
    """Drapeaux (visible, finie) de la quête hors ligne n, les mêmes au GC et au DC."""
    return 0x62 + 2 * n, 0x63 + 2 * n


def source(n, lang, gc=None):
    return quest216.gc_quest((pathlib.Path(gc or GC) / "Quest" / f"quest{n:02}_{lang.lower()}.bin").read_bytes())


def placements(n, gc=None):
    return (pathlib.Path(gc or GC) / f"quest{n:02}_j.dat").read_bytes()


def script(n, lang, fmts, gc=None):
    q = source(n, lang, gc)
    if q.number != n:
        raise SystemExit(f"quest{n:02}_{lang} : numéro {q.number}")
    t = quest216.translate(q, fmts)
    return q, t, quest216.check(bytes(t.code), t.labels, fmts, t.data)


def classes(dat, rom):
    """Classes d'un .dat absentes des tables de création du DC : {(genre, étage, type)}."""
    u = lambda a: struct.unpack_from("<I", rom, a - 0x8C000000)[0]          # noqa: E731
    out = set()
    for kind, root, size in ((1, 0x8C2F7920, 0x44), (2, 0x8C2FA308, 0x48)):
        tabs = [u(root + 4 * i) for i in range(18)]
        for k, f, b in zone144.parse_dat(dat):
            if k != kind:
                continue
            end = min(x for x in tabs + [root] if x > tabs[f])
            have = {struct.unpack_from("<H", rom, a - 0x8C000000)[0] for a in range(tabs[f], end, 16)}
            out |= {(k, f, t) for t in (struct.unpack_from("<H", b, i)[0] for i in range(0, len(b) - size + 1, size)) if t not in have}
    return out


def files(rom, say):
    fmts, add = zone144.op_formats(rom), {}
    for n in QUESTS:
        dat = placements(n)
        bad = classes(dat, rom)
        if bad:
            raise SystemExit(f"q{n} : classes sans équivalent {sorted(bad)}")
        add[f"/PSO/QUEST{n:02}_J.DAT"] = dat
        sizes = []
        for i, lang in enumerate(zone144.LANGS):
            q, t, k = script(n, lang, fmts)
            add[f"/PSO/QUEST/QUEST{n:02}_{lang}.BIN"] = b = quest216.dc_bin(bytes(t.code), t.labels, i, q)
            sizes.append(len(b))
            if lang == "E":
                say(f"q{n} « {q.title} » : {k} instructions, .dat {len(dat)} octets")
        say(f"q{n} : .bin {dict(zip(zone144.LANGS, sizes))}")
    return add


def names(rel):
    return [rel[i * ENTRY + 0x1C0:i * ENTRY + 0x1D0].split(b"\0")[0].decode()
            for i in range(struct.unpack_from("<2I", rel, zone144.rel_root(rel))[1])]


def menu(rel, lang, origin):
    """Menu d'une langue : la 15 avec les textes du disque DC (origin), la 22 avec ceux de son script."""
    old = zone154.QUEST
    try:
        for n, prev in AFTER.items():
            nm = f"quest{n:02}"
            if nm in names(rel):
                raise SystemExit(f"menu : {nm} déjà là")
            zone154.QUEST = zone217.After(prev)              # entrée vide, puis les octets de la langue (accents, japonais)
            rel, k = zone167.append_menu(rel, zone144.Quest(name=nm, title="", short="", long=""))
            b = bytearray(rel)
            if n == 15:
                e = names(origin).index(nm) * ENTRY
                b[k * ENTRY:(k + 1) * ENTRY] = origin[e:e + ENTRY]
            else:
                q = source(n, lang)
                for text, at, size in ((q.title, 0, 0x20), (q.short, 0x20, 0x80), (q.long, 0xA0, 0x120)):
                    raw = text.encode("latin-1")
                    if len(raw) >= size:
                        raise SystemExit(f"menu {lang}, {nm} : texte de {len(raw)} octets pour {size}")
                    b[k * ENTRY + at:k * ENTRY + at + size] = raw.ljust(size, b"\0")
            struct.pack_into("<hh", b, k * ENTRY + 0x1D0, *flags(n))
            rel = bytes(b)
    finally:
        zone154.QUEST = old
    return rel


def quest_files(base):
    def run(S, iso, rom, mapdir, say):
        add, rep = base(S, iso, rom, mapdir, say)
        more = files(rom, say)
        if set(more) & (set(add) | set(iso.files)):
            raise SystemExit("phase 341 : fichier déjà présent")
        add.update(more)
        done = 0
        for p in [p for p in rep if "QTOFFTITLELIST" in p]:
            rep[p] = menu(rep[p], p.rsplit("_", 1)[1][0], iso.read_file(p))
            done += 1
        if done != len(zone144.LANGS):
            raise SystemExit(f"menus trouvés : {done}")
        say(f"menu de la guilde : quêtes 15 et 22 ajoutées, {len(names(rep[p]))} entrées sur 64")
        return add, rep
    return run


def check_files(iso, rom, say):
    """Relu dans l'image : scripts égaux à la traduction, placements égaux au GC, menu."""
    fmts, ok = zone144.op_formats(rom), True
    for n in QUESTS:
        good = iso.read_file(f"{zone154.OURS or '/PSO'}/QUEST{n:02}_J.DAT") == placements(n)
        for i, lang in enumerate(zone144.LANGS):
            q, t, _k = script(n, lang, fmts)
            good &= iso.read_file(f"PSO/QUEST/QUEST{n:02}_{lang}.BIN") == quest216.dc_bin(bytes(t.code), t.labels, i, q)
        say(f"  quest{n:02} : 5 langues et placements conformes : {'oui' if good else 'NON'}")
        ok &= good
    for lang in zone144.LANGS:
        rel = iso.read_file(f"PSO/QTOFFTITLELIST_{lang}.REL")
        nm = names(rel)
        good = len(nm) <= 64 and all(nm.count(f"quest{n:02}") == 1 and struct.unpack_from(
            "<hh", rel, nm.index(f"quest{n:02}") * ENTRY + 0x1D0) == flags(n) for n in range(1, 26))
        good &= all(nm[nm.index(f"quest{n:02}") - 1] == prev for n, prev in AFTER.items())
        say(f"  menu {lang} : {len(nm)} entrées, 25 quêtes de l'épisode 1 avec leurs drapeaux : {'oui' if good else 'NON'}")
        ok &= good
    return ok


def check_quest(base):
    def run(iso, rom, S, say):
        ok = base(iso, rom, S, say)
        return ok & check_files(iso, rom, say)
    return run


def configure(work, gc=None):
    global GC
    zone154.INCLUDES.append(EXT)
    if gc:
        GC = gc
        zone154.QUEST_FILES = quest_files(zone154.QUEST_FILES)
        zone154.QUEST_CHECK = check_quest(zone154.QUEST_CHECK)
