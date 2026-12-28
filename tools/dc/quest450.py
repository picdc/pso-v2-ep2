#!/usr/bin/env python3
"""Phase 450 (docs/dc/590-quetes-gc-en-ligne-etude.md) : inventaire des quêtes GC en ligne de newserv, passées par nos traducteurs.

  python3 -I tools/dc/quest450.py --quests NEWSERV/system/quests --out INVENTAIRE.tsv
        [--gc-files disc/extract/files --map IMAGE/work/map --work TRAVAIL] [--newserv BINAIRE] [--rom decomp/build/baserom.bin]

Étude seule : aucun fichier de quête n'est écrit, rien ne va dans le dépôt. Les fichiers de quête sont des données non fiables.

Pour chaque quête GC (V3, fichiers « -gc ») hors de offline-quests et hidden :
- présence au DC : un fichier « -dc » de même nom dans le même dossier, ou un titre anglais égal parmi les quêtes « -dc » ;
- opcodes : relevés dans le désassemblage de newserv (--newserv, outil tiers lancé tel quel), classés selon le traducteur
  (tools/dc/quest216.py) et la table des opcodes de l'image (8C3235C8) ;
- script : traduction par quest216 telle quelle, puis avec les zones de l'épisode 1 rendues à l'identique (seul manque connu
  d'avance : GC_AREAS ne liste que les zones de l'épisode 2) ;
- placements : épisode 1, classes d'objets et de monstres absentes des tables de création du DC (par zone, comme quest341) ;
  épisode 2, chaîne des quêtes de l'image (zone217.quest_dat, comme quest320 et quest416) si --map et --gc-files sont donnés.
"""
import contextlib
import importlib.util
import json
import pathlib
import re
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
SKIP_DIRS = {"offline-quests", "hidden", "includes"}
CAPSULE = 0x0229
OBJ_ROOT, ENE_ROOT = 0x8C2F7920, 0x8C2FA308              # tables de création du DC par zone (quest341.classes)
# Opcodes dont l'effet dépend du serveur ou du GC seul (noms de newserv, faits)
SERVER_OPS = {0xF925: "read_counter", 0xF926: "write_counter", 0xF92E: "send_statistic", 0xF93E: "prepare_statistic",
              0xF940: "check_for_keyword"}
FIELDS = ["dossier", "fichier", "numéro", "titre", "épisode", "langues", "dc_même_nom", "dc_même_titre", "json",
          "opcodes_hors_traducteur", "dont_absents_dc", "serveur", "tel_quel", "zones_ep1", "étages", "placements",
          "capsules", "classes_absentes"]


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


quest216 = _load("quest216")


# ---------------------------------------------------------------------------------------------
# Fichiers
# ---------------------------------------------------------------------------------------------

def stem(name):
    """(base, version, langue) d'un nom de fichier newserv « K###-VERS-LANG.ext » ou « K###-VERS.dat » ; None sinon."""
    m = re.fullmatch(r"([a-z]\d+)\.json", name)
    if m:
        return m.group(1), None, None
    m = re.fullmatch(r"([a-z]\d+)-([a-z0-9]+)(?:-([a-z]))?\.(bin|bind|dat|datd|bin\.txt)", name)
    return (m.group(1), m.group(2), m.group(3)) if m else None


def listing(quests):
    """{(dossier, base): {"gc": {langue: chemin}, "gc_dat": chemin, "dc": {...}, "json": chemin}}."""
    out = {}
    for d in sorted(p for p in pathlib.Path(quests).iterdir() if p.is_dir() and p.name not in SKIP_DIRS):
        for f in sorted(d.iterdir()):
            s = stem(f.name)
            if not s:
                continue
            base, ver, lang = s
            e = out.setdefault((d.name, base), {"gc": {}, "dc": {}, "gc_dat": None, "json": None})
            if f.name.endswith(".json"):
                e["json"] = f
            elif ver in ("gc", "dc") and f.name.endswith((".dat", ".datd")):
                e[f"{ver}_dat"] = f
            elif ver in ("gc", "dc") and lang:
                e[ver][lang] = f
    return {k: v for k, v in out.items() if v["gc"]}


