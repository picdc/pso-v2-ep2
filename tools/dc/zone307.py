"""Phase 307 (docs/dc/427-decors.md) : les décors du GC (`map_*d.dat`, objets créés près de la caméra) dans les cartes de l'épisode 2.

Appelé par tools/dc/zone249.py, une fois toutes les variantes de la zone 0x12 connues. Ne garde que les classes que le DC a et dont
le modèle est déjà chargé dans la carte ; le reste est compté dans le journal de construction."""
import collections
import importlib.util
import json
import pathlib
import struct
import sys

EP2 = pathlib.Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("fog383", EP2 / "tools" / "dc" / "fog383.py")
fog383 = sys.modules[_spec.name] = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fog383)
EXT = EP2 / "ext" / "zone307" / "core.json"
SIZE = 0x44
PARTICLE, LIGHT, SOUND, FOG, ROOM, RADAR = 0x01, 0x04, 0x06, 0x07, 0x0E, 0x17
# particules de PARTICLEENTRY.DAT, les mêmes au DC ; à partir de 512 : fichier de la zone GC, que le DC n'a pas
PARTICLES = {72, 75, 78, 87, 88, 89, 90, 92, 113}
EVERYWHERE = {PARTICLE, LIGHT, ROOM, RADAR}
# début du nom de carte -> autres classes : sons 0x4000C et suivants des banques du Temple et du Vaisseau, comme sur GC ;
# lumières de lentille du Temple ; rochers, herbes, bois, aquariums et moniteurs déjà posés dans ces mêmes cartes ;
# 0x85 : rais de lumière (tools/dc/zone355.py) ; 0x07 : zones de brouillard, triées par leur entrée (tools/dc/fog383.py)
MORE = {"ruins": {SOUND, 0x1E, 0x1A8}, "space": {SOUND}, "jungle02": {0x85}, "jungle03": {FOG, 0x85},
        "jungle04": {0x85, 0x209}, "jungle05": {0x85, 0x208, 0x209, 0x213},
        "jungle06": {0x208, 0x209, 0x213}, "jungle07": {FOG, 0x105}, "seabed": {FOG, 0x223}}


def allowed(name):
    s = name[4:]
    return EVERYWHERE.union(*(v for k, v in MORE.items() if s.startswith(k)))


def keep(name, data):
    """(entrées gardées, {classe: nombre retiré}) d'un d.dat du GC (petit-boutiste, comme au DC)."""
    if len(data) % SIZE:
        raise SystemExit(f"{name}d.dat : {len(data)} octets")
    ok, out, gone = allowed(name), bytearray(), collections.Counter()
    for i in range(0, len(data), SIZE):
        x = bytearray(data[i:i + SIZE])
        t, = struct.unpack_from("<H", x)
        if t not in ok or t == PARTICLE and int(struct.unpack_from("<f", x, 0x28)[0]) not in PARTICLES \
                or t == FOG and not fog383.rule(x):
            gone[t] += 1
            continue
        struct.pack_into("<H", x, 2, 0)                       # état : écrit par le jeu
        struct.pack_into("<I", x, 0x40, 0)                    # pointeur resté dans le fichier du GC
        out += x
    return bytes(out), gone


def files(gc, pairs, say):
    """(noms par variante, {chemin du disque: octets}). pairs : (PVM, carte) de chaque variante de la zone 0x12."""
    names, out = [], {}
    for pvm, base in pairs:
        name = next((n for n in (base, pvm) if (gc / f"{n}d.dat").is_file()), None)
        data, gone = keep(name, (gc / f"{name}d.dat").read_bytes()) if name else (b"", {})
        names.append(f"{name}d.dat" if data else None)
        if data and f"/PSO/{name.upper()}D.DAT" not in out:
            out[f"/PSO/{name.upper()}D.DAT"] = data
            say(f"décors {name} : {len(data) // SIZE} gardés, {sum(gone.values())} retirés ("
                + ", ".join(f"{t:#x}×{n}" for t, n in sorted(gone.items())) + ")")
    return names, out


def source(names):
    return ("// Généré par tools/dc/zone307.py. Ne pas versionner.\nextern \"C\" {\nextern char *ext307_names[] = {\n"
            + "".join(f"    (char *)\"{n}\",\n" if n else "    0,\n" for n in names)
            + f"}};\nextern long ext307_variants = {len(names)};\n}}\n")


def configure(work, gc, zone154):
    zone167 = sys.modules["zone167"]
    pairs = [zone154.map_pair(e) for e in [zone154.zone152.MAP] + zone154.EXTRA_MAPS]
    if len(pairs) != len(zone154.LIGHT_ZONES):
        raise SystemExit(f"zone307 : {len(pairs)} cartes, {len(zone154.LIGHT_ZONES)} variantes")
    names, out = files(pathlib.Path(gc), pairs, print)
    fog383.configure(gc, zone154)
    spec = importlib.util.spec_from_file_location("zone355", EP2 / "tools" / "dc" / "zone355.py")
    zone355 = sys.modules[spec.name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(zone355)
    shafts = lambda n: any(d[i] == zone355.SHAFT and d[i + 1] == 0 for d in [out[f"/PSO/{n.upper()}"]] for i in range(0, len(d), SIZE))
    zone355.configure(work, zone154, sys.modules["zone163"], zone355.maps_mask(names, shafts))
    work = pathlib.Path(work)
    (work / "decor307_gc.cpp").write_text(source(names), encoding="utf-8")
    p = work / "decor307.json"
    man = json.loads(EXT.read_text(encoding="utf-8"))
    man["sources"] = [str(EXT.with_name(s)) for s in man["sources"]] + [str(work.resolve() / "decor307_gc.cpp")]
    p.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    if p not in zone154.INCLUDES:
        zone154.INCLUDES.append(p)
    base = zone154.EXTRA_MODELS

    def models(gc_, iso, work_, say):
        r = base(gc_, iso, work_, say)
        if set(out) & set(zone167.EXTRA_FILES):
            raise SystemExit("zone307 : fichier déjà écrit")
        zone167.EXTRA_FILES.update(out)
        return r
    zone154.EXTRA_MODELS = models
