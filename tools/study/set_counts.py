#!/usr/bin/env python3
"""Nombre d'entrées de placement (ennemis e.dat 0x48, objets o.dat 0x44) par zone, DC et GC.

Usage : python3 -I tools/study/set_counts.py PSO_DC/SET GC_FILES/ [--tsv]

DC : fichiers MAP_<zone>_<v>_<w>E.DAT / O.DAT du dossier SET de la piste 2.
GC : entrées de gsl_set_enemy.gsl et gsl_set_object.gsl (map_<zone>[_v][_w][_off]e.dat).
Par zone (préfixe map_<nom>), on garde le plus grand fichier (variante la plus peuplée) ; les variantes
« _off » (hors ligne) et en ligne sont toutes comptées. Capacités DC (docs/arch/35-cartes.md §5) :
map_enemy_sets 0x5A8 entrées, map_object_sets 0xBA0 entrées, pour tous les étages de la partie.
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from convert import gsl  # noqa: E402

RX = re.compile(r'^(map_[a-z]+\d*)(?:[_a-z0-9]*?)(e|o)(?:_[a-z0-9]+)?\.dat$')


def zone_key(name):
    n = name.lower()
    m = RX.match(n)
    if not m:
        return None, None
    return m.group(1), m.group(2)


def add(T, name, size):
    z, k = zone_key(name)
    if z is None or 'city' in z and '_c1' in name.lower():
        return
    rec = 0x48 if k == 'e' else 0x44
    T.setdefault(z, {'e': 0, 'o': 0})
    T[z][k] = max(T[z][k], size // rec)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    D, G = {}, {}
    for f in os.listdir(a[0]):
        add(D, f, os.path.getsize(os.path.join(a[0], f)))
    for g in ('gsl_set_enemy.gsl', 'gsl_set_object.gsl'):
        for e in gsl.read(open(os.path.join(a[1], g), 'rb').read()):
            add(G, e.name, len(e.payload()))
    print('côté\tzone\tennemis_max\tobjets_max')
    for side, T in (('DC', D), ('GC', G)):
        for z in sorted(T):
            print('%s\t%s\t%d\t%d' % (side, z, T[z]['e'], T[z]['o']))


if __name__ == '__main__':
    main()
