#!/usr/bin/env python3
"""Validation des bruitages GC (MusyX) -> DC (MLT) (F8). Chemins en argument, rien n'est écrit dans
le dépôt.

    python3 -I tools/convert/tests/test_sound.py ../scratch/p141/formats/dc/PSO disc/extract/files \\
        ../scratch/p141/sound/test_out [--no-wav]

1. Allers-retours : les 18 MLT du disque DC relues puis réécrites, comparaison à l'octet.
2. ADPCM AICA : décodage d'échantillons DC, réencodage, écart (RSB) et octets identiques.
3. MusyX : lecture des 38 groupes de sound.bin et des tables de PsoV3.dol ; effets résolus.
4. Correspondance GC <-> DC : banque 3 de la forêt (jeu GC 2) et banque 2 commune, effet par effet
   (durée, fréquence, corrélation après rééchantillonnage) ; 5 cas détaillés avec WAV de contrôle.
5. Démonstration : sons du Dolmolm / Dolmdarl (jeu 16, Fond marin) ajoutés à SE_DUEL01.MLT
   (banque 3) ; relecture, comparaison des nouveaux échantillons aux sources GC, place en RAM son.
Sortie : résumé à l'écran et `rapport.json` dans le dossier de sortie.
"""
import glob
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from convert import aica, mlt, musyx, sebank  # noqa

# ids de jeu GC du Dolmolm / Dolmdarl (TObjEneDolmOlm, 803000BC..80302194 : appels à remap_enemy_se_id)
DOLMOLM_IDS = (0x4003AD00, 0x4003A801, 0x4003A802, 0x4003B203, 0x4003A804, 0x4003B205)
DOLMOLM_SET = 16          # zones GC 28, 29 (Fond marin) : groupes 36, 37
# cas détaillés : (fichier DC, banque, entrée, jeu GC, étiquette)
CASES = [
    ('SE_FOREST1.MLT', 3, 46, 2, 'forêt, banque 3, entrée 0x2E (Booma, 0x3002C + 2)'),
    ('SE_FOREST1.MLT', 3, 47, 2, 'forêt, banque 3, entrée 0x2F (Booma, 0x3002C + 3)'),
    ('SE_FOREST1.MLT', 3, 0, 2, 'forêt, banque 3, entrée 0 (ambiance)'),
    ('SE_FOREST1.MLT', 2, 47, 0, 'commune, banque 2, entrée 0x2F'),
    ('SE_FOREST1.MLT', 2, 38, 0, 'commune, banque 2, entrée 0x26'),
]


def rd(p):
    with open(p, 'rb') as f:
        return f.read()


def snr(ref, test):
    n = min(len(ref), len(test))
    s = sum(x * x for x in ref[:n])
    e = sum((x - y) ** 2 for x, y in zip(ref[:n], test[:n]))
    return 99.0 if e == 0 else 10 * math.log10(max(s, 1) / e)


def compare(sb, n, groups, gt, sset, bank, wav_dir=None, tag=None):
    e = sb.entries[n]
    if e.chunk is None:
        return None
    sid = gt.sfx_id((bank << 16) | n, sset)
    if sid is None:
        return None
    try:
        gc, rate, info = sebank.gc_sfx_pcm(groups, sid)
    except KeyError:
        return None
    dc, dc_rate = sb.decode(n)
    gcr = aica.resample(gc, rate, dc_rate)
    c, lag = aica.best_lag_correlation(dc[:30000], gcr[:30000], 48)
    ea = aica.envelope(dc, dc_rate)
    eb = aica.envelope(gc, rate)
    r = {'dc_id': '%#x' % ((bank << 16) | n), 'musyx': sid, 'gc_sample': info['sample'],
         'dc_rate': round(dc_rate, 1), 'gc_rate': rate, 'dc_samples': len(dc), 'gc_samples': len(gc),
         'dc_s': round(len(dc) / dc_rate, 3), 'gc_s': round(len(gc) / rate, 3),
         'corr': round(c, 4), 'lag': lag, 'env_corr': round(aica.correlation(ea, eb), 4)}
    if wav_dir:
        aica.write_wav(os.path.join(wav_dir, '%s_dc.wav' % tag), dc, round(dc_rate))
        aica.write_wav(os.path.join(wav_dir, '%s_gc.wav' % tag), gc, round(rate))
    return r