def dc_titles(quests):
    """{titre anglais: [(dossier, base)]} des quêtes DC (hors offline-quests, hidden)."""
    out = {}
    for d in sorted(p for p in pathlib.Path(quests).iterdir() if p.is_dir() and p.name not in SKIP_DIRS):
        for f in sorted(d.glob("*-dc-e.bin*")):
            try:
                q = quest216.gc_quest(f.read_bytes()) if not f.name.endswith(".txt") else None
            except (SystemExit, Exception):            # noqa: BLE001 : fichier non fiable
                q = None
            if q:
                out.setdefault(q.title.strip(), []).append((d.name, stem(f.name)[0]))
    return out


# ---------------------------------------------------------------------------------------------
# Opcodes (désassemblage de newserv)
# ---------------------------------------------------------------------------------------------

LINE = re.compile(r"^\s+[0-9A-F]{4,}\s+([0-9A-F]{2,})(?:\.\.\.)?\s+(\S+)")


def opcodes(text):
    """{opcode: nom} d'un désassemblage de newserv (colonne des octets : 1 octet, ou 2 si F8/F9)."""
    out = {}
    for line in text.splitlines():
        m = LINE.match(line)
        if not m:
            continue
        hexa, name = m.group(1), m.group(2)
        op = int(hexa[:2], 16)
        if op in (0xF8, 0xF9) and len(hexa) >= 4:
            op = (op << 8) | int(hexa[2:4], 16)
        out[op] = name
    return out


def episode(text):
    m = re.search(r"^\.episode (\S+)", text, re.M)
    return m.group(1).replace("Episode", "") if m else "?"


def classify(ops, dc_fmts):
    """(hors du traducteur, dont absents de la table du DC) : listes « F8xx nom »."""
    out, absent = [], []
    for op, name in sorted(ops.items()):
        if op in quest216.GC_OPS:
            continue
        s = f"{op:X} {name}"
        out.append(s)
        if op >= 0xF900 or quest216.dc_index(op) not in dc_fmts:     # la Ver.2 n'a que 00..FF et F800..F8FF
            absent.append(s)
    return out, absent


