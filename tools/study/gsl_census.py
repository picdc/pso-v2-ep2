#!/usr/bin/env python3
"""Recensement mémoire d'archives GSL de zone (DC ou GC) : octets pour le tas et pour les textures.

Usage : python3 -I tools/study/gsl_census.py [--detail] [--tsv] ARCHIVE.gsl|FICHIER.bml|.pvm|.gvm [...]

Règle de classement (DC, docs/arch/11-fichiers.md et 12-rendu.md) :
- texture : PVM/GVM seuls et textures attachées aux entrées BML -> VRAM (DC) ; la lecture passe par
  le tampon temporaire de 0x40000 ou un syMalloc rendu après njLoadTexturePvmMemory ;
- tout le reste (modèles NJ/GJ des BML, .nj, .njm, .rel, .bin, .dat) -> tas, taille décompressée.
Textures DC : texels PVRT (en-têtes ôtés, maps.pvm_texture_bytes). Textures GC : texels GVRT
(gvr.level_size par niveau, mipmaps compris).
Le script lit des fichiers de disque : le lancer avec python3 -I, hors de disc/.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from convert import bml, gsl, gvr, maps, prs  # noqa: E402


def tex_bytes(data):
    if data[:4] == b'PVMH' or data[:4] == b'PVRT' or data[:4] == b'GBIX' and b'PVRT' in data[:0x20]:
        try:
            return maps.pvm_texture_bytes(data) if data[:4] == b'PVMH' else len(data) - 0x20
        except Exception:
            return len(data)
    if data[:4] == b'GVMH':
        try:
            arc = gvr.read_gvm(data)
            return sum(len(t.data) if hasattr(t, 'data') else 0 for t in arc.textures)
        except Exception:
            return len(data)
    return len(data)


def is_tex_name(n):
    n = n.lower()
    return n.endswith('.pvm') or n.endswith('.gvm') or n.endswith('.pvr') or n.endswith('.gvr') or n.endswith('.afs') and 'tex' in n


class _Loose:
    def __init__(self, name, data):
        self.name, self.data = name, data

    def payload(self):
        return self.data


def census(path, detail=False):
    raw = open(path, 'rb').read()
    if path.lower().endswith('.gsl'):
        ents = gsl.read(raw)
    else:  # fichier seul (BML, PVM, GVM… hors GSL, ex. boss)
        ents = [_Loose(os.path.basename(path), prs.decompress(raw) if path.lower().endswith('.prs') else raw)]
    H = {'bml modèles': 0, 'nj/gj': 0, 'njm': 0, 'rel': 0, 'autres': 0}
    V = 0
    rows = []
    for e in ents:
        d = e.payload()
        n = e.name.lower()
        h = v = 0
        if n.endswith('.bml'):
            try:
                arc = bml.read(d)
            except Exception:
                arc = None
            if arc:
                for be in arc.entries:
                    h += be.dsize or len(be.data)
                    if be.tex:
                        t = be.texture()
                        v += tex_bytes(t)
                H['bml modèles'] += h
            else:
                H['autres'] += len(d)
                h = len(d)
        elif is_tex_name(n):
            v = tex_bytes(d)
        elif n.endswith('.nj') or n.endswith('.gj') or n.endswith('.xj'):
            h = len(d)
            H['nj/gj'] += h
        elif n.endswith('.njm') or n.endswith('.gjm'):
            h = len(d)
            H['njm'] += h
        elif n.endswith('.rel'):
            h = len(d)
            H['rel'] += h
        else:
            h = len(d)
            H['autres'] += h
        V += v
        rows.append((e.name, h, v))
    return len(ents), H, V, rows


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    det = '--detail' in sys.argv
    tsv = '--tsv' in sys.argv
    if tsv:
        print('archive\tentrées\ttas_total\tbml_modèles\tnj_gj\tnjm\trel\tautres\ttextures')
    for p in args:
        n, H, V, rows = census(p, det)
        tot = sum(H.values())
        if tsv:
            print('%s\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d' % (os.path.basename(p), n, tot, H['bml modèles'], H['nj/gj'],
                                                          H['njm'], H['rel'], H['autres'], V))
        else:
            print('== %s : %d entrées, tas %d %s, textures %d' % (os.path.basename(p), n, tot, H, V))
        if det:
            for r in sorted(rows, key=lambda x: -(x[1] + x[2])):
                print('   %-32s tas %8d  tex %8d' % r)


if __name__ == '__main__':
    main()
