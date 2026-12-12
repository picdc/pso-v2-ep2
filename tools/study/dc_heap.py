#!/usr/bin/env python3
"""Occupation du tas Shinobi (syMalloc, « malloc9 ») et des THeap dans un vidage RAM DC.

Usage : python3 -I tools/study/dc_heap.py VIDAGE.bin [VIDAGE2.bin ...] [--blocks N] [--tsv]

Faits du code (pso-v2-decomp, build/src/sdk/shinobi.c et docs/arch/10-moteur.md) :
- syMallocInit(8C5DDC20, 0xA223E0) ; unités de 32 octets ; en-tête {next, units} de 32 octets ;
  liste libre circulaire triée par adresse, sentinelle sygMallocBase (8C57820C), curseur
  sygMallocFreep (8C57822C) ; malloc découpe la fin du premier bloc libre assez grand.
- THeap (0xC) : head +0 (bloc d'en-tête), align +8 ; bloc {next, size} de 8 octets.
  obj_heap 8C4EA2E0 (0x60000), alt_heap 8C4EA2E4 (0x10000), async_file_reader_heap 8C477C08 (0x4000).
"""
import struct
import sys

BASE = 0x8C000000
HEAP0, HEAPN = 0x8C5DDC20, 0x8C5DDC20 + 0xA223E0
SENT, FREEP = 0x8C57820C, 0x8C57822C
GL = {
    'current_floor': 0x8C45C904,
    'quest_floor_maps_active': 0x8C527F44,
}
THEAPS = {'obj_heap': (0x8C4EA2E0, 0x60000), 'alt_heap': (0x8C4EA2E4, 0x10000),
          'async_file_reader_heap': (0x8C477C08, 0x4000)}
KNOWN = {  # pointeurs globaux vers des blocs syMalloc (symbols/globals.csv)
    0x8C42D614: 'nj_matrix_stack', 0x8C480080: 'game_system_buffer', 0x8C42D660: 'nj_texture_buffer',
    0x8C42D670: 'nj_shape_buffer', 0x8C42D664: 'node_matrix_buffer', 0x8C4737E4: 'bml_tmp_buffer',
    0x8C428164: 'vmu_work',
}


class Ram:
    def __init__(self, path):
        self.b = open(path, 'rb').read()

    def u32(self, a):
        return struct.unpack_from('<I', self.b, a - BASE)[0]

    def s32(self, a):
        return struct.unpack_from('<i', self.b, a - BASE)[0]


def free_list(r):
    out, p, n = [], r.u32(SENT), 0
    while p != SENT and n < 100000:
        out.append((p, r.u32(p + 4) * 32))
        p = r.u32(p)
        n += 1
    return out


def walk(r):
    """Parcours physique des blocs ; rend [(adresse, taille, libre)]."""
    free = dict(free_list(r))
    blocks, p = [], HEAP0
    while p < HEAPN:
        units = r.u32(p + 4)
        if units == 0 or p + units * 32 > HEAPN + 32:
            blocks.append((p, HEAPN - p, None))  # incohérent : on s'arrête
            break
        blocks.append((p, units * 32, p in free))
        p += units * 32
    return blocks, free


def theap_stats(r, ptr_addr):
    h = r.u32(ptr_addr)
    if not (BASE <= h < BASE + 0x1000000):
        return None
    head, align = r.u32(h), r.u32(h + 8)
    tot = big = n = 0
    p = r.u32(head)
    seen = 0
    while p and seen < 100000 and BASE <= p < BASE + 0x1000000:
        sz = r.u32(p + 4)
        tot += sz
        big = max(big, sz)
        n += 1
        p = r.u32(p)
        seen += 1
    return {'objet': h, 'tête': head, 'libre': tot, 'plus grand libre': big, 'blocs libres': n}


def vram_free(r):
    """Mémoire de textures libre (VRAM), comme kmiFBgetfreemem 8C3BF980 (Kamui, njCalcTexture(0)).
    Rend (libre totale, plus grand bloc libre, petits VQ libres)."""
    def lst(head, flag):
        tot = big = 0
        p = r.u32(head)
        n = 0
        while p and n < 100000:
            if not (flag and (struct.unpack_from('<H', r.b, p - BASE)[0] & 4)):
                sz = r.s32(p + 0x10)
                tot += sz
                big = max(big, sz)
            p = r.u32(p + 8)
            n += 1
        return tot, big
    a = [lst(0x8C410800, False), lst(0x8C4107F8, True), lst(0x8C410814, False), lst(0x8C41080C, True)]
    small = 0
    p, n = r.u32(0x8C410820), 0
    T = {0x1000: (0x90, 16), 0x2000: (0xA0, 16), 0x3000: (0xC0, 16), 0x4000: (0xE0, 16),
         0x5000: (0x200, 8), 0x6000: (0x360, 4), 0x7000: (0x800, 2), 0x8000: (0xD60, 1)}
    while p and n < 100000:
        sz, k = T.get(struct.unpack_from('<H', r.b, p - BASE)[0] & 0xF000, (0, 0))
        small += sum(sz for i in range(k) if r.u32(p + 0xC + 4 * i) == 0)
        p = r.u32(p + 4)
        n += 1
    return sum(x[0] for x in a) + small, max(x[1] for x in a), small


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    nb = 0
    if '--blocks' in sys.argv:
        nb = int(sys.argv[sys.argv.index('--blocks') + 1])
        args = [a for a in args if a != str(nb)]
    tsv = '--tsv' in sys.argv
    if tsv:
        print('vidage\tétage\tquête\tutilisé\tlibre\tplus_grand_libre\tblocs_libres\tobj_heap_libre\talt_heap_libre\tvram_tex_libre\tvram_plus_grand')
    for path in args:
        r = Ram(path)
        blocks, free = walk(r)
        used = sum(s for _, s, f in blocks if f is False)
        fr = sum(free.values())
        big = max(free.values()) if free else 0
        th = {k: theap_stats(r, a) for k, (a, _) in THEAPS.items()}
        floor = r.s32(GL['current_floor'])
        q = r.s32(GL['quest_floor_maps_active'])
        name = path.rsplit('/', 1)[-1]
        vf = vram_free(r)
        if tsv:
            print('\t'.join(map(str, [name, floor, q, used, fr, big, len(free),
                                      th['obj_heap']['libre'] if th['obj_heap'] else '',
                                      th['alt_heap']['libre'] if th['alt_heap'] else '', vf[0], vf[1]])))
            continue
        print('== %s : étage %d, quête %d' % (name, floor, q))
        print('  tas syMalloc %08X..%08X (%d o) : %d blocs, utilisé %d, libre %d (%d blocs), plus grand libre %d'
              % (HEAP0, HEAPN, HEAPN - HEAP0, len(blocks), used, fr, len(free), big))
        print('  VRAM textures libre %d (plus grand %d, petits VQ %d) ; au démarrage _nj_tex_max_free_size = %d'
              % (vf + (r.u32(0x8C58CAC8),)))
        bad = [b for b in blocks if b[2] is None]
        if bad:
            print('  ! parcours interrompu en %08X' % bad[0][0])
        for k, v in th.items():
            print('  %s : %s' % (k, v))
        kn = {}
        for a, nm in KNOWN.items():
            kn[r.u32(a) - 32] = nm
        if nb:
            for a, s, f in sorted(blocks, key=lambda x: -x[1])[:nb]:
                print('    %08X %9d %s %s' % (a, s, 'libre' if f else 'pris', kn.get(a, '')))


if __name__ == '__main__':
    main()
