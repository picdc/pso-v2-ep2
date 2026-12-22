#!/usr/bin/env python3
"""Phase 296 (docs/dc/411-sauvegarde-socle.md) : option de construction du fichier de sauvegarde.

  --sauvegarde v25   défaut : fichier PSO_V25__SYS de 20 blocs (image d'origine + bloc d'extension), ext/sauve296 ;
                     conversion à sens unique depuis PSO______SYS au premier « CONTINUE »
  --sauvegarde v2    ancien comportement : PSO______SYS, 15 blocs, rien de la phase 296 dans l'image

tools/dc/image260.py (donc tools/dc/zone249.py, l'image commune) appelle configure() : l'option est retirée de la ligne de
commande avant les argparse ; le choix est écrit dans le journal et dans DOSSIER_DE_TRAVAIL/sauvegarde.json.

Compteurs de matériaux d'un personnage converti : estimés d'après ses stats, contre les gains par niveau de la Ver.2
d'origine (le personnage vient du disque d'origine). En ep, c'est la table chargée par le jeu (ext/sauve296/gains_ep.cpp :
pointeur nul). En gc (tables des joueurs du GC, phase 243), le module est repris dans DOSSIER_DE_TRAVAIL/sauve296/ avec
gains_dc.cpp : copie des gains atp, mst, evp, dfp, ata (9 classes x 200 niveaux x 5 octets) lue dans le relink A
(player_level_deltas 8C32A148). Rien de cette copie n'est versionné.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
OPTION = "--sauvegarde"
CHOIX = ("v25", "v2")
DEFAUT = "v25"
EXT = EP2 / "ext" / "sauve296" / "ext.json"
# Modules qui écrivent dans le bloc d'extension : phase 297, banque ; phase 298, compteurs et limite des matériaux.
SUITE = [EP2 / "ext" / "banque297" / "core.json", EP2 / "ext" / "regles298" / "compte.json"]
RELINK = EP2 / "decomp" / "build" / "relink" / "dp_address.relink.bin"
LOAD, DELTAS, CLASSES, LEVELS, ENTRY = 0x8C010000, 0x8C32A148, 9, 200, 12
CHAMPS = (0, 1, 2, 4, 5)                         # LevelDelta : atp mst evp (hp) dfp ata


def gains_dc(exe):
    """Les 9 000 octets de la copie : pour chaque classe et chaque niveau, atp mst evp dfp ata."""
    o = DELTAS - LOAD
    return bytes(exe[o + (c * LEVELS + k) * ENTRY + i] for c in range(CLASSES) for k in range(LEVELS) for i in CHAMPS)


def module_dc(work, exe):
    """Manifeste de travail : ext/sauve296 avec gains_dc.cpp à la place de gains_ep.cpp. Rend son chemin."""
    d = pathlib.Path(work) / "sauve296"
    d.mkdir(parents=True, exist_ok=True)
    t = gains_dc(exe)
    rows = ",\n".join("    " + ", ".join(f"{b}" for b in t[i:i + 25]) for i in range(0, len(t), 25))
    (d / "gains_dc.cpp").write_text(
        "// Phase 296 : gains par niveau de la Ver.2 d'origine (atp mst evp dfp ata), copiés du relink A par tools/dc/sauve296.py.\n"
        "// Construction en gc seulement ; fichier du dossier de travail, jamais versionné.\n// @flags -O4\n"
        f"extern \"C\" {{\nconst unsigned char ext296_gains_dc[{len(t)}] = {{\n{rows}\n}};\n"
        "const unsigned char *ext296_gains = ext296_gains_dc;\n}\n", encoding="utf-8")
    m = json.loads(EXT.read_text(encoding="utf-8"))
    m["sources"] = [str(EXT.parent / "sauve296.cpp"), str(d / "gains_dc.cpp")]
    m["comment"] += " Copie de travail (gc) : gains de la Ver.2 d'origine pour l'estimation des compteurs."
    p = d / "ext.json"
    p.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def take(argv):
    """Retire de argv « --sauvegarde X » ou « --sauvegarde=X » ; rend X (None si absente)."""
    out, found, i = [], [], 0
    while i < len(argv):
        a = argv[i]
        if a == OPTION:
            if i + 1 >= len(argv):
                raise SystemExit(f"{OPTION} : valeur manquante ({' ou '.join(CHOIX)})")
            found.append(argv[i + 1])
            i += 2
        elif a.startswith(OPTION + "="):
            found.append(a.partition("=")[2])
            i += 1
        else:
            out.append(a)
            i += 1
    if len(found) > 1:
        raise SystemExit(f"{OPTION} donnée {len(found)} fois : {found}")
    if found and found[0] not in CHOIX:
        raise SystemExit(f"{OPTION} {found[0]!r} : {' ou '.join(CHOIX)} attendu")
    argv[:] = out
    return found[0] if found else None


def configure(work, zone154, argv=None, gains_gc=False):
    """Lit l'option ; en v25, ajoute ext/sauve296 à la chaîne (gains_gc : tables des joueurs du GC dans l'image, le module
    prend alors une copie des gains du disque). Rend le choix."""
    v = take(sys.argv if argv is None else argv) or DEFAUT
    if v == "v25":
        zone154.INCLUDES.append(module_dc(work, RELINK.read_bytes()) if gains_gc else EXT)
        zone154.INCLUDES += SUITE
    if work:
        (pathlib.Path(work) / "sauvegarde.json").write_text(json.dumps({"option": v}) + "\n", encoding="utf-8")
    print(f"phase 296 : sauvegarde {v} ; "
          + ("PSO_V25__SYS, 20 blocs, conversion depuis PSO______SYS ; banque à 200 places ; matériaux comptés ; estimation contre les gains du disque"
             + (" (copie, tables GC dans l'image)" if gains_gc else " (table chargée)")
             if v == "v25" else "PSO______SYS, 15 blocs (d'origine)"))
    return v


if __name__ == "__main__":
    raise SystemExit(__doc__)
