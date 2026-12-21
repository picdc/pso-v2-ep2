#!/usr/bin/env python3
"""Phase 197 (docs/dc/317-ressources-par-etage.md) : ennemis de l'épisode 1 chargés seulement aux étages qui en ont.

  python3 -I tools/dc/zone197.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR] [--fonds map_seabed01_00]

Reprend tools/dc/zone196.py et ajoute ext/zone197 (deux mots, aucune donnée générée).

--fonds CARTE : image de MESURE seulement (docs/dc/317a-fonds-marins-mesure.md). La carte des Fonds marins devient la variante 19
de la zone 0x12, à l'étage 10 du jeu libre de l'épisode 2, sans ennemis ni objets propres ; le contrôle final échoue (étage sans
ennemis), c'est voulu.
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


zone196 = _load("zone196")
EXT = EP2 / "ext" / "zone197"
zone154, zone161 = zone196.zone154, zone196.zone161
zone190 = zone196.zone195.zone194.zone190

FLOOR, VARIANT = 10, 19
LIGHT = {"map_seabed01": 0x1C, "map_seabed02": 0x1D}     # zone GC de la lumière : Fonds marins haut, bas


def floors(work, variant=VARIANT):
    """Copie de ext/zone190 faite par la phase 193 (et retouchée par la 194) : l'étage 10 prend la variante."""
    p = pathlib.Path(work) / "zone190_193.cpp"
    s = p.read_text(encoding="utf-8")
    old = "{ 0, 0, 0, 9 }, { 0, 0, 0, 10 },"
    if s.count(old) != 1:
        raise SystemExit("zone190.cpp : étages 10 et 11 inattendus")
    p.write_text(s.replace(old, f"{{ {variant}, 1, 1, 9 }}, {{ 0, 0, 0, 10 }},"), encoding="utf-8")


SEABED_DROP = {0x0088, 0x0092, 0x00C0, 0x0160, 0x0221, 0x0222, 0x0223, 0x02B8}  # mesure : objets propres aux Fonds marins, retirés


def to_city(x):
    """Mesure : le téléporteur vers le bas (étage 0xB, absent) ramène en ville."""
    struct.pack_into("<3f3i", x, 0x28, 1.0, 1.0, 1.0, 0, 0, 0)


def zone_set(base):
    """Mesure : aucun ennemi (ceux des Fonds marins ne sont pas portés)."""
    def run(S, mapdir, floor, mp, name, enemy, say):
        if floor != FLOOR:
            return base(S, mapdir, floor, mp, name, enemy, say)
        S = {**S, enemy + "e.dat": b""}
        return base(S, mapdir, floor, mp, name, enemy, say)
    return run


def rules(base):
    def run(floor):
        r = base(floor)
        if floor == FLOOR:
            r = {**r, **{t: (None, "drop") for t in SEABED_DROP}, 0x0201: (0x0002, to_city)}
        return r
    return run


def configure(work, gc=None, carte=None):
    zone196.configure(work, gc)
    zone154.INCLUDES.append(EXT / "core.json")
    if carte:
        seabed(work, carte)


def seabed(work, carte):
    """Mesure : la carte en variante 19, étage 10."""
    pvm = carte[:-3]
    zone154.EXTRA_MAPS, zone154.LIGHT_ZONES = zone154.EXTRA_MAPS + [(pvm, carte)], zone154.LIGHT_ZONES + [LIGHT[pvm]]
    if len(zone154.LIGHT_ZONES) != VARIANT + 1:
        raise SystemExit(f"variante {VARIANT} attendue, {len(zone154.LIGHT_ZONES) - 1} trouvée")
    zone154.STILL_SKY.add(carte)                          # ciel sans motion (S.NJM absent sur GC)
    floors(work)
    zone190.MAPS[FLOOR] = (VARIANT, [carte])
    zone190.rules = rules(zone190.rules)
    zone190.zone_set = zone_set(zone190.zone_set)


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone197-work")
    carte = zone161.arg("--fonds")
    if carte:
        i = sys.argv.index("--fonds")
        del sys.argv[i:i + 2]
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"), carte.name if carte else None)
    sys.exit(zone154.main())
