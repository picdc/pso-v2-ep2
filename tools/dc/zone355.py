"""Phase 355 (docs/dc/465-rais-de-lumiere.md) : rais de lumière (0x85, TKomorebi) dans les jungles de l'épisode 2.

Appelé par tools/dc/zone307.py, qui garde les entrées 0x85 des d.dat (zone307.MORE)."""
import json
import pathlib
import re

EP2 = pathlib.Path(__file__).resolve().parents[2]
EXT = EP2 / "ext" / "zone355"
SHAFT, ASSETS = 0x85, "ext355_shaft"


def asset_pair(work):
    """Une paire de ressources de plus à la fin de celles de la zone 0x12 (zone154_tables.cpp)."""
    p = pathlib.Path(work) / "zone154_tables.cpp"
    s = p.read_text(encoding="utf-8")
    end = "    { 0, 0 },\n};"
    s, n = re.subn(r"ext154_enemy_assets\[ASSET_TEMPLE \+ (\d+)\]",
                   lambda m: f"ext154_enemy_assets[ASSET_TEMPLE + {int(m[1]) + 1}]", s)
    if n != 1 or s.count(end) != 1 or s.count("struct CE154 {") != 1:
        raise SystemExit("zone154_tables.cpp : table des ressources inattendue")
    s = s.replace(end, f"    {{ (unsigned long){ASSETS}_load_assets, (unsigned long){ASSETS}_release_assets }},\n" + end)
    s = s.replace("struct CE154 {", f"void {ASSETS}_load_assets(void);\nvoid {ASSETS}_release_assets(void);\nstruct CE154 {{")
    p.write_text(s, encoding="utf-8")


def maps_mask(names, has):
    """Bit n : la carte de la variante n a des rais. names : nom du d.dat ou None ; has(nom) -> bool."""
    if len(names) > 32:
        raise SystemExit("zone355 : plus de 32 variantes")
    return sum(1 << i for i, n in enumerate(names) if n and has(n))


def configure(work, zone154, zone163, mask):
    if any(t == SHAFT for t, _f in zone154.OBJ_CREATE):
        raise SystemExit("type 0x85 déjà dans la table de création de la zone 0x12")
    work = pathlib.Path(work)
    asset_pair(work)
    zone154.ASSETS = zone154.ASSETS + [ASSETS]
    zone154.OBJ_CREATE = zone154.OBJ_CREATE + [(SHAFT, ASSETS + "_create")]
    zone163.SRCS = zone163.SRCS + [EXT / "komorebi.cpp"]        # modèle converti par zone163.models
    src, p = work.resolve() / "maps355.cpp", work / "data355.json"
    src.write_text("// Généré par tools/dc/zone355.py. Ne pas versionner.\nextern \"C\" {\n"
                   f"extern unsigned long ext355_maps = {mask:#x};\n}}\n", encoding="utf-8")
    p.write_text(json.dumps({"name": "zone355-data", "comment": "généré par tools/dc/zone355.py", "base": "8CF80000",
                             "limit": "8CFFFC00", "stub_at": "8C296D00", "sources": [str(src)]}) + "\n", encoding="utf-8")
    zone154.INCLUDES += [EXT / "core.json", p]
