#!/usr/bin/env python3
"""Modèle statique de la mémoire d'une zone DC (tas syMalloc, VRAM de textures), d'origine ou convertie.

Usage :
  python3 -I tools/study/zone_model.py dc PSO_DC/ [--tsv]
      zones d'origine du DC (SCENE/ et GSL_*.GSL de la piste 2 extraite)
  python3 -I tools/study/zone_model.py conv CARTES_CONVERTIES/ GSL_CONVERTIES/ [BOSS_CONVERTIS/]
      zones Ep2 converties (sorties de `cli.py map` et `cli.py conv`, brouillon de la phase 151)

Pic = pointe passagère du chargement (d.rel lu en entier, PVM > 0x40000), voir transient().
Tas d'une zone = fichiers de carte gardés (n.rel, c.rel, t.rel, r.rel, .tam, ciel S.NJ/S.NJM),
  chacun arrondi à 32 octets + en-tête syMalloc de 32 octets
  + tampon de compilation du d.rel (DC : area_direct_compile_buffer_sizes 8C28FC28 ; converti :
    compilation estimée par maps.direct_compile_size_drel)
  + contenu « tas » de la GSL de zone (gsl_census : modèles BML, .rel, .bin…)
  + fichiers seuls des boss (DC_BOSS, CONV_BOSS : la colonne « gsl » les inclut).
VRAM = texels du PVM de la carte et du ciel + textures de la GSL (et des fichiers de boss).
On garde, par zone, la variante de carte la plus lourde.
"""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import gsl_census  # noqa: E402
from convert import maps  # noqa: E402

# area_direct_compile_buffer_sizes (8C28FC28, u32[18]), lu dans decomp/dumps/pso-ram.bin
DBUF = [0x93000, 0xE5000, 0xF1000, 0x90000, 0x98000, 0x136B00, 0x114000, 0x110000, 0xB5000, 0x100000,
        0x100000, 0x1A000, 0x100000, 0x100000, 0x54000, 0x30000, 0x138000, 0x138000]
DC_AREAS = [  # (n°, nom, préfixes de carte, GSL, PVM de carte)
    (0x0, 'CITY', ['MAP_CITY00_00'], 'GSL_CITY.GSL', ['MAP_CITY00']),
    (0x1, 'FOREST01', ['MAP_FOREST01'], 'GSL_FOREST01.GSL', ['MAP_FOREST01']),
    (0x2, 'FOREST02', ['MAP_FOREST02'], 'GSL_FOREST02.GSL', ['MAP_FOREST02']),
    (0x3, 'CAVE1', ['MAP_CAVE01_0%d' % i for i in range(6)], 'GSL_CAVE01.GSL', ['MAP_CAVE01']),
    (0x4, 'CAVE2', ['MAP_CAVE02_0%d' % i for i in range(5)], 'GSL_CAVE02.GSL', ['MAP_CAVE02']),
    (0x5, 'CAVE3', ['MAP_CAVE03_0%d' % i for i in range(6)], 'GSL_CAVE03.GSL', ['MAP_CAVE03']),
    (0x6, 'MACHINE1', ['MAP_MACHINE01_0%d' % i for i in range(6)], 'GSL_MACHINE01.GSL', ['MAP_MACHINE01']),
    (0x7, 'MACHINE2', ['MAP_MACHINE02_0%d' % i for i in range(6)], 'GSL_MACHINE02.GSL', ['MAP_MACHINE02']),
    (0x8, 'ANCIENT1', ['MAP_ANCIENT01_0%d' % i for i in range(5)], 'GSL_ANCIENT01.GSL', ['MAP_ANCIENT01']),
    (0x9, 'ANCIENT2', ['MAP_ANCIENT02_0%d' % i for i in range(5)], 'GSL_ANCIENT02.GSL', ['MAP_ANCIENT02']),
    (0xA, 'ANCIENT3', ['MAP_ANCIENT03_0%d' % i for i in range(5)], 'GSL_ANCIENT03.GSL', ['MAP_ANCIENT03']),
    (0xB, 'BOSS01', ['MAP_BOSS01'], None, ['MAP_BOSS01']),
    (0xC, 'BOSS02', ['MAP_BOSS02'], None, ['MAP_BOSS02']),
    (0xD, 'BOSS03', ['MAP_BOSS03'], None, ['MAP_BOSS03']),
    (0xE, 'BOSS04', ['MAP_DARKFALZ00'], None, ['MAP_DARKFALZ00']),
    (0x10, 'VERSUS1', ['MAP_VS01_0%d' % i for i in range(3)], 'GSL_VERSUS01.GSL', ['MAP_VS01']),
    (0x11, 'VERSUS2', ['MAP_VS02_0%d' % i for i in range(3)], 'GSL_VERSUS02.GSL', ['MAP_VS02']),
]
# Zones Ep2 du GC (table de création 804991A8 et table des GSL 8049CF08 de PsoV3.dol) : n°, GSL, cartes
GC_AREAS = [
    (0x12, 'labo', 'gsl_labo', ['map_labo00_00']),
    (0x13, 'ruins01 (Temple α)', 'gsl_ruins01', ['map_ruins01_0%d' % i for i in range(3)]),
    (0x14, 'ruins02 (Temple β)', 'gsl_ruins01', ['map_ruins02_0%d' % i for i in range(3)]),
    (0x15, 'space01 (Vaisseau α)', 'gsl_space01', ['map_space01_0%d' % i for i in range(3)]),
    (0x16, 'space02 (Vaisseau β)', 'gsl_space01', ['map_space02_0%d' % i for i in range(3)]),
    (0x17, 'jungle01', 'gsl_jungle01', ['map_jungle01_00']),
    (0x18, 'jungle02', 'gsl_jungle02', ['map_jungle02_00']),
    (0x19, 'jungle03', 'gsl_jungle03', ['map_jungle03_00']),
    (0x1A, 'jungle04', 'gsl_jungle04', ['map_jungle04_0%d' % i for i in range(3)]),
    (0x1B, 'jungle05', 'gsl_jungle05', ['map_jungle05_00']),
    (0x1C, 'seabed01', 'gsl_seabed01', ['map_seabed01_0%d' % i for i in range(3)]),
    (0x1D, 'seabed02', 'gsl_seabed02', ['map_seabed02_0%d' % i for i in range(3)]),
    (0x1E, 'boss05 (Gal Gryphon)', None, ['map_boss05']),
    (0x1F, 'boss06 (Olga Flow)', None, ['map_boss06']),
    (0x20, 'boss07 (Barba Ray)', None, ['map_boss07']),
    (0x21, 'boss08 (Gol Dragon)', None, ['map_boss08']),
    (0x22, 'jungle06', 'gsl_jungle06', ['map_jungle06_00']),
    (0x23, 'jungle07', 'gsl_jungle07', ['map_jungle07_0%d' % i for i in range(5)]),
]

