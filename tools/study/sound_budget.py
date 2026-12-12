#!/usr/bin/env python3
"""Budget de RAM son (AICA, 2 Mo) : banques de zone DC mesurées, jeux de sons GC Ep2 estimés.

Usage : python3 -I tools/study/sound_budget.py PSO_DC/ GC_FILES/

DC : chaque SE_*.MLT ; partie commune = tout sauf SOSB 3 et 4 ; place des banques de zone =
0x200000 - (fin AICA - SOSB 3 - SOSB 4) (fin de RAM son supposée libre, docs/10-sons.md §6).
GC : jeux de sons de PsoV3.dol (musyx.GameTables) ; banques 3, 4 et 6 du jeu ; échantillons distincts
(durée = nsamples / rate) ; taille ADPCM AICA estimée = durée × fréquence / 2 (4 bits par échantillon),
à 22 050 Hz (fréquence des modèles DC) et à 11 025 Hz. Étalonnage : jeu 2 (forêt) contre SE_FOREST1.MLT.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from convert import mlt, musyx  # noqa: E402


def dc_banks(pso):
    out = []
    for f in sorted(os.listdir(pso)):
        if not (f.startswith('SE_') and f.endswith('.MLT')):
            continue
        m = mlt.parse(open(os.path.join(pso, f), 'rb').read())
        end = max(u.aica_addr + u.aica_size for u in m.units)
        zb = sum(u.aica_size for u in m.units if u.tag == 'SOSB' and u.bank in (3, 4))
        out.append((f, end, zb, end - zb, 0x200000 - (end - zb)))
    return out


def gc_sets(files):
    groups = musyx.read_sound_bin(open(os.path.join(files, 'sound.bin'), 'rb').read())
    gt = musyx.GameTables(open(os.path.join(files, 'PsoV3.dol'), 'rb').read())
    out = []
    for i in range(len(gt.set_groups)):
        zones = [z for z, s in enumerate(gt.area_set) if s == i]
        if not zones:
            continue
        seen, dur = set(), 0.0
        for bank in (3, 4, 6):
            r = gt.bank_range(bank, i)
            if not r:
                continue
            for sid in range(r[0], r[1] + 1):
                res = musyx.resolve(groups, sid)
                if not res or not res[2]:
                    continue
                g = res[0]
                for sm_id in res[2]:
                    key = (g.index, sm_id)
                    if key in seen or sm_id not in g.samples:
                        continue
                    seen.add(key)
                    sm = g.samples[sm_id]
                    dur += sm.nsamples / sm.rate
        out.append((i, zones, len(seen), dur, int(dur * 22050 / 2), int(dur * 11025 / 2)))
    return out


def main():
    pso, files = sys.argv[1], sys.argv[2]
    print('== DC : banques de zone (SOSB 3+4) et place disponible')
    print('MLT\tfin_AICA\tbanques_3_4\tcommun\tplace_zone_jusqu_a_2Mo')
    for r in dc_banks(pso):
        print('%s\t%#x\t%d\t%d\t%d' % r)
    print('== GC : jeux de sons (banques 3, 4, 6), estimation ADPCM')
    print('jeu\tzones\téchantillons\tdurée_s\tADPCM_22k\tADPCM_11k')
    for i, z, n, d, a, b in gc_sets(files):
        print('%d\t%s\t%d\t%.1f\t%d\t%d' % (i, ','.join(map(str, z)), n, d, a, b))


if __name__ == '__main__':
    main()