def disassemble(newserv, src, dest):
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        if src.name.endswith(".txt"):
            dest.write_bytes(src.read_bytes())
        else:
            subprocess.run([str(newserv), "disassemble-quest-script", "--gc", str(src), str(dest)], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    return dest.read_text(errors="replace")


# ---------------------------------------------------------------------------------------------
# Traduction
# ---------------------------------------------------------------------------------------------

EP1_AREAS = {(z, v): (z, v) for z in range(0x12) for v in range(8)}


@contextlib.contextmanager
def ep1_areas():
    """Zones de l'épisode 1 rendues telles quelles par map_designate_ex (même zone, même variante au DC)."""
    old = dict(quest216.GC_AREAS)
    quest216.GC_AREAS.update({k: v for k, v in EP1_AREAS.items() if k not in old})
    try:
        yield
    finally:
        quest216.GC_AREAS.clear()
        quest216.GC_AREAS.update(old)


def translate(raw, fmts, name=None):
    """(Translation ou None, message). name : fichier newserv (« q219 », clés de quest216.FILE_KEYS)."""
    try:
        q = quest216.gc_quest(raw, name)
        t = quest216.translate(q, fmts)
        k = quest216.check(bytes(t.code), t.labels, fmts, t.data)
        return t, f"oui ({k} instructions)"
    except quest216.Refus as e:
        return None, f"refus : {e}"
    except SystemExit as e:
        return None, f"arrêt : {e}"
    except Exception as e:                                # noqa: BLE001 : fichier non fiable
        return None, f"erreur : {type(e).__name__} {e}"


def designations(t, fmts):
    """[(étage, zone DC, variante DC)] des map_designate_ex traduits."""
    full = dict(fmts)
    for op, (_n, f, _h, _d) in quest216.NEW_OPS.items():
        full.setdefault(quest216.dc_index(op), (f, None))
    regs, out = {}, []
    for _at, op, args in quest216.disasm(bytes(t.code), t.labels, full, getattr(t, "data", ())):
        if op == 0x09:
            regs[args[0]] = args[1]
        elif op == 0xF80D and all(args[0] + k in regs for k in (0, 1, 3)):
            out.append((regs[args[0]], regs[args[0] + 1], regs[args[0] + 3]))
    return sorted(set(out))


# ---------------------------------------------------------------------------------------------
# Placements
# ---------------------------------------------------------------------------------------------

def unprs(b):
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import prs                              # noqa: E402
    return prs.decompress(b)


def dat_blocks(raw):
    zone144 = _load("zone144")
    try:
        d = unprs(raw)
    except Exception:                                     # noqa: BLE001 : .datd non comprimé
        d = raw
    return zone144.parse_dat(d)


def missing_classes(blocks, rom, area_of):
    """{(genre, étage, type)} absents des tables de création du DC pour la zone de l'étage (épisode 1 seulement)."""
    u = lambda a: struct.unpack_from("<I", rom, a - 0x8C000000)[0]          # noqa: E731
    out = set()
    for kind, root, size in ((1, OBJ_ROOT, 0x44), (2, ENE_ROOT, 0x48)):
        tabs = [u(root + 4 * i) for i in range(18)]
        for k, f, b in blocks:
            a = area_of.get(f, f)
            if k != kind or not 0 <= a < 18:
                continue
            end = min(x for x in tabs + [root] if x > tabs[a])
            have = {struct.unpack_from("<H", rom, x - 0x8C000000)[0] for x in range(tabs[a], end, 16)}
            out |= {(k, f, t) for t in (struct.unpack_from("<H", b, i)[0] for i in range(0, len(b) - size + 1, size))
                    if t not in have}
    return out


def capsules(blocks):
    return sum(struct.unpack_from("<H", b, i)[0] == CAPSULE for k, _f, b in blocks if k == 1
               for i in range(0, len(b) - 0x43, 0x44))


class Ep2:
    """Chaîne des quêtes de l'épisode 2 de l'image (quest320 : zone217.script, with_starts, quest_dat), pour une quête."""

    def __init__(self, gc, mapdir, work):
        self.mapdir = mapdir
        sys.path.insert(0, str(EP2 / "tools"))
        from convert import gsl
        work.mkdir(parents=True, exist_ok=True)
        self.zone249 = _load("zone249")
        sys.modules["zone249"] = self.zone249
        self.zone249.configure(work, gc)
        self.quest320 = sys.modules["quest320"]
        self.zone217 = self.quest320.zone217
        self.S = {e.name: e.payload() for g in ("gsl_set_object.gsl", "gsl_set_enemy.gsl", "gsl_set_event.gsl")
                  for e in gsl.read((pathlib.Path(gc) / g).read_bytes())}

    def build(self, n, raw, dat, fmts, say, name=None):
        """(Quest GC, Translation, .dat DC) par la chaîne de l'image ; SystemExit si elle s'arrête. Phase 456 : quest452 sert ainsi
        les quêtes de l'épisode 2 absentes de l'image."""
        z217, q320 = self.zone217, self.quest320
        q = quest216.gc_quest(raw, name)
        blocks = {}
        for kind, floor, data in dat_blocks(dat):
            if kind in (1, 2, 3):
                blocks[(kind, floor)] = data
        q446 = _load("quest446")                          # phase 446 : règles propres à une quête (arènes, Tour, objets)
        blocks = q446.floors_of(name, blocks)
        with q320.patched(), q446.adapted(name, q320):
            t, floors = z217.script(n, q, fmts, say)
        kept = {f: v for f, v in floors.items() if not f or (1, f) in blocks}
        blocks = q320.with_starts(n, blocks, kept, self.S, say)
        with q320.patched(), q446.adapted(name, q320):
            d = z217.quest_dat(n, blocks, kept, self.mapdir, t.labels, say)
        return q, t, d

    def run(self, n, raw, dat, fmts, say, name=None):
        """Message : « oui (… octets) » ou la raison de l'arrêt."""
        try:
            _q, _t, d = self.build(n, raw, dat, fmts, say, name)
            return f"oui (.dat {len(d)} octets)"
        except SystemExit as e:
            return f"arrêt : {e}"
        except Exception as e:                            # noqa: BLE001 : fichier non fiable
            return f"erreur : {type(e).__name__} {e}"


# ---------------------------------------------------------------------------------------------
# Inventaire
# ---------------------------------------------------------------------------------------------

def inventory(quests, rom, say=print, newserv=None, work=None, ep2=None):
    zone144 = _load("zone144")
    fmts = zone144.op_formats(rom)
    titles = dc_titles(quests)
    rows = []
    for (cat, base), e in sorted(listing(quests).items()):
        src = e["gc"].get("e") or next(iter(e["gc"].values()))
        r = dict.fromkeys(FIELDS, "")
        r.update(dossier=cat, fichier=base, langues="".join(sorted(e["gc"])), dc_même_nom="oui" if e["dc"] else "non")
        meta = {}
        if e["json"]:
            try:
                meta = json.loads(re.sub(r",(\s*[}\]])", r"\1", e["json"].read_text()))     # virgules finales (newserv)
            except ValueError:
                meta = {"?": "illisible"}
        r["json"] = ",".join(sorted(meta))
        text = disassemble(newserv, src, work / "dis" / f"{cat}-{base}.txt") if newserv and work else ""
        ops = opcodes(text)
        r["épisode"] = episode(text) if text else "?"
        hors, absent = classify(ops, fmts)
        r["opcodes_hors_traducteur"], r["dont_absents_dc"] = " ; ".join(hors), " ; ".join(absent)
        r["serveur"] = " ; ".join(v for k, v in SERVER_OPS.items() if k in ops)
        if src.name.endswith(".txt"):
            r["tel_quel"] = r["zones_ep1"] = "source texte (à assembler)"
            rows.append(r)
            continue
        raw = src.read_bytes()
        try:
            q = quest216.gc_quest(raw)
            r["numéro"], r["titre"] = q.number, q.title.strip()
        except SystemExit as x:
            r["titre"] = f"illisible : {x}"
        same = [f"{c}/{b}" for c, b in titles.get(r["titre"], []) if (c, b) != (cat, base)]
        r["dc_même_titre"] = ",".join(same)
        t, r["tel_quel"] = translate(raw, fmts, base)
        if t is None:
            with ep1_areas():
                t, r["zones_ep1"] = translate(raw, fmts, base)
        else:
            r["zones_ep1"] = "(inutile)"
        blocks = dat_blocks(e["gc_dat"].read_bytes()) if e["gc_dat"] else []
        r["capsules"] = capsules(blocks)
        if t is not None:
            des = designations(t, fmts)
            r["étages"] = " ".join(f"{f:X}:{z:X}/{v}" for f, z, v in des)
            area_of = {f: z for f, z, _v in des}
            ep2_floor = any(z == 0x12 for _f, z, _v in des) or r["épisode"] == "2"
            if ep2_floor:
                if ep2 is None:
                    r["placements"] = "épisode 2 : chaîne non lancée (--map, --gc-files)"
                else:
                    with (ep1_areas() if r["tel_quel"].startswith("refus") else contextlib.nullcontext()):
                        r["placements"] = ep2.run(r["numéro"] or 0, raw, e["gc_dat"].read_bytes(), fmts, lambda s: None, base)
            else:
                bad = missing_classes(blocks, rom, area_of)
                r["classes_absentes"] = " ".join(f"{'oe'[k - 1]}{f:X}:{t_:X}" for k, f, t_ in sorted(bad))
                r["placements"] = "oui" if not bad else f"{len(bad)} classes absentes"
        rows.append(r)
        say(f"{cat}/{base} : {r['titre']} ; tel quel {r['tel_quel'][:60]} ; ep1 {r['zones_ep1'][:60]} ; placements {r['placements'][:60]}")
    return rows


def write_tsv(rows, path):
    clean = lambda v: str(v).replace("\t", " ").replace("\n", " ")       # noqa: E731
    lines = ["\t".join(FIELDS)] + ["\t".join(clean(r[k]) for k in FIELDS) for r in rows]
    pathlib.Path(path).write_text("\n".join(lines) + "\n")


def main():
    arg = lambda n: (pathlib.Path(sys.argv[sys.argv.index(n) + 1]).expanduser().resolve()     # noqa: E731
                     if n in sys.argv[:-1] else None)
    quests, out = arg("--quests"), arg("--out")
    if not (quests and out) or EP2 in out.parents:
        raise SystemExit(__doc__)
    rom = (arg("--rom") or EP2 / "decomp" / "build" / "baserom.bin").read_bytes()
    work = arg("--work")
    if work and EP2 in work.parents:
        raise SystemExit("--work : hors du dépôt")
    gc, mapdir = arg("--gc-files"), arg("--map")
    ep2 = Ep2(gc, mapdir, work) if gc and mapdir and work else None
    rows = inventory(quests, rom, newserv=arg("--newserv"), work=work, ep2=ep2)
    write_tsv(rows, out)
    print(f"{len(rows)} quêtes -> {out}")


if __name__ == "__main__":
    sys.modules["quest450"] = sys.modules[__name__]
    main()
