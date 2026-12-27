"""Phase 455 (docs/dc/595) : drapeau 0x52 (Gal Gryphon vaincu, difficulté courante, doc 315) posé dans la partie du banc 453, avant q222.

Posé comme le jeu le pose : appel de quest_flag_set_or_send (8C177B24), la fonction que gryphon.cpp appelle à la mort du boss (phase 168).
En ligne, elle envoie aussi le drapeau au serveur. Appel par le talon d'appel_local (rien sur le disque). Le combat lui-même n'est pas joué :
seul, le banc de gryphon367 ne touche pas le boss (il vole presque tout le temps hors de portée)."""
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI)]
import appel_local as L  # noqa: E402

QUEST_FLAG_SET_OR_SEND = 0x8C177B24                       # @sym quest_flag_set_or_send (ext/enemy168/gryphon.cpp)
QUEST_FLAGS = 0x8C4EC1E0                                  # quest_flags[4][0x80], partie en cours
DIFFICULTE = 0x8C480EC0
GRYPHON = 0x52


def poses(p):
    """Drapeaux de la difficulté courante."""
    d = p.r32(DIFFICULTE)
    b = p.lire(QUEST_FLAGS + 0x80 * d, 0x80)
    return {i for i in range(0x400) if b[i >> 3] >> (7 - (i & 7)) & 1}


def poser(p, flag=GRYPHON):
    """Appelle la fonction du jeu ; rend (avant, après) pour ce drapeau."""
    avant = flag in poses(p)
    L.installer(p)
    try:
        L.appeler(p, QUEST_FLAG_SET_OR_SEND, flag)
    finally:
        L.retirer(p)
    p.images(60)
    return avant, flag in poses(p)
