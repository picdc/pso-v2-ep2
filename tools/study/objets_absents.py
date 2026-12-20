#!/usr/bin/env python3
"""Objets d'Ep1&2 GameCube absents de la Ver.2 : sources et emplacements dans PsoV3.dol / ItemPMT.prs.

  python3 -I tools/study/objets_absents.py NEWSERV DISQUE_GC DECOMP CARTES QUETES SORTIE.tsv SORTIE.md

NEWSERV : dépôt newserv (system/tables). DISQUE_GC : disc/extract/files. DECOMP : C de l'export Ghidra (docs/05).
CARTES, QUETES : textes sortis de `newserv disassemble-free-map` et `disassemble-quest-script` (--gc-v3).
"""
import sys, os, re, glob, json, struct, collections, pathlib
from fractions import Fraction
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from convert import prs, itempmt, text

NS, GC, DEC, MAPS, QUETES, OUT_TSV, OUT_MD = sys.argv[1:8]
WEAPON_FUNCS, TOOL_FUNCS = 0x8049EFD8, 0x8049F280           # tables de fabriques (0xAA et 0x18 entrées)


def load(f):
    s = open(f'{NS}/system/tables/{f}').read()
    try:
        return json.loads(s)
    except ValueError:
        s = re.sub(r'^\s*//.*$', '', s, flags=re.M)
        s = re.sub(r'\s//[^"\n]*$', '', s, flags=re.M)
        s = re.sub(r'0x([0-9A-Fa-f]+)', lambda m: str(int(m[1], 16)), s)
        return json.loads(re.sub(r',(\s*[\]}])', r'\1', s))


norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
n2, n3 = load('names-v2.json'), load('names-v3.json')
P3 = load('item-parameter-table-gc-v3.json')
rare = load('rare-table-v3.json')['Normal']

# ------------------------------------------------------------------ exécutable
dol = open(f'{GC}/PsoV3.dol', 'rb').read()
SEC = list(zip(*(struct.unpack_from('>18I', dol, o) for o in (0, 0x48, 0x90))))


def u32(v):
    for o, a, s in SEC:
        if s and a <= v < a + s:
            return struct.unpack_from('>I', dol, o + v - a)[0]


FN = {}
for f in glob.glob(f'{DEC}/80*.c'):
    for m in re.split(r'(?m)^(?=// 80[0-9A-F]{6}  size)', open(f).read()):
        if m.startswith('// 80'):
            FN[int(m[3:11], 16)] = m
CARTES_CTOR = {'008C00': 0x802D5250, '008C01': 0x802D51F4, '008C02': 0x802D5198, '008C03': 0x802D50F0,
               '0093': 0x802D4D2C, '0096': 0x802D4B10, '00A4': 0x802D4BB0}        # aiguillage dans 802D56D8


def ctor_vt(creator, code):
    ct = CARTES_CTOR.get(code) or CARTES_CTOR.get(code[:4])
    if not ct:
        m = re.search(r'FUN_(\w{8})\(iVar1,DAT_805d25a4,param_1', FN.get(creator, ''))
        ct = int(m[1], 16) if m else None
    v = re.findall(r'vtable_(\w{8})', FN.get(ct, '')) if ct else []
    return (f'{ct:08X}' if ct else ''), (v[-1] if v else '')


# ------------------------------------------------------------------ table des objets du disque
raw = prs.decompress(open(f'{GC}/ItemPMT.prs', 'rb').read())
M = itempmt.parse(raw, True)
EU = {}
for t in itempmt.ITEM_TABLES:
    e = itempmt.entry_size(t, True)
    for cls, (c, s) in enumerate(M.refs[t]):
        for k in range(c):
            key = {'armor': (1, cls + 1, k), 'unit': (1, 3, k), 'mag': (2, k, 0), 'tool': (3, cls, k), 'weapon': (0, cls, k)}[t]
            EU['%02X%02X%02X' % key] = (M.extra[t + '_pool_start'] + (s + k) * e, M.pools[t][s + k])

# ------------------------------------------------------------------ tri : absents / variantes
RENOMMES = {'001700', '001B00', '004D00', '006C00', '008700', '010230', '010231', '010232', '030D04', '030D05'}
names2 = {norm(v) for v in n2.values()}
ABS, VAR = [], []
for c, v in n3.items():
    if v in ('????', 'Barrier') or c in RENOMMES or c not in EU:
        continue
    if c[:2] == '00' and 0x70 <= int(c[2:4], 16) <= 0x88:            # rang S : la Ver.2 n'a qu'une fiche par type
        continue
    if c in n2 and norm(n2[c]) == norm(v):
        continue
    if norm(v) not in names2:
        ABS.append(c)
    elif c[:4] not in ('0311', '0312', '030D') and c != '030B06':     # même objet, code déplacé
        VAR.append(c)