# Fichiers seuls des boss (pas de GSL) : modèles au tas, textures en VRAM
DC_BOSS = {0xB: ['BM_BOSS1_DRAGON.BML', 'BM_OBJ_BOSS1_COMMON.BML', 'OBJ_BOSS1_COMMON.PVM'],
           0xC: ['BM_BOSS2_DE_ROL_LE.BML', 'BM_OBJ_BOSS2_COMMON.BML', 'OBJ_BOSS2_COMMON.PVM'],
           0xD: ['BM_BOSS3_VOLOPT.BML', 'BM_BOSS3_VOLOPT_CAM.BML', 'BM_BOSS3_VOLOPT_CAM2.BML'],
           0xE: ['DARKFALZ_DAT.BML', 'DARKFALZ_CAM.BML', 'BM_O_BOSS4.BML']}
CONV_BOSS = {0x1E: ['BM_BOSS5_GRYPHON.BML', 'BM_OBJ_BOSS5_COMMON.BML', 'OBJ_BOSS5_COMMON.PVM'],
             0x1F: ['BOSS06_PLOTFALZ_DAT.BML', 'BOSS06_TUBE_DAT.BML', 'BOSS06_TUBE_DAT.PVM'],
             0x20: ['BM_BOSS7_DE_ROL_LE_C.BML', 'BM_BOSS7_CRAWFISH.BML', 'BM_OBJ_BOSS7_COMMON.BML',
                    'OBJ_BOSS7_COMMON.PVM'],
             0x21: ['BM_BOSS8_DRAGON.BML', 'BM_OBJ_BOSS8_MONITOR.BML']}

HEAP_SUFFIXES = ('N.REL', 'C.REL', 'T.REL', 'R.REL', '.TAM', 'S.NJ', 'S.NJM')


def blk(n):
    return ((n + 31) & ~31) + 32 if n else 0


def size(p):
    return os.path.getsize(p) if os.path.exists(p) else 0


def map_heap(d, base):
    files = {s: size(os.path.join(d, base + s)) for s in HEAP_SUFFIXES}
    return sum(blk(v) for v in files.values()), files


def tex(d, names):
    v = 0
    for n in names:
        p = os.path.join(d, n)
        if os.path.exists(p):
            v += maps.pvm_texture_bytes(open(p, 'rb').read())
    return v


