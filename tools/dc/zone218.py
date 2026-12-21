#!/usr/bin/env python3
"""Phase 218 (docs/dc/336-quetes-labo-3.md) : série 7 des quêtes du Labo (7-1 à 7-5, q431 à q435).

  python3 -I tools/dc/zone218.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR]

Reprend tools/dc/zone217.py : même chaîne pour les quinze quêtes 5-1 à 7-5, menu en chaîne prolongé (0x213 + 2k).
Traducteur : tools/dc/quest216.py, étendu.

- Jungle (étages 5 à 9, règles du jeu libre de la phase 190) : capsules -> terminaux 0x8B comme au Temple.
- Clés de la jungle : le grand bouton du DC (phase 163) pose l'interrupteur 0xF0 + k de son étage, pas le drapeau 0x46 + k
  que la série 7 attend. Chaque gget de ces drapeaux lit aussi l'interrupteur du bouton (quest216.KEYS, d'après le .dat).
- Gal Gryphon (7-5, étage 0xC) : les placements de la quête dans l'arène du jeu libre (phase 168) ; sa sortie, téléporteur
  0x0201 du groupe 1 (créé à la mort du boss par l'événement du GC), mène à l'étage 0, le Labo.
- Récompenses (item_create2) : codes GC -> DC par les tables du projet (tools/fiche_gc_dc.py, tools/dc/items176.py) ; à la
  relecture, chacune doit être dans l'ItemPMT de l'image et porter le nom qu'elle a au GC.
"""
import importlib.util
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]


def _load(name, path=None):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, path or HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


zone217 = _load("zone217")
zone216, quest216, zone190, zone154 = zone217.zone216, zone217.quest216, zone217.zone190, zone217.zone154
zone161, zone144 = zone217.zone161, zone217.zone144

QUESTS = list(range(421, 436))                           # 5-1 .. 7-5
SERIES = list(range(431, 436))
KEY = 0x0205                                             # TOKeyJungleMain : param4 = k (0..2)
GRYPHON = 0xC
JUNGLE = {v: m for f in range(5, 10) for v, m in zip(range(zone190.MAPS[f][0], 99), zone190.MAPS[f][1])}
TEXT = "TEXTENGLISH.PR"


def keys(blocks):
    """{drapeau 0x46 + k: étage du grand bouton k} d'après les placements GC ; un bouton par k au plus."""
    out = {}
    for (kind, floor), o in sorted(blocks.items()):
        if kind != 1:
            continue
        for i in range(0, len(o) - 0x43, 0x44):
            if struct.unpack_from("<H", o, i)[0] == KEY:
                k = min(max(struct.unpack_from("<i", o, i + 0x34)[0], 0), 2)
                if quest216.KEY_FLAG + k in out:
                    raise SystemExit(f"deux grands boutons {k}")
                out[quest216.KEY_FLAG + k] = floor
    return out


def fiche():
    return _load("fiche_gc_dc", EP2 / "tools" / "fiche_gc_dc.py")


def item_map(tables=None):
    """Récompense GC (12 octets) -> DC : code par fiche_gc_dc.code_dc (armes d'Ep2 portées : ids DC propres) ; disque de
    technique gardé (code 3 2, technique +4 et niveau +2 identiques) ; None : objet absent de la Ver.2."""
    f = fiche()
    tables = tables or f.table_codes()

    def run(d):
        if d[0] == 3 and d[1] == 2:
            return d if d[4] < 19 else None
        c = f.code(d)
        n = f.code_dc(c, tables)
        if n is None:
            return None
        return bytes(n[:2]) + (d[2:3] if d[0] == 2 else bytes(n[2:3])) + d[3:]
    return run


def rewards(code, labels, fmts):
    """[(offset, 12 octets)] des item_create2 d'un script DC (valeurs des leti du même bloc)."""
    out, regs = [], {}
    starts = set(labels)
    full = dict(fmts)
    for op, (_n, f, _h, _d) in quest216.NEW_OPS.items():
        full.setdefault(quest216.dc_index(op), (f, None))
    for at, op, args in quest216.disasm(code, labels, full):
        if at in starts:
            regs = {}
        if op == 0x09:
            regs[args[0]] = args[1]
        elif op == 0xB4:
            out.append((at, bytes(regs.get((args[0] + k) & 0xFF, 0) & 0xFF for k in range(12))))
    return out