ALL = sorted(ABS + VAR)
SET = set(ALL)

# ------------------------------------------------------------------ zones
Z1 = [('forest01', 'Forêt 1', 'Forest1'), ('forest02', 'Forêt 2', 'Forest2'), ('cave01', 'Grottes 1', 'Cave1'),
      ('cave02', 'Grottes 2', 'Cave2'), ('cave03', 'Grottes 3', 'Cave3'), ('machine01', 'Mines 1', 'Mine1'),
      ('machine02', 'Mines 2', 'Mine2'), ('ancient01', 'Ruines 1', 'Ruins1'), ('ancient02', 'Ruines 2', 'Ruins2'),
      ('ancient03', 'Ruines 3', 'Ruins3')]
Z2 = [('ruins01', 'Temple VR α', 'VRTempleAlpha'), ('ruins02', 'Temple VR β', 'VRTempleBeta'),
      ('space01', 'Vaisseau VR α', 'VRSpaceshipAlpha'), ('space02', 'Vaisseau VR β', 'VRSpaceshipBeta'),
      ('jungle01', 'Zone de contrôle central', None), ('jungle02', 'Jungle Nord', 'JungleNorth'),
      ('jungle03', 'Jungle Est', 'JungleEast'), ('jungle04', 'Montagne', 'Mountain'), ('jungle05', 'Côte', 'Seaside'),
      ('seabed01', 'Fonds marins, haut', 'SeabedUpper'), ('seabed02', 'Fonds marins, bas', 'SeabedLower')]
CL = {'TObjEneMoja': 'HILDEBEAR HILDEBLUE', 'TObjEneBm3FlyNest': 'MOTHMANT',
      'TObjEneLappy': 'RAG_RAPPY AL_RAPPY LOVE_RAPPY SAINT_RAPPY EGG_RAPPY HALLO_RAPPY',
      'TObjEneBm5Wolf': 'SAVAGE_WOLF BARBAROUS_WOLF', 'TObjEneBeast': 'BOOMA GOBOOMA GIGOBOOMA',
      'TObjGrass': 'GRASS_ASSASSIN', 'TObjEneRe2Flower': 'POISON_LILY NAR_LILY', 'TObjEneNanoDrago': 'NANO_DRAGON',
      'TObjEneShark': 'EVIL_SHARK PAL_SHARK GUIL_SHARK', 'TObjEneSlime': 'POFUILLY_SLIME POUILLY_SLIME',
      'TObjEnePanarms': 'PAN_ARMS HIDOOM MIGIUM', 'TObjEneDubchik': 'DUBCHIC GILLCHIC', 'TObjEneGyaranzo': 'GARANZ',
      'TObjEneMe3ShinowaReal': 'SINOW_BEAT SINOW_GOLD', 'TObjEneMe1Canadin': 'CANADINE CANADINE_GROUP',
      'TObjEneMe1CanadinLeader': 'CANANE CANADINE_GROUP', 'TObjEneRe4Sorcerer': 'CHAOS_SORCERER', 'TObjEneRe7Berura': 'DARK_BELRA',
      'TObjEneSaver': 'DELSABER', 'TObjEneDf2Bringer': 'CHAOS_BRINGER', 'TObjEneDarkGunner': 'DARK_GUNNER',
      'TObjEneBalClawBody': 'BULCLAW CLAW', 'TObjEneBalClawClaw': 'CLAW', 'TObjEneDimedian': 'DIMENIAN LA_DIMENIAN SO_DIMENIAN',
      'TObjEneMerillLia': 'MERILLIA MERILTAS', 'TObjEneBm5GibonU': 'UL_GIBBON ZOL_GIBBON', 'TObjEneMe1Gee': 'GEE',
      'TObjEneMe3StelthReal': 'SINOW_BERILL SINOW_SPIGELL', 'TObjEneBm9Mericarol': 'MERICAROL MERICARAND MERIKLE MERICUS',
      'TObjEneGibbles': 'GIBBLES', 'TObjEneMe1GiGue': 'GI_GUE', 'TObjEneDelDepth': 'DELDEPTH', 'TObjEneDellBiter': 'DELBITER',
      'TObjEneDolmOlm': 'DOLMOLM DOLMDARL', 'TObjEneEpsilonBody/TObjEneMe3SinowZoaReal': 'SINOW_ZOA SINOW_ZELE',
      'TObjEneRecobox': 'RECON', 'TObjEneMorfos': 'MORFOS'}