def transient(drels, pvms):
    """Pointe passagère du chargement : le d.rel est lu en entier dans un syMalloc pendant la compilation
    (scene_load_d_rel 8C030C34 environ, TScene.c) ; un PVM de plus de 0x40000 octets aussi
    (LoadPvmFileTls 8C1188F0), puis rendu."""
    c = [blk(size(p)) for p in drels]
    c += [blk(size(p)) for p in pvms if size(p) > 0x40000]
    return max(c) if c else 0


_gsl_cache = {}


def loose_mem(d, names):
    h = v = 0
    for n in names:
        p = os.path.join(d, n)
        if os.path.exists(p):
            a, b = gsl_mem(p)
            h += a
            v += b
    return h, v


def gsl_mem(p):
    if p not in _gsl_cache:
        if p and os.path.exists(p):
            n, H, V, _ = gsl_census.census(p)
            _gsl_cache[p] = (sum(H.values()), V)
        else:
            _gsl_cache[p] = (0, 0)
    return _gsl_cache[p]


def dc_zones(pso):
    scene = os.path.join(pso, 'SCENE')
    out = []
    for n, name, bases, g, pvms in DC_AREAS:
        best = None
        for b in bases:
            h, f = map_heap(scene, b)
            if not f['N.REL']:
                continue
            if best is None or h > best[1]:
                best = (b, h, f)
        gh, gv = gsl_mem(os.path.join(pso, g) if g else None)
        bh, bv = loose_mem(pso, DC_BOSS.get(n, []))
        gh, gv = gh + bh, gv + bv
        vt = tex(scene, [p + '.PVM' for p in pvms] + [p + 'S.PVM' for p in pvms] + [best[0] + 'S.PVM'])
        pic = transient([os.path.join(scene, best[0] + 'D.REL')],
                        [os.path.join(scene, p + '.PVM') for p in pvms])
        out.append({'pic': pic, 'n': n, 'zone': name, 'variante': best[0], 'carte': best[1], 'dbuf': blk(DBUF[n]),
                    'gsl': gh, 'tas': best[1] + blk(DBUF[n]) + gh, 'vram_carte': vt, 'vram_gsl': gv,
                    'vram': vt + gv, 'c.rel': best[2]['C.REL'], 'n.rel': best[2]['N.REL']})
    return out


def conv_zones(mdir, gdir, bdir=None):
    out = []
    for n, name, g, bases in GC_AREAS:
        best = None
        for b in bases:
            d = os.path.join(mdir, b)
            B = b.upper()
            if not os.path.exists(os.path.join(d, B + 'N.REL')):
                continue
            h, f = map_heap(d, B)
            dp = os.path.join(d, B + 'D.REL')
            comp = maps.direct_compile_size_drel(open(dp, 'rb').read()) if os.path.exists(dp) else 0
            pv = sorted(glob.glob(os.path.join(d, '*.PVM')))
            vt = tex(d, [os.path.basename(x) for x in pv])
            tot = h + blk(comp)
            pic = transient([dp], pv)
            if best is None or tot > best[1] + blk(best[3]):
                best = (b, h, f, comp, vt, pic)
        gp = os.path.join(gdir, 'GSL_%s_CONV.GSL' % g[4:].upper()) if g else None
        gh, gv = gsl_mem(gp)
        if bdir:
            bh, bv = loose_mem(bdir, CONV_BOSS.get(n, []))
            gh, gv = gh + bh, gv + bv
        if best is None:
            out.append({'n': n, 'zone': name, 'variante': '?'})
            continue
        out.append({'pic': best[5], 'n': n, 'zone': name, 'variante': best[0], 'carte': best[1], 'dbuf': blk(best[3]),
                    'gsl': gh, 'tas': best[1] + blk(best[3]) + gh, 'vram_carte': best[4], 'vram_gsl': gv,
                    'vram': best[4] + gv, 'c.rel': best[2]['C.REL'], 'n.rel': best[2]['N.REL']})
    return out


COLS = ['n', 'zone', 'variante', 'n.rel', 'c.rel', 'carte', 'dbuf', 'gsl', 'tas', 'pic', 'vram_carte', 'vram_gsl', 'vram']


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    rows = dc_zones(a[1]) if a[0] == 'dc' else conv_zones(a[1], a[2], a[3] if len(a) > 3 else None)
    print('\t'.join(COLS))
    for r in rows:
        print('\t'.join(('0x%X' % r[c]) if c == 'n' else str(r.get(c, '')) for c in COLS))


if __name__ == '__main__':
    main()
