#!/usr/bin/env python3
"""Carte mémoire de PSO Ep1&2 GC (PsoV3.dol, GPOP8P) comparée au DC.

Usage : python3 -I tools/study/gc_layout.py disc/extract/files/PsoV3.dol [ArenaHi]

Sections lues dans l'en-tête DOL. Le reste suit l'init 8000FB58 (C décompilé hors dépôt) :
  arène basse = 0x805EF480 (OSInit 8036E68C : valeur par défaut si l'amorce n'en donne pas) ;
  2 XFB de ((fbWidth+15)&~15) × xfbHeight × 2 (rendermode 804808C0, lu ici) ;
  FIFO GX 0x40000 ; OSInitAlloc(…, ArenaHi, 2) ;
  tas de textures 0x518000 (OSCreateHeap dans 803DBB04 ; OSAllocFromHeap par 803D9CA4, taille
  calculée par 803D9C4C = taille de texture GX) ;
  tas xmalloc (OSCreateHeap dans 803DD2F4) jusqu'à ArenaHi.
ArenaHi : mot 0x80000034 de l'amorce, 0x81700000 par défaut dans OSInit (argument pour un autre choix).
"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'match'))
from gcfeat import Dol  # noqa: E402

# Réservations ARAM du jeu (allocateur ARAM 8037DCB4, pile simple, appelants lus dans le C décompilé)
ARAM = [
    ('802272xx (init du son, 80227xxx)', 0xC00000, 'MusyX : échantillons des bruitages (803B9644(…, 0xC00000))'),
    ('8020DDBC', 0x100000, 'placements par étage (entrées 0x44/0x48) copiés en ARAM, rapatriés par 8001D718'),
    ('802A7538', None, 'PlyMotionData.rlc (1 491 904 o) en ARAM, lu par morceaux (802A74C4 -> 8001D550)'),
    ('8025E31C', None, 'Ask_n.dic (686 080 o), dictionnaire de saisie'),
    ('8032C5B0', 0x80000, 'tampon de sauvegarde générique (8032C43C écrit, 8032C37C relit)'),
]


def main():
    d = Dol(sys.argv[1])
    hi = int(sys.argv[2], 0) if len(sys.argv) > 2 else 0x81700000
    text = sum(s for t, _, _, s in d.secs if t)
    data = sum(s for t, _, _, s in d.secs if not t)
    bss_a, bss_n = struct.unpack('>2I', d.raw[0xD8:0xE0])
    print('DOL : texte %d o, données %d o, bss %#x + %d o' % (text, data, bss_a, bss_n))
    rm = d.read(0x804808C0, 0x10)
    fbw, xfbh = struct.unpack_from('>H', rm, 4)[0], struct.unpack_from('>H', rm, 8)[0]
    xfb = ((fbw + 15) & ~15) * xfbh * 2
    lo = 0x805EF480
    a = (lo + 0x1F) & ~0x1F
    lay = [('XFB 1', a, xfb), ('XFB 2', a + xfb, xfb), ('FIFO GX', a + 2 * xfb, 0x40000)]
    h0 = (a + 2 * xfb + 0x40000 + 2 * 0xC + 0x1F) & ~0x1F   # OSInitAlloc : 2 descripteurs de tas
    lay.append(('tas de textures', h0, 0x518000))
    lay.append(('tas xmalloc', h0 + 0x518000, hi - (h0 + 0x518000)))
    print('rendermode : fbWidth %d, xfbHeight %d -> XFB %d o' % (fbw, xfbh, xfb))
    for n, s, z in lay:
        print('  %-16s %08X..%08X  %9d o  (%.2f Mio)' % (n, s, s + z, z, z / 1048576))
    print('ARAM (16 Mio ; 0x4000 réservés par l\'OS) :')
    for src, sz, what in ARAM:
        print('  %-34s %s  %s' % (src, ('%9d' % sz) if sz else '   taille', what))


if __name__ == '__main__':
    main()