def main():
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    dc_dir, gc_dir, out = sys.argv[1:4]
    wav = '--no-wav' not in sys.argv
    os.makedirs(out, exist_ok=True)
    rep = {}
    t0 = time.time()

    # 1. allers-retours
    rt = {}
    mlts = {}
    for f in sorted(glob.glob(os.path.join(dc_dir, '*.MLT'))):
        d = rd(f)
        m = mlt.parse(d)
        mlts[os.path.basename(f)] = (d, m)
        rt[os.path.basename(f)] = mlt.build(m) == d
    ok = sum(rt.values())
    print('1. allers-retours MLT : %d / %d identiques à l\'octet' % (ok, len(rt)))
    rep['roundtrip'] = rt
    n_ent = n_smp = 0
    fmts = {}
    for name, (d, m) in mlts.items():
        for u in m.units:
            if u.sosb:
                n_ent += len(u.sosb.entries)
                n_smp += len(u.sosb.chunks)
                for e in u.sosb.entries:
                    if e.chunk is not None:
                        k = ('PCM16', 'PCM8', 'ADPCM', '?')[e.fmt]
                        fmts[k] = fmts.get(k, 0) + 1
    print('   %d entrées SOSP, %d échantillons, formats %s' % (n_ent, n_smp, fmts))
    rep['sosp'] = {'entries': n_ent, 'samples': n_smp, 'formats': fmts}

    # 2. ADPCM AICA : réencodage
    d, m = mlts['SE_FOREST1.MLT']
    sb = m.bank(3).sosb
    res = []
    for n in (0, 7, 8, 46, 47):
        e = sb.entries[n]
        raw = sb.chunks[e.chunk]
        pcm = aica.adpcm_decode(raw, e.lea)
        enc = aica.adpcm_encode(pcm)
        same = sum(1 for a, b in zip(enc, raw) if a == b) / max(1, len(enc))
        res.append({'entry': n, 'snr_db': round(snr(pcm, aica.adpcm_decode(enc, e.lea)), 1),
                    'same_bytes': round(same, 3)})
    print('2. ADPCM AICA, réencodage de 5 échantillons DC : RSB %s dB ; octets identiques %s' % (
        [r['snr_db'] for r in res], [r['same_bytes'] for r in res]))
    rep['aica_reencode'] = res

    # 3. MusyX
    groups = musyx.read_sound_bin(rd(os.path.join(gc_dir, 'sound.bin')))
    gt = musyx.GameTables(rd(os.path.join(gc_dir, 'PsoV3.dol')))
    nsfx = sum(len(g.sfx) for g in groups)
    nres = sum(1 for g in groups for s in g.sfx.values() if musyx.macro_samples(g, s.macro))
    nsamp = sum(len(g.samples) for g in groups)
    print('3. MusyX : %d groupes, %d effets (%d avec échantillon), %d échantillons ; %d jeux de sons' % (
        len(groups), nsfx, nres, nsamp, len(gt.set_groups)))
    rep['musyx'] = {'groups': len(groups), 'sfx': nsfx, 'sfx_with_sample': nres, 'samples': nsamp,
                    'fixed_banks': gt.fixed, 'set_groups': gt.set_groups, 'area_set': gt.area_set}

    # 4. correspondance
    cmp_all = {}
    for bank, sset in ((3, 2), (2, 0)):
        sb = m.bank(bank).sosb
        rows = []
        for n in range(len(sb.entries)):
            r = compare(sb, n, groups, gt, sset, bank)
            if r:
                rows.append(r)
        hi = sum(1 for r in rows if r['corr'] >= 0.95)
        dur = sum(1 for r in rows if abs(r['dc_s'] - r['gc_s']) <= 0.01)
        print('4. forêt banque %d / jeu GC %d : %d paires, %d avec corrélation >= 0,95, %d de même durée '
              '(± 10 ms)' % (bank, sset, len(rows), hi, dur))
        cmp_all['bank%d' % bank] = rows
    rep['compare'] = cmp_all
    wav_dir = os.path.join(out, 'cmp') if wav else None
    if wav_dir:
        os.makedirs(wav_dir, exist_ok=True)
    cases = []
    for fname, bank, n, sset, label in CASES:
        sb = mlts[fname][1].bank(bank).sosb
        r = compare(sb, n, groups, gt, sset, bank, wav_dir, 'b%d_%02d' % (bank, n))
        r['label'] = label
        cases.append(r)
        print('   %-48s MusyX %4d : DC %5d éch. %7.1f Hz %.3f s | GC %5d éch. %5d Hz %.3f s | '
              'corr %.3f (décalage %d), enveloppe %.3f' % (
                  label, r['musyx'], r['dc_samples'], r['dc_rate'], r['dc_s'], r['gc_samples'],
                  r['gc_rate'], r['gc_s'], r['corr'], r['lag'], r['env_corr']))
    rep['cases'] = cases

    # 5. démonstration Dolmolm
    d, m = mlts['SE_DUEL01.MLT']
    m2 = mlt.parse(d)
    rows = sebank.add_gc_sounds(m2, 3, groups, gt, DOLMOLM_IDS, DOLMOLM_SET)
    data = mlt.build(m2)
    p = os.path.join(out, 'SE_DUEL01_dolmolm.MLT')
    with open(p, 'wb') as f:
        f.write(data)
    m3 = mlt.parse(data)
    assert mlt.build(m3) == data
    sb = m3.bank(3).sosb
    same_other = all(m3.bank(b).data == m.bank(b).data for b in (0, 1, 2, 4, 5))
    same_old = all(sb.entries[i].raw[0x8:] == m.bank(3).sosb.entries[i].raw[0x8:]
                   for i in range(len(m.bank(3).sosb.entries)))
    for r in rows:
        n = r['dc_entry']
        dc, rate = sb.decode(n)
        gc, grate, _ = sebank.gc_sfx_pcm(groups, r['sfx'])
        gcr = aica.resample(gc, grate, rate)
        r['check_corr'] = round(aica.best_lag_correlation(dc[:30000], gcr[:30000], 8)[0], 4)
        r['check_snr_db'] = round(snr(gcr[:len(dc)], dc), 1)
        if wav:
            aica.write_wav(os.path.join(out, 'dolmolm_%s.wav' % r['dc_id']), dc, round(rate))
    end = mlt.aica_end(m3)
    max_disc = max(mlt.aica_end(x[1]) for k, x in mlts.items() if k.startswith('SE_'))
    print('5. Dolmolm : %d sons ajoutés à SE_DUEL01 banque 3 (%s..%s) ; corr. aux sources %s ; '
          'RSB %s dB' % (len(rows), rows[0]['dc_id'], rows[-1]['dc_id'],
                         [r['check_corr'] for r in rows], [r['check_snr_db'] for r in rows]))
    print('   autres banques identiques : %s ; anciennes entrées de la banque 3 inchangées (hors adresse) : %s'
          % (same_other, same_old))
    print('   fin AICA %#x (origine %#x ; plus haute des MLT du disque %#x ; RAM son %#x) ; %s'
          % (end, mlt.aica_end(m), max_disc, mlt.AICA_RAM, p))
    rep['dolmolm'] = {'file': p, 'sounds': rows, 'aica_end': end, 'aica_end_orig': mlt.aica_end(m),
                      'aica_end_max_disc': max_disc, 'other_banks_identical': same_other,
                      'old_entries_identical': same_old}
    rep['seconds'] = round(time.time() - t0, 1)
    with open(os.path.join(out, 'rapport.json'), 'w') as f:
        json.dump(rep, f, indent=1, ensure_ascii=False, default=str)
    fail = ok != len(rt) or not same_other or not same_old or end > mlt.AICA_RAM \
        or any(r['check_corr'] < 0.9 for r in rows)
    print('%s en %.0f s' % ('ÉCHEC' if fail else 'OK', time.time() - t0))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
