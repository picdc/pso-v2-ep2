#!/usr/bin/env python3
"""Phases 236 à 240 (docs/dc/356-regles-lieux.md, tableau au doc 370) : petites règles GC de la session Lieux.

  python3 -I tools/dc/regles236.py build --cdi IMAGE.cdi --gdi DIR/disc.gdi --gc-files DIR [--work DIR] [--regle-off N]

Reprend tools/dc/zone234.py (qui reprend la 216 : bloc des règles, phase 250). Chaque règle est un manifeste de ext/ :
une source (aide, lit regle(N)) et des fonctions du DC recompilées depuis leur preuve (« proof_functions »), branchées
par un détour. Règle désactivée (--regle-off N) : l'aide rend le comportement Ver.2.
"""
import importlib.util
import json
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


zone234 = _load("zone234")
zone154, zone161 = zone234.zone154, zone234.zone161
# phase -> (numéro de règle, dossier) ; numéros 0 à 15 : Lieux (doc 370)
RULES = {236: (0, "regle236"), 237: (1, "regle237"), 238: (2, "regle238"), 239: (3, "regle239"), 240: (4, "regle240")}


# Rabarta (240) : TTecRaBarta::init_params (8C0B7AF0) est déjà recompilée par ext/items176 (phase 187, ext183_power). Deux
# détours au même endroit sont refusés : la retouche de la 240 s'ajoute à la sienne, dans une copie de travail du manifeste.
RABARTA = "8C0B7AF0"
RABARTA_EDITS = [
    {"find": "// @addr 8C0B7AF0 init_params__11TTecRaBarta\n",
     "replace": "extern \"C\" long ext240_niveau(long level, long effect_level);   // phase 240\n// @addr 8C0B7AF0 init_params__11TTecRaBarta\n"},
    {"find": "    if (effect_level >= 15 && !is_battle_mode()) {",
     "replace": "    if (ext240_niveau(level, effect_level) >= 15 && !is_battle_mode()) {"},
]


def merge_rabarta(work):
    src = EP2 / "ext" / "items176" / "core.json"
    if src not in zone154.INCLUDES:
        return None                                      # pas de phase 187 : le manifeste de la 240 garde son détour
    man = json.loads(src.read_text(encoding="utf-8"))
    if set(man) - {"name", "comment", "base", "limit", "stub_at", "sources", "include", "proof_functions", "hooks"}:
        raise SystemExit(f"{src} : clés inattendues, copie de travail à revoir")
    man["sources"] = [str((src.parent / x).resolve()) for x in man["sources"]]
    if "include" in man:                                 # phase 254 (Objets) : ext/regles254 inclus par items176
        man["include"] = [str((src.parent / x).resolve()) for x in man["include"]]
    spec = [f for f in man["proof_functions"] if f["orig"] == RABARTA]
    if len(spec) != 1:
        raise SystemExit(f"{src} : {len(spec)} fonctions de preuve en {RABARTA}")
    spec[0]["edits"] += RABARTA_EDITS
    man["name"] += "+regle240"
    out = pathlib.Path(work) / "items176-regle240.json"
    out.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    zone154.INCLUDES[zone154.INCLUDES.index(src)] = out
    own = json.loads((EP2 / "ext" / "regle240" / "ext.json").read_text(encoding="utf-8"))
    own["sources"] = [str((EP2 / "ext" / "regle240" / x).resolve()) for x in own["sources"]]
    own["proof_functions"], own["hooks"] = [], []
    lone = pathlib.Path(work) / "regle240-source.json"
    lone.write_text(json.dumps(own, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return lone


def configure(work, gc=None):
    zone234.configure(work, gc)
    lone = merge_rabarta(work)
    for n, d in RULES.values():
        zone154.INCLUDES.append(lone if (d == "regle240" and lone) else EP2 / "ext" / d / "ext.json")


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "regles236-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        sys.path.insert(0, str(EP2 / "tools"))
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
