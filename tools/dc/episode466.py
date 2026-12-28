#!/usr/bin/env python3
"""Phase 466 (docs/dc/610) : textes du GC sur l'écran du choix de l'épisode, dans les cinq langues.

Lus à la construction dans Text<Langue>.pr2 (rien du disque dans le dépôt) : sous-titre (collection 19, texte 1), tête du cadre et
une ligne par épisode (collection 20, textes 0 à 2). Ils remplacent la table episode_text de la copie de travail de zone190.cpp.
Le bandeau « SELECT EPISODE » est une image : tools/dc/ecrans422.py, ext/ecrans422.
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [p for p in (str(HERE), str(HERE.parent)) if p not in sys.path]
from carte299 import LANGS, c_string  # noqa: E402

TEXTS = ((19, 1), (20, 0), (20, 1), (20, 2))
TABLE = re.compile(r"(static const char \*const episode_text\[\]\[4\] = \{\n).*?(\n\};)", re.S)


def gc_texts(gc):
    """{langue: quatre textes, en octets}."""
    from convert import text
    out = {}
    for lang in LANGS:
        cols = text.gc_collections(text.load((pathlib.Path(gc) / f"Text{lang}.pr2").read_bytes(), True))
        out[lang] = [cols[c][k] for c, k in TEXTS]
        if not all(out[lang]) or any(b"\n" in t for t in out[lang]):
            raise SystemExit(f"Text{lang}.pr2 : textes du choix de l'épisode inattendus")
    return out


def replace(source, texts):
    rows = ",\n".join("    { " + ", ".join(map(c_string, texts[lang])) + " }" for lang in LANGS)
    s, n = TABLE.subn(lambda m: m[1] + rows + m[2], source)
    if n != 1:
        raise SystemExit("zone190.cpp : table episode_text introuvable")
    return s


def configure(work, gc, say=print):
    p = pathlib.Path(work) / "zone190_193.cpp"
    texts = gc_texts(gc)
    p.write_text(replace(p.read_text(encoding="utf-8"), texts), encoding="utf-8")
    say(f"phase 466 : textes GC du choix de l'épisode, {len(texts)} langues ({len({t for v in texts.values() for t in v})} textes)")


if __name__ == "__main__":
    raise SystemExit(__doc__)
