"""Bruitages GC (MusyX) -> banque DC (MLT) : extraction d'un effet GC, ajout à une banque SOSB.

Chaîne : id de jeu GC (ex. 0x4003A801) -> id d'effet MusyX (tables de PsoV3.dol, jeu de sons de la
zone) -> macro -> premier StartSample -> échantillon DSP-ADPCM -> PCM 16 bits -> rééchantillonnage
à la fréquence du modèle DC -> ADPCM Yamaha -> nouvelle entrée SOSP à la fin de la banque.
"""
from . import aica, mlt, musyx


def gc_sfx_pcm(groups, sfx_id):
    """(PCM, fréquence, infos) du premier échantillon d'un effet MusyX."""
    r = musyx.resolve(groups, sfx_id)
    if r is None or not r[2]:
        raise KeyError('effet MusyX %d sans échantillon' % sfx_id)
    g, s, samps, ops = r
    smp = g.samples[samps[0]]
    pcm = g.decode(samps[0])
    # hauteur : note de l'effet contre note de base de l'échantillon (60 et 60 partout, mesuré)
    rate = smp.rate * 2.0 ** ((s.key - smp.note) / 12.0)
    info = {'sfx': sfx_id, 'group': g.index, 'group_id': g.id, 'macro': s.macro, 'sample': samps[0],
            'gc_rate': smp.rate, 'gc_samples': smp.nsamples, 'loop': [smp.loop_start, smp.loop_len],
            'key': s.key, 'root': smp.note, 'pitch_ops': [o for o in ops if o in musyx.PITCH_OPS]}
    return pcm, rate, info


def add_gc_sounds(m, bank, groups, tables, game_ids, sound_set, pitch=0x7800, trim=256):
    """Ajoute les effets GC `game_ids` (ids de jeu) à la banque `bank` de la MLT `m`.
    Rend la liste des correspondances {id GC, id MusyX, id DC, ...}."""
    tpl = mlt.find_template(m, pitch=pitch)
    if tpl is None:
        raise ValueError('aucune entrée modèle de hauteur %#x' % pitch)
    tb, ti, template = tpl
    u = m.bank(bank)
    assert u is not None and u.sosb is not None, 'banque %d absente' % bank
    out = []
    for gid in game_ids:
        sfx = tables.sfx_id(gid, sound_set)
        if sfx is None:
            raise KeyError('id de jeu %#x hors des tables (jeu %d)' % (gid, sound_set))
        pcm, rate, info = gc_sfx_pcm(groups, sfx)
        dst = template.rate
        pcm2 = aica.resample(pcm, rate, dst)
        n_act = aica.active_length(pcm2, trim) if trim else len(pcm2)
        pcm2 = pcm2[:max(n_act, 1)]
        if len(pcm2) > 0xFFFF:
            pcm2 = pcm2[:0xFFFF]
        num = mlt.add_sample(u.sosb, template, pcm2)
        info.update({'game_id': '%#x' % gid, 'attenuation': (gid >> 8) & 0x7F,
                     'dc_id': '%#x' % ((bank << 16) | num), 'dc_entry': num,
                     'dc_rate': round(dst, 1), 'dc_samples': len(pcm2),
                     'dc_bytes': len(u.sosb.chunks[-1]) + 8 + 0x40 + 4,
                     'template': '%d:%d' % (tb, ti)})
        out.append(info)
    return out
