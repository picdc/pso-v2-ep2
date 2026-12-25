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
gains_dc.cpp, qui nomme un fichier du disque : gains atp, mst, evp, dfp, ata (9 classes x 200 niveaux x 5 octets) pris au
relink A (player_level_deltas 8C32A148). Phase 437 (docs/dc/557-gains-disque.md) : ce fichier est lu le temps de l'estimation ; avant, ses
9 000 octets restaient dans l'extension. Rien de cette copie n'est versionné.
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
FICHIER = "/PSO/SAUVE437_GAINS.BIN"               # rangé dans /PSO/EP2 par zone154.to_ours
CHAMPS = (0, 1, 2, 4, 5)                         # LevelDelta : atp mst evp (hp) dfp ata


def gains_dc(exe):
    """Les 9 000 octets de la copie : pour chaque classe et chaque niveau, atp mst evp dfp ata."""
    o = DELTAS - LOAD
    return bytes(exe[o + (c * LEVELS + k) * ENTRY + i] for c in range(CLASSES) for k in range(LEVELS) for i in CHAMPS)


def module_dc(work):
    """Manifeste de travail : ext/sauve296 avec le nom du fichier des gains à la place de gains_ep.cpp. Rend son chemin."""
    d = pathlib.Path(work) / "sauve296"
    d.mkdir(parents=True, exist_ok=True)
    (d / "gains_dc.cpp").write_text(
        "// Phase 437 : gains par niveau de la Ver.2 d'origine, lus sur le disque (tools/dc/sauve296.py). Construction en gc seulement.\n"
        f"// @flags -O4\nextern \"C\" {{\nconst char *ext296_gains = \"{FICHIER.rsplit('/', 1)[1]}\";\n}}\n", encoding="utf-8")
    m = json.loads(EXT.read_text(encoding="utf-8"))
    m["sources"] = [str(EXT.parent / "sauve296.cpp"), str(d / "gains_dc.cpp")]
    m["comment"] += " Copie de travail (gc) : gains de la Ver.2 d'origine, dans un fichier, pour l'estimation des compteurs."
    p = d / "ext.json"
    p.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def fichiers(avant):
    """Ajoute le fichier des gains à ceux du disque."""
    def run(gc, iso, work, say):
        out = dict(avant(gc, iso, work, say)) if avant else {}
        out[FICHIER] = gains_dc(RELINK.read_bytes())
        say(f"- {FICHIER} : {len(out[FICHIER])} octets, gains par niveau de la Ver.2 (conversion d'une ancienne sauvegarde)")
        return out
    return run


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
        zone154.INCLUDES.append(module_dc(work) if gains_gc else EXT)
        if gains_gc:
            zone154.EXTRA_MODELS = fichiers(zone154.EXTRA_MODELS)
        zone154.INCLUDES += SUITE
    if work:
        (pathlib.Path(work) / "sauvegarde.json").write_text(json.dumps({"option": v}) + "\n", encoding="utf-8")
    print(f"phase 296 : sauvegarde {v} ; "
          + ("PSO_V25__SYS, 20 blocs, conversion depuis PSO______SYS ; banque à 200 places ; matériaux comptés ; estimation contre les gains du disque"
             + (" (fichier du disque, tables GC dans l'image)" if gains_gc else " (table chargée)")
             if v == "v25" else "PSO______SYS, 15 blocs (d'origine)"))
    return v


if __name__ == "__main__":
    raise SystemExit(__doc__)
