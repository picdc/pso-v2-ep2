"""Study for docs/19 (PSO GC on Dreamcast): how much of PsoV3.dol is already covered by the DC source, how much differs,
and where the game touches the GameCube hardware or SDK.

Usage: python3 -I tools/study/portage_inverse.py MAIN_REPO [--tsv OUT]
MAIN_REPO: checkout holding disc/extract and decomp/ (links). Only names, addresses and sizes are printed.
"""
import collections
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'match'))
import dcfeat  # noqa: E402
import gcfeat  # noqa: E402

ROOT = sys.argv[1]
OUT = sys.argv[sys.argv.index('--tsv') + 1] if '--tsv' in sys.argv else None
AN = os.path.join(HERE, '..', '..', 'analysis')
LO, HI = gcfeat.GAME_TEXT


def tsv(name):
    with open(os.path.join(AN, name), encoding='utf-8') as f:
        h = next(f).rstrip('\n').split('\t')
        return [dict(zip(h, l.rstrip('\n').split('\t'))) for l in f]


dol, gf, ge = gcfeat.load(os.path.join(ROOT, 'disc/extract/files/PsoV3.dol'), os.path.join(AN, 'gc-functions.tsv'))
exe, df, de = dcfeat.load(os.path.join(ROOT, 'decomp/build/disc/dp_address.dec'), os.path.join(ROOT, 'decomp/symbols/functions.csv'))
pair = {int(r['gc_addr'], 16): int(r['dc_addr'], 16) for r in tsv('gc-dc-match.tsv')}
back = set(pair.values())
game = {a: v for a, v in gf.items() if LO <= a < HI}
dgame = {a: v for a, v in df.items() if dcfeat.GAME_TEXT[0] <= a < dcfeat.GAME_TEXT[1]}