BOSS = {'Episode1': [('Dragon', 'DRAGON'), ('De Rol Le', 'DE_ROL_LE'), ('Vol Opt', 'VOL_OPT_2'), ('Dark Falz', 'DARK_FALZ_2 DARK_FALZ_3')],
        'Episode2': [('Barba Ray (Temple)', 'BARBA_RAY BARBA_RAY_JOINT'), ('Gol Dragon (Vaisseau)', 'GOL_DRAGON'),
                     ('Gal Gryphon (Jungle)', 'GAL_GRYPHON'), ('Olga Flow (Fonds marins)', 'OLGA_FLOW_2'),
                     ('Tour (quêtes seulement)', 'DEL_LILY ILL_GILL EPSILON')]}
ZONES = []                                                          # (épisode, titre, ensemble de lignes de la table)
for ep, zs in (('Episode1', Z1), ('Episode2', Z2)):
    for stem, titre, box in zs:
        s = {'Box-' + box} if box else set()
        for f in os.listdir(MAPS):
            if re.fullmatch(r'map_%s(_\d\d)+e\.dat\.txt' % stem, f):
                for c in re.findall(r'type=0x\w+ \(([^)]*)\)', open(f'{MAPS}/{f}').read()):
                    s |= set(CL.get(c, '').split())
        ZONES.append((ep, titre, s))
    ZONES += [(ep, t, set(l.split())) for t, l in BOSS[ep]]
DIFF = [('Normal', 'N'), ('Hard', 'H'), ('VeryHard', 'VH'), ('Ultimate', 'U')]
SID = {'Viridia': 'Vi', 'Greennill': 'Gr', 'Skyly': 'Sk', 'Bluefull': 'Bl', 'Purplenum': 'Pu', 'Pinkal': 'Pi', 'Redria': 'Re',
       'Oran': 'Or', 'Yellowboze': 'Ye', 'Whitill': 'Wh'}
drops = collections.defaultdict(list)                               # (ep, ligne) -> [(code, diff, sid, taux)]
for ep in ('Episode1', 'Episode2'):
    for d, dk in DIFF:
        for sid, lines in rare[ep][d].items():
            for line, l in lines.items():
                for it in l:
                    c = '%06X' % it[1]
                    if c in SET and Fraction(it[0]) > 0:
                        drops[ep, line].append((c, dk, SID[sid], Fraction(it[0])))
ORDRE = list(SID.values())
pretty = lambda l: 'caisses' if l.startswith('Box-') else l.replace('_', ' ').title().replace('Barba Ray Joint', 'Barba Ray (segment)')


def sources(ep, lines):
    """code -> texte des sources"""
    r = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
    for l in lines:
        for c, dk, sid, q in drops.get((ep, l), []):
            r[c][l][dk].append((sid, q))
    out = {}
    for c in r:
        bits = []
        for l in sorted(r[c], key=lambda x: (x.startswith('Box'), x)):
            g = collections.OrderedDict()
            for _, dk in DIFF:
                if dk in r[c][l]:
                    ids = sorted({s for s, _ in r[c][l][dk]}, key=ORDRE.index)
                    g.setdefault('toutes' if len(ids) == 10 else ' '.join(ids), []).append(dk)
            bits.append(pretty(l) + ' ' + ' ; '.join(f"{'/'.join(v)} ({k})" for k, v in g.items()))
        out[c] = ', '.join(bits)
    return out


ZS = [(ep, t, sources(ep, s)) for ep, t, s in ZONES]
vus = set().union(*(s for _, _, s in ZONES))
orph = sorted({l for (ep, l) in drops} - vus)
assert not orph, orph
OU = collections.defaultdict(list)
for ep, t, s in ZS:
    for c in s:
        OU[c].append(t)

# ------------------------------------------------------------------ hors zones : combinaisons, cadeaux, mags, quêtes
name = lambda v: n3.get('%06X' % v) or n3.get('%04X00' % (v >> 8), '%06X' % v)
AUT = collections.defaultdict(list)
comb = collections.OrderedDict()
for x in P3['ItemCombinations']:
    r = '%06X' % x['ResultItem']
    r = r if r in n3 else r[:4] + '00'
    comb.setdefault((r, x['UsedItem']), []).append('mag adapté' if x['EquippedItem'] >> 16 == 2 and x['EquippedItem'] not in (0x0200FF,) and len([1 for y in P3['ItemCombinations'] if y['ResultItem'] == x['ResultItem'] and y['UsedItem'] == x['UsedItem']]) > 3 else name(x['EquippedItem']))
for (r, u), eq in comb.items():
    if r in SET:
        AUT[r].append(f"combinaison : {' / '.join(dict.fromkeys(eq))} + {name(u)}")
