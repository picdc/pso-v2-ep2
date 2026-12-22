#!/usr/bin/env python3
"""Phase 313 (docs/dc/433-quetes-cote-de-nuit-image.md) : TObjNpcLappy (type 0x45, Rappy PNJ) dans la zone 0x12, pour q216
et q239.

Appelé par tools/dc/quest320.py (configure). Comme tools/dc/npc280.py : une entrée de création (0x45 ->
ext313_npc_lappy_create) et une paire de ressources dans les tables de la zone 0x12. Le PNJ est la classe du DC (fabrique
8C15DE84) ; il prend le modèle du Rag Rappy, chargé en quête dans les jungles et la Côte de nuit.
Fichiers du modèle : ceux de l'Ultimate sont déjà seuls sur le disque (/PSO/BM_ENE_LAPPY_AP.BML, RE3_B_LAPPY_BASE_NIJI.PVM :
le jeu lit donc des fichiers seuls quand l'archive ouverte ne les a pas). Ceux des autres difficultés ne sont que dans les
archives de la Forêt : copiés de PSO/GSL_FOREST02.GSL vers /PSO/, seuls. Aucun fichier n'est versionné.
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


npc280 = _load("npc280")
EXT = EP2 / "ext" / "npc313" / "ext.json"
NPC_LAPPY = 0x0045
CREATE = (NPC_LAPPY, "ext313_npc_lappy_create", 0)
ASSETS = "ext313_npc_lappy"
INSTANCE = 0x3D4 + 0x24 + 0x24                            # TObjNpcLappy (0x3D4) + TObjControl (0x24) + en-têtes de bloc
GSL = "PSO/GSL_FOREST02.GSL"
# TObjEneLappy_load_assets (8C05028C) : modèle et textures ; FILES copiés, ULTIMATE (difficulté 3) déjà seuls sur le disque
FILES = ["bm_ene_lappy.bml", "re3_b_lappy_base_ao.pvm"]
ULTIMATE = ["bm_ene_lappy_ap.bml", "re3_b_lappy_base_niji.pvm"]


def files(iso, say):
    """{chemin du disque: octets} : les deux fichiers du modèle hors Ultimate, tirés de l'archive de la Forêt (décompressés)."""
    from convert import gsl                              # noqa: E402
    ents = {e.name.lower(): e for e in gsl.read(iso.read_file(GSL))}
    missing = [n for n in FILES if n not in ents]
    if missing:
        raise SystemExit(f"{GSL} : {missing} absents")
    out = {f"/PSO/{n.upper()}": ents[n].payload() for n in FILES}
    have = {p.upper() for p in iso.files}
    if {p.upper() for p in out} & have:
        raise SystemExit(f"modèle du Rappy : fichier déjà sur le disque ({sorted(out)})")
    if any(f"/PSO/{n.upper()}" not in have for n in ULTIMATE):
        raise SystemExit(f"modèle du Rappy de l'Ultimate : {ULTIMATE} attendus seuls sur le disque")
    say("PNJ Rappy (0x45) : " + ", ".join(f"{p} {len(b)}" for p, b in out.items()) + f" octets (de {GSL})")
    return out


def configure(zone154, work):
    if any(t == NPC_LAPPY for t, _f, _k in zone154.CREATE):
        raise SystemExit("type 0x45 déjà dans la table de création de la zone 0x12")
    npc280.tables(work, CREATE, ASSETS, "TObjNpcLappy (phase 313)")
    zone154.CREATE = zone154.CREATE + [CREATE]
    zone154.ASSETS = zone154.ASSETS + [ASSETS]
    zone154.TYPES[NPC_LAPPY] = "TObjNpcLappy (Rappy PNJ de quête)"
    zone154.VARIANTS[(NPC_LAPPY, 0)] = "TObjNpcLappy"
    zone154.INSTANCE[NPC_LAPPY] = INSTANCE
    zone154.INCLUDES.append(EXT)