def words(a, n):
    b = dol.read(a, n // 4 * 4)
    return struct.unpack('>%dI' % (len(b) // 4), b) if b else ()


def overlap(x, y):
    n = max(sum(x.values()), sum(y.values()))
    return (sum((x & y).values()) / n if n else None), n


kind, score = {}, {}
for g, d in pair.items():
    if g not in ge or d not in de:
        continue
    gc = collections.Counter(pair[v] for k, v in ge[g]['refs'] if k == 'C' and v in pair)
    new = sum(1 for k, v in ge[g]['refs'] if k == 'C' and v not in pair and LO <= v < HI)
    dc = collections.Counter(v for k, v in de[d]['refs'] if k == 'C' and v in back)
    gk = set(round(v, 4) for k, v in ge[g]['refs'] if k == 'K' and abs(v) not in (0, 1, 0.5, 2))
    dk = set(round(v, 4) for k, v in de[d]['refs'] if k == 'K' and abs(v) not in (0, 1, 0.5, 2))
    s, n = overlap(gc, dc)
    sk = len(gk & dk) / max(len(gk), len(dk)) if gk or dk else None
    parts = [x for x in (s, sk) if x is not None]
    ratio = gf[g][0] / max(1, df[d][0])
    if not parts:
        kind[g] = 'courte, sans preuve' if gf[g][0] <= 128 else 'sans preuve'
    else:
        m = min(parts)
        kind[g] = ('concordante' if m >= .8 and new <= 1 and ratio < 2.6 else 'proche' if m >= .5 else 'remaniee')
    score[g] = (s, sk, new, ratio)

vt = collections.defaultdict(str)
own = {r['class']: r for r in tsv('gc-classes-propres.tsv')}
lone = [a for a in sorted(game) if a not in pair]
print('jeu GC : %d fonctions, %d octets ; appariees %d, %d octets' % (
    len(game), sum(v[0] for v in game.values()), len([a for a in pair if a in game]), sum(gf[a][0] for a in pair if a in game)))
c, b = collections.Counter(), collections.Counter()
for g, k in kind.items():
    c[k] += 1
    b[k] += gf[g][0]
for k, n in c.most_common():
    print('  paire %-22s %6d fonctions %9d octets' % (k, n, b[k]))

# unpaired GC functions: exact duplicates of each other, size classes, runs
norm, dup, dupb = {}, 0, 0
for a in lone:
    w = words(a, gf[a][0])
    key = tuple(x >> 16 if (x >> 26) != 18 else 18 for x in w)
    if key in norm:
        dup += 1
        dupb += gf[a][0]
    else:
        norm[key] = a
print('non appariees : %d, %d octets ; repetitions %d, %d octets' % (len(lone), sum(gf[a][0] for a in lone), dup, dupb))
for lo, hi in ((0, 16), (17, 64), (65, 256), (257, 1024), (1025, 10**6)):
    s = [gf[a][0] for a in lone if lo <= gf[a][0] <= hi]
    print('  taille %5d..%-7d %6d %9d' % (lo, hi, len(s), sum(s)))
runs, cur = [], []
for a in sorted(game):
    if a in pair:
        if cur:
            runs.append(cur)
        cur = []
    else:
        cur.append(a)
runs.append(cur)
for lo, hi in ((1, 3), (4, 10), (11, 40), (41, 10**6)):
    r = [x for x in runs if lo <= len(x) <= hi]
    print('  suites de %d..%d : %d suites, %d fonctions, %d octets' % (lo, hi, len(r), sum(map(len, r)), sum(gf[a][0] for x in r for a in x)))
print('classes propres GC : %d octets' % sum(int(r['octets_propres'] or 0) for r in own.values()))
dl = [a for a in dgame if a not in back]
print('DC non apparie : %d fonctions, %d octets' % (len(dl), sum(dgame[a][0] for a in dl)))

# hardware and SDK border
sdk, users, mmio, paired_single, cache = collections.Counter(), set(), set(), set(), set()
for a in game:
    for k, v in ge.get(a, {'refs': ()})['refs']:
        if k == 'C' and v >= HI:
            sdk[v] += 1
            users.add(a)
    for w in words(a, gf[a][0]):
        op, xo = w >> 26, (w >> 1) & 0x3FF
        if op == 15 and (w & 0xFFFF) in (0xCC00, 0xCC01) and not (w >> 16) & 31:
            mmio.add(a)
        if op == 4 and (w >> 1) & 31 in (10, 11, 12, 13, 14, 15, 18, 20, 21, 23, 24, 25, 26, 28, 29, 30, 31):
            paired_single.add(a)
        if op == 31 and xo in (54, 86, 470, 982, 1014):
            cache.add(a)
print('frontiere : %d fonctions du jeu appellent %d fonctions du SDK (%d octets)' % (len(users), len(sdk), sum(gf[a][0] for a in users)))
print('  acces direct 0xCC00xxxx/0xCC01xxxx : %d fonctions, %d octets, dont appariees %d' % (len(mmio), sum(gf[a][0] for a in mmio), len(mmio & set(pair))))
print('  calcul paired single : %d ; cache : %d' % (len(paired_single), len(cache)))
print('  union : %d fonctions, %d octets' % (len(users | mmio | paired_single), sum(gf[a][0] for a in users | mmio | paired_single)))
groups = collections.Counter()
for v, n in sdk.items():
    groups[hex(v >> 16)] += 1
print('  cibles par 64 Ko :', dict(sorted(groups.items())))
print('  plus citees :', [(hex(v), gf[v][1], n) for v, n in sdk.most_common(45)])
if OUT:
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('gc_addr\tgc_size\tname\tetat\tdc_addr\tfrontiere\n')
        for a in sorted(game):
            fr = ','.join(t for t, s in (('sdk', users), ('registres', mmio), ('ps', paired_single)) if a in s)
            f.write('%08X\t%d\t%s\t%s\t%s\t%s\n' % (a, gf[a][0], gf[a][1], kind.get(a, 'non appariee'), '%08X' % pair[a] if a in pair else '', fr))
