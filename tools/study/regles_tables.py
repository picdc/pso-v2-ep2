#!/usr/bin/env python3
"""Compare les tables d'équilibrage : Ver.2 d'origine (tables de newserv), disque DC, disque GC.

Usage : python3 tools/study/regles_tables.py DOSSIER_PSO_DC BASEROM DOSSIER_FILES_GC TABLES_NEWSERV
N'affiche que des comptes et des rapports. Aucune donnée n'est écrite. Doc : docs/20-regles-gc.md.
"""
import collections
import json
import os
import re
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from convert import itempmt, prs  # noqa: E402

STATS = ['ATP', 'MST', 'EVP', 'HP', 'DFP', 'ATA', 'LCK', 'ESP', 'portee', 'recul', 'niveau', 'EXP', 'mesetas']
ARME = dict(ATPMin='atp_min', ATPMax='atp_max', ATPRequired='atp_req', MSTRequired='mst_req',
            ATARequired='ata_req', MaxGrind='max_grind', ATA='ata', Special='special', UsabilityFlags='usability')
ARMURE = dict(DFP='dfp', EVP='evp', UsabilityFlags='usability', RequiredLevel='level',
              EFR='efr', ETH='eth', EIC='eic', EDK='edk', ELT='elt')
FAMILLES = [('armes', '00', ARME), ('armures', '0101', ARMURE), ('boucliers', '0102', ARMURE),
            ('unites', '0103', dict(Stat='stat', StatAmount='amount')),
            ('outils', '03', dict(Amount='amount', Tech='tech', Cost='cost'))]


def lire(p):
    with open(p, 'rb') as f:
        return f.read()


def table(dossier, nom):
    """JSON étendu de newserv : commentaires // et nombres hexadécimaux."""
    t = open(os.path.join(dossier, nom), encoding='utf-8').read()
    t = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*', lambda m: m.group(1) or '', t)
    t = re.sub(r'("(?:\\.|[^"\\])*")|(-?)\b0x([0-9A-Fa-f]+)',
               lambda m: m.group(1) or m.group(2) + str(int(m.group(3), 16)), t)
    t = re.sub(r'("(?:\\.|[^"\\])*")|,(\s*[\]}])', lambda m: m.group(1) or m.group(2), t)
    return json.loads(t)


def monstres(dc, gc):
    """BattleParamEntry : petit-boutiste des DEUX côtés ; 4 difficultés de 0x60 lignes de 0x24."""
    for nom in ('BattleParamEntry.dat', 'BattleParamEntry_on.dat'):
        a, b = lire(os.path.join(dc, nom.upper())), lire(os.path.join(gc, nom))
        for dif in range(4):
            r = collections.defaultdict(list)
            for i in range(0x60):
                x, y = (struct.unpack_from('<8H2f3I', t, (dif * 0x60 + i) * 0x24) for t in (a, b))
                for n, u, v in zip(STATS, x, y):
                    if u and v and u != v:
                        r[n].append(v / u)
            print(nom, 'difficulte', dif, {n: (len(v), round(sum(v) / len(v), 2)) for n, v in r.items()
                                           if n in ('ATP', 'HP', 'DFP', 'EVP', 'ATA', 'EXP')})


def chance(v):
    return min(1.0, (2 << max((v >> 3) - 4, 0)) * ((v & 7) + 7) / 2 ** 32) if v else 0.0


def rares(dc, gc):
    """ItemRT : 0x65 lignes de 4 octets (chance, code). Rapport GC/DC de la chance, par difficulté."""
    a, g = lire(os.path.join(dc, 'ITEMRT.AFS')), lire(os.path.join(gc, 'itemrt.gsl'))
    fichiers = {}
    for o in range(0, 0x3000, 48):
        n = g[o:o + 32].rstrip(b'\0').decode('latin1')
        if n:
            fichiers[n] = struct.unpack_from('>I', g, o + 32)[0] * 2048
    for d, lettre in enumerate('nhvu'):
        r, meme = [], 0
        for s in range(10):
            oa, og = struct.unpack_from('<I', a, 8 + 8 * (d * 10 + s))[0], fichiers[f'ItemRT{lettre}{s}.rel']
            for i in range(0x65):
                x, y = a[oa + 4 * i:oa + 4 * i + 4], g[og + 4 * i:og + 4 * i + 4]
                if x[0] and y[0]:
                    r.append(chance(y[0]) / chance(x[0]))
                    meme += x[1:] == y[1:]
        r.sort()
        print('rares, difficulte', d, 'lignes communes', len(r), 'meme objet', meme, 'rapport median', round(r[len(r) // 2], 2))


def objets(dc, ns):
    """ItemPMT du disque DC contre celui d'origine et celui du GC."""
    m = itempmt.parse(prs.decompress(lire(os.path.join(dc, 'ITEMPMT.PRS'))), False)
    v2 = table(ns, 'item-parameter-table-dc-v2.json')['Items']
    v3 = table(ns, 'item-parameter-table-gc-v3.json')['Items']
    for nom, pre, champs in FAMILLES:
        n = disque = gc = 0
        for k, v in v2.items():
            if not k.startswith(pre):
                continue
            h = int(k[:2], 16)
            t, r, i = (('weapon', int(k[2:4], 16), int(k[4:], 16)) if h == 0 else
                       ('tool', int(k[2:4], 16), int(k[4:], 16)) if h == 3 else
                       ('unit', 0, int(k[4:], 16)) if k[2:4] == '03' else ('armor', int(k[2:4]) - 1, int(k[4:], 16)))
            if r >= len(m.refs[t]) or i >= m.refs[t][r][0]:
                continue
            e = m.pools[t][m.refs[t][r][1] + i]
            n += 1
            disque += any(v[q] != e[f] for q, f in champs.items() if q in v)
            gc += k in v3 and any(v3[k].get(q) != v[q] for q in champs if q in v)
        print(nom, n, ': changes par le disque', disque, '| par le GC', gc)


def niveaux(rom, ns):
    """Gains par niveau du disque (8C32A148) contre la table d'origine."""
    t = table(ns, 'level-table-v1-v2.json')['LevelDeltas']
    b = lire(rom)
    for c in range(9):
        e = [struct.unpack_from('<8BI', b, 0x32A148 + c * 0x960 + 12 * k) for k in range(200)]
        d = sum([x[k] for k in ('ATP', 'MST', 'EVP', 'HP', 'DFP', 'ATA')] + [x['EXP']] != list(y[:6]) + [y[8]]
                for x, y in zip(t[c], e))
        print('classe', c, 'lignes differentes de l\'origine', d)


if __name__ == '__main__':
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    dc, rom, gc, ns = sys.argv[1:]
    monstres(dc, gc)
    rares(dc, gc)
    objets(dc, ns)
    niveaux(rom, ns)
