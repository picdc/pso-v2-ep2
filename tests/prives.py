"""Fichiers à fournir soi-même (docs/dc/625) : aucun n'est dans le dépôt.

Un test qui bute sur l'un d'eux est SAUTÉ, avec ce qui manque et comment le fournir. Seule compte l'absence de l'élément
entier (l'exécutable, le dossier du disque GC…) : un fichier absent dans un dossier présent reste une erreur."""
import pathlib
import re

from common import CDI, CDI_V2, DECOMP, EXE, REPO

SOLO = DECOMP.parent / "pso-v2-solo-playground"
FOURNIR = [                                                 # élément, nom, comment l'obtenir
    (CDI, "image du disque DC, Enhancement Pack", "PSO_CDI=FICHIER.cdi"),
    (CDI_V2, "image du disque DC d'origine", "PSO_CDI_V2=FICHIER.cdi"),
    (REPO / "disc" / "extract" / "files", "fichiers du disque GC", "README, « Reproduire l'extraction »"),
    (EXE, "exécutable DC décodé", "decomp/tools/decode_disc_image.py"),
    (DECOMP / "build" / "relink" / "dp_address.relink.bin", "exécutable DC relié", "decomp/tools/relink.sh"),
    (DECOMP / "build" / "baserom.bin", "image mémoire de référence", "decomp/tools/make_baserom.py"),
    (DECOMP / "dumps" / "pso-ram.bin", "vidage mémoire de Flycast", "decomp/docs/01-source-image.md"),
    (DECOMP / "tests" / "mwshc", "sources recompilées du jeu (preuves de decomp)", "non distribuées : decomp/README.md"),
    (DECOMP / "tools" / "external", "outils externes et copie de newserv", "docs/dc/625, § 3"),
    (SOLO / "data" / "npcplayerchar.dat", "modèles des PNJ", "fichier du disque DC, à copier là"),
]


def manquants():
    return [x for x in FOURNIR if not x[0].exists()]


def raison(chemin):
    """Raison du saut si chemin est, ou est dans, un élément à fournir absent ; sinon None."""
    if not chemin:
        return None
    p = pathlib.Path(chemin).resolve()
    for racine, nom, comment in manquants():
        r = racine.resolve()
        if p == r or r in p.parents:
            return f"à fournir : {nom} ({comment})"
    return None


def raison_exc(e):
    """Raison du saut d'après une FileNotFoundError, même enveloppée ; sinon None."""
    vues = set()
    while e is not None and id(e) not in vues:
        vues.add(id(e))
        if isinstance(e, FileNotFoundError):
            return raison(e.filename)
        e = e.__cause__ or e.__context__
    return None


def raison_sortie(texte):
    """La même chose pour un sous-processus Python : dernière ligne de sa sortie d'erreur."""
    m = re.search(r"^FileNotFoundError: \[Errno 2\] [^\n]*: '([^'\n]+)'\s*\Z", texte, re.M)
    return raison(m[1]) if m else None


def bilan():
    """Lignes à afficher en fin de suite."""
    m = manquants()
    return ["Fichiers à fournir absents (docs/dc/625) :"] + [f"  - {nom} : {comment}" for _, nom, comment in m] if m else []
