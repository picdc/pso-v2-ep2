"""DSP-ADPCM du GameCube : décodage en PCM 16 bits.

Trame de 8 octets : un octet d'en-tête (bits 4-6 = indice du couple de coefficients, bits 0-3 =
exposant de l'échelle) puis 14 quartets signés. Échantillon :
    s = (q << exposant << 11) + c1 * h1 + c2 * h2 + 1024 >> 11, borné à 16 bits.
Les 8 couples (c1, c2) et l'historique de départ viennent de l'en-tête de l'échantillon (MusyX :
enregistrement de 0x28 octets pointé par l'entrée `sdir`).
"""
import struct


class Params:
    def __init__(self, coefs, ps=0, hist1=0, hist2=0, lps=0, lhist1=0, lhist2=0):
        self.coefs = coefs          # 16 entiers signés : c1, c2 pour les indices 0..7
        self.ps, self.hist1, self.hist2 = ps, hist1, hist2
        self.lps, self.lhist1, self.lhist2 = lps, lhist1, lhist2


def parse_musyx_params(b, o):
    """Enregistrement MusyX (gros-boutiste) : u16 octets par trame (8), u8 ps, u8 ps de boucle,
    s16 hist2, s16 hist1, 16 × s16 coefficients."""
    bpf, ps, lps, h2, h1 = struct.unpack_from('>HBBhh', b, o)
    coefs = list(struct.unpack_from('>16h', b, o + 8))
    return Params(coefs, ps, h1, h2, lps)


def decode(data, nsamples, params, offset=0):
    coefs = params.coefs
    h1, h2 = params.hist1, params.hist2
    out = [0] * nsamples
    i = 0
    p = offset
    while i < nsamples:
        hdr = data[p]
        scale = 1 << (hdr & 15)
        ci = (hdr >> 4) & 7
        c1, c2 = coefs[2 * ci], coefs[2 * ci + 1]
        for k in range(14):
            if i >= nsamples:
                break
            b = data[p + 1 + (k >> 1)]
            q = (b >> 4) if not (k & 1) else (b & 15)
            if q >= 8:
                q -= 16
            s = ((q * scale) << 11) + c1 * h1 + c2 * h2 + 1024
            s >>= 11
            if s > 32767:
                s = 32767
            elif s < -32768:
                s = -32768
            out[i] = s
            h2, h1 = h1, s
            i += 1
        p += 8
    return out


def nbytes(nsamples):
    """Octets occupés par `nsamples` échantillons (trames de 14 échantillons)."""
    return (nsamples + 13) // 14 * 8