AUT['031000'].append('butin ordinaire de toutes les zones (classe d’outil 0x1A : 0,15 % N, 0,2 % H, 0,5 % VH, 0,8 % U des outils tirés)')
ORIG = ['Christmas Present', 'Easter Egg', "Jack-O'-Lantern"]
for k, t in enumerate(P3['UnwrapTables']):
    tot = sum(x['Probability'] for x in t)
    for x in t:
        r = '%06X' % x['Item']
        if r in SET:
            AUT[r].append(f"cadeau : {ORIG[k]} ({x['Probability']}/{tot})")
for c in ALL:
    if c[:2] == '02':
        AUT[c].append('évolution de mag (niveau 100 et plus)')
for f in sorted(glob.glob(f'{QUETES}/*.txt')):
    t = open(f).read()
    nm = re.search(r'^\.name "(.*)"', t, re.M)
    nm = nm[1].replace("\\'", "'") if nm else '?'
    R = {}
    for l in t.splitlines():
        m = re.search(r'\b(?:sync_)?leti\s+r(\d+), 0x(\w+)|\bclear\s+r(\d+)', l)
        if m:
            R[int(m[1] or m[3])] = int(m[2], 16) if m[1] else 0
            continue
        m = re.search(r'\blet\s+r(\d+), r(\d+)', l)
        if m:
            R.pop(int(m[1]), None)
            if int(m[2]) in R:
                R[int(m[1])] = R[int(m[2])]
            continue
        m = re.search(r'get_random\s+r\d+-r\d+, r(\d+)', l)
        if m:
            R.pop(int(m[1]), None)
            continue
        m = re.search(r'\bitem_create2?\s+r(\d+)-r', l)
        if m and nm not in ('The Construct', 'The Lab'):             # quêtes propres à newserv
            v = [R.get(int(m[1]) + i) for i in range(3)]
            if None not in v and max(v) < 256:
                c = '%02X%02X%02X' % tuple(v)
                if c in SET and f'quête : {nm}' not in AUT[c]:
                    AUT[c].append(f'quête : {nm}')

# ------------------------------------------------------------------ sorties
rows = []
for c in ALL:
    off, rec = EU[c]
    cls, var = int(c[2:4], 16), int(c[4:], 16)
    if c[:2] == '00':
        cr, slot = u32(WEAPON_FUNCS + 4 * cls), WEAPON_FUNCS + 4 * cls
    elif c[:2] == '03':
        cr, slot = u32(TOOL_FUNCS + 4 * cls), TOOL_FUNCS + 4 * cls
    elif c[:2] == '02':
        cr, slot = 0x80113CAC, 0x8049F370
    else:
        cr, slot = {1: 0x80117E38, 2: 0x801189A8, 3: 0x80119134}[cls], 0x8049F358 + 4 * cls
    ct, vt = ctor_vt(cr, c) if c[:2] in ('00', '03') else {1: ('80117D70', '804A04C0'), 2: ('801188C4', '804A05E8'), 3: ('8011903C', '804A0730')}[cls] if c[:2] == '01' else ('80113BCC', '8049F8F8')
    if c[:2] == '03' and cr == 0x80116644:
        ct, vt = '80116588', '8049FB18'
    rows.append(dict(code=c, nom=n3[c], etat='absent' if c in set(ABS) else 'variante', id='%03X' % rec['id'], pmt='%04X' % off,
                     modele=rec['model'] if rec['model'] != 0xFFFF else '-', texture=rec['texture'] if rec['texture'] != 0xFFFF else '-',
                     case=f'{slot:08X}', fabrique=f'{cr:08X}', ctor=ct, vtable=vt, zones=' ; '.join(dict.fromkeys(OU[c])), autres=' ; '.join(AUT[c])))
with open(OUT_TSV, 'w') as f:
    f.write('\t'.join(rows[0]) + '\n' + ''.join('\t'.join(map(str, r.values())) + '\n' for r in rows))
md = []
for ep in ('Episode1', 'Episode2'):
    md.append(f"### {'Épisode I' if ep == 'Episode1' else 'Épisode II'}\n")
    for e, t, s in ZS:
        if e == ep:
            md.append(f'#### {t}\n')
            md.append('| Code | Objet | Source |\n|---|---|---|\n' + ''.join(f'| {c} | {n3[c]} | {s[c]} |\n' for c in sorted(s)) if s else 'Aucun.\n')
open(OUT_MD, 'w').write('\n'.join(md))
if __name__ == '__main__':
    print(len(ABS), 'absents,', len(VAR), 'variantes ;', sum(1 for r in rows if r['zones']), 'ont un butin de zone')
    for e, t, s in ZS:
        print(t, len(s), end=' | ')
    print('\nsans source :', [(r['code'], r['nom']) for r in rows if not r['zones'] and not r['autres'] and not r['code'].startswith(('00A5', '00A6', '00A7', '00A8', '00A9'))])