def gc_rewards(n):
    q, _b = zone216.source(n)
    out, regs = [], {}
    for at, op, args in quest216.decode(q):
        if op == 0x09:
            regs[args[0]] = args[1]
        elif op == 0xB4:
            out.append((at, bytes(regs.get((args[0] + k) & 0xFF, 0) & 0xFF for k in range(12))))
    return out


class Names:
    """Noms des objets : ItemPMT + textes (collection 3), au GC et dans l'image."""
    def __init__(self, iso, gc):
        w146 = sys.modules.get("weapon146") or _load("weapon146")
        self.C = C = w146.converters(EP2)
        P, prs, text = C["itempmt"], C["prs"], C["text"]
        self.dc = P._code_index(P.parse(prs.decompress(iso.read_file("PSO/ITEMPMT.PRS")), False))
        self.dt = text.read_pair(*[iso.read_file(f"PSO/{TEXT}{k}") for k in (2, 3)])[0]
        g = w146.GcDisc(str(gc))
        self.gc = P._code_index(P.parse(prs.decompress(g.read("ItemPMT.prs")), True))
        self.gt = text.gc_collections(text.load(g.read("TextEnglish.pr2"), True))[0]

    def dc_name(self, d):
        r = self.dc.get(fiche().code(d) if not (d[0] == 3 and d[1] == 2) else (3, 2, 0))
        return None if r is None else self.dt.get_bytes(3, r["id"]).decode("latin-1")

    def gc_name(self, d):
        r = self.gc.get(fiche().code(d) if not (d[0] == 3 and d[1] == 2) else (3, 2, 0))
        return None if r is None else self.gt[r["id"]].decode("latin-1")


def same_name(a, b):
    """Noms égaux ; le DC écrit le tiret des noms d'armes avec le signe 0xB0 (« WALS°MK2 »)."""
    return a is not None and b is not None and a.replace("-", "\xb0") == b.replace("-", "\xb0")


def label(d):
    return f"disque {d[4]} niv. {d[2] + 1}" if d[0] == 3 and d[1] == 2 else ""


def check_rewards(iso, rom, gc, quests, say):
    """Chaque récompense des quêtes, relue dans l'image : présente dans l'ItemPMT, même nom qu'au GC."""
    fmts, names, ok, rows = zone144.op_formats(rom), Names(iso, gc), True, []
    for n in quests:
        dq = quest216.Quest(iso.read_file(f"PSO/QUEST/{zone217.name(n).upper()}_E.BIN"))
        dc, gcr = rewards(dq.code, dq.labels, fmts), gc_rewards(n)
        if len(dc) != len(gcr):
            ok = False
            say(f"  q{n} : {len(gcr)} récompenses GC, {len(dc)} DC")
        for (_a, g), (_b, d) in zip(gcr, dc):
            a, b = names.gc_name(g), names.dc_name(d)
            good = b is not None and same_name(a, b)
            ok &= good
            rows.append((n, g, d, b))
            if not good or g[:3] != d[:3]:
                say(f"  q{n} : GC {g[:3].hex()} « {a} » -> DC {d[:3].hex()} « {b} » {label(d)}: {'oui' if good else 'NON'}")
    say(f"  récompenses : {len(rows)} dans {len({r[0] for r in rows})} quêtes, toutes dans l'ItemPMT de l'image avec le "
        f"nom du GC : {'oui' if ok else 'NON'}")
    return ok


def check_quest(base, gc):
    def run(iso, rom, S, say):
        ok = base(iso, rom, S, say)
        return ok & check_rewards(iso, rom, gc, zone217.QUESTS, say)
    return run


def configure(work, gc=None, quests=QUESTS):
    zone217.QUESTS = list(quests)
    zone217.MAPS.update(JUNGLE)
    zone217.BOSS_FLOORS[GRYPHON] = zone190.BOSSES[GRYPHON]
    quest216.ITEMS = item_map()
    for n in quests:
        try:
            quest216.KEYS[n] = keys(zone216.source(n)[1])
        except SystemExit:
            if gc:
                raise
    for n in [n for n in quests if not quest216.KEYS.get(n)]:
        quest216.KEYS.pop(n, None)
    zone217.configure(work, gc)
    if gc:
        zone154.QUEST_CHECK = check_quest(zone154.QUEST_CHECK, pathlib.Path(gc))


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone218-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
