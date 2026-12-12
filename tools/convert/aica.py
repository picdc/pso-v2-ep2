"""ADPCM Yamaha 4 bits de l'AICA (Dreamcast), PCM 16 bits, registre de hauteur, rééchantillonnage, WAV.

Écrit d'après le comportement mesuré sur les banques MLT du disque DC (docs/10-sons.md) :
- un octet = deux échantillons, quartet bas d'abord ;
- quartet = signe (bit 3) + amplitude (bits 0-2) ; écart = pas * (2 * amplitude + 1) / 8 ;
- pas suivant = pas * facteur[amplitude] / 256, borné à [127, 24576] ; départ : signal 0, pas 127.
"""
import math
import struct

_SCALE = (230, 230, 230, 230, 307, 409, 512, 614)
STEP_MIN, STEP_MAX = 127, 24576


def adpcm_decode(data, nsamples=None):
    """Décode `nsamples` échantillons (défaut : 2 par octet) ; rend une liste d'entiers 16 bits."""
    if nsamples is None:
        nsamples = len(data) * 2
    out = [0] * nsamples
    sig, step = 0, STEP_MIN
    scale = _SCALE
    for i in range(nsamples):
        b = data[i >> 1]
        n = (b >> 4) if (i & 1) else (b & 15)
        m = n & 7
        d = (step * (2 * m + 1)) >> 3
        if n & 8:
            sig -= d
            if sig < -32768:
                sig = -32768
        else:
            sig += d
            if sig > 32767:
                sig = 32767
        step = (step * scale[m]) >> 8
        if step < STEP_MIN:
            step = STEP_MIN
        elif step > STEP_MAX:
            step = STEP_MAX
        out[i] = sig
    return out


def adpcm_encode(pcm):
    """Encode une liste d'échantillons 16 bits ; choix glouton du quartet (erreur minimale par
    échantillon, mesurée en simulant le décodeur). Rend des octets (longueur = ceil(n / 2))."""
    out = bytearray((len(pcm) + 1) // 2)
    sig, step = 0, STEP_MIN
    scale = _SCALE
    for i, x in enumerate(pcm):
        diff = x - sig
        neg = diff < 0
        ad = -diff if neg else diff
        # amplitude idéale : (2m+1) * step / 8 ~ |diff|
        m0 = int((ad * 8 / step - 1) / 2 + 0.5)
        best = None
        for m in (m0 - 1, m0, m0 + 1):
            if m < 0 or m > 7:
                continue
            d = (step * (2 * m + 1)) >> 3
            s = sig - d if neg else sig + d
            s = -32768 if s < -32768 else (32767 if s > 32767 else s)
            e = abs(x - s)
            if best is None or e < best[0]:
                best = (e, m, s)
        if best is None:
            m = 7
            d = (step * 15) >> 3
            s = sig - d if neg else sig + d
            s = -32768 if s < -32768 else (32767 if s > 32767 else s)
            best = (0, m, s)
        _, m, sig = best
        n = m | (8 if neg else 0)
        if i & 1:
            out[i >> 1] |= n << 4
        else:
            out[i >> 1] |= n
        step = (step * scale[m]) >> 8
        if step < STEP_MIN:
            step = STEP_MIN
        elif step > STEP_MAX:
            step = STEP_MAX
    return bytes(out)


def pcm16_decode(data, nsamples=None):
    n = len(data) // 2 if nsamples is None else nsamples
    return list(struct.unpack_from('<%dh' % n, data, 0))


def pcm16_encode(pcm):
    return struct.pack('<%dh' % len(pcm), *pcm)


def pcm8_decode(data, nsamples=None):
    n = len(data) if nsamples is None else nsamples
    return [((b ^ 0x80) - 0x80) << 8 for b in data[:n]]


# --- hauteur ---------------------------------------------------------------------------------

def pitch_to_hz(reg):
    """Registre OCT/FNS de l'AICA : OCT signé sur les bits 11-14, FNS sur les bits 0-9."""
    oct_ = (reg >> 11) & 15
    if oct_ & 8:
        oct_ -= 16
    fns = reg & 0x3FF
    return 44100.0 * (2.0 ** oct_) * (1 + fns / 1024.0)


def hz_to_pitch(hz):
    r = hz / 44100.0
    oct_ = math.floor(math.log2(r))
    fns = int(round((r / 2.0 ** oct_ - 1) * 1024))
    if fns >= 1024:
        oct_ += 1
        fns = 0
    return ((oct_ & 15) << 11) | fns


# --- traitement du signal --------------------------------------------------------------------

def resample(pcm, src, dst):
    """Rééchantillonnage linéaire avec un filtre passe-bas (moyenne glissante) si on réduit."""
    if src == dst or not pcm:
        return list(pcm)
    x = list(pcm)
    if dst < src:
        k = max(1, int(round(src / dst)))
        if k > 1:
            acc = 0
            buf = []
            for i, v in enumerate(x):
                acc += v
                if i >= k:
                    acc -= x[i - k]
                buf.append(acc / min(i + 1, k))
            # recentre le retard de (k - 1) / 2 échantillons
            sh = (k - 1) // 2
            x = buf[sh:] + [buf[-1]] * sh
    n = int(len(x) * dst / src)
    out = []
    ratio = src / dst
    last = len(x) - 1
    for i in range(n):
        p = i * ratio
        j = int(p)
        f = p - j
        a = x[j]
        b = x[j + 1] if j < last else a
        v = int(round(a + (b - a) * f))
        out.append(-32768 if v < -32768 else (32767 if v > 32767 else v))
    return out


def write_wav(path, pcm, rate):
    data = struct.pack('<%dh' % len(pcm), *pcm)
    hdr = struct.pack('<4sI4s4sIHHIIHH4sI', b'RIFF', 36 + len(data), b'WAVE', b'fmt ', 16, 1, 1,
                      int(rate), int(rate) * 2, 2, 16, b'data', len(data))
    with open(path, 'wb') as f:
        f.write(hdr + data)


def correlation(a, b):
    """Corrélation de Pearson sur la longueur commune."""
    n = min(len(a), len(b))
    if n < 2:
        return 0.0
    a, b = a[:n], b[:n]
    ma, mb = sum(a) / n, sum(b) / n
    sab = saa = sbb = 0.0
    for x, y in zip(a, b):
        x -= ma
        y -= mb
        sab += x * y
        saa += x * x
        sbb += y * y
    if saa == 0 or sbb == 0:
        return 0.0
    return sab / math.sqrt(saa * sbb)


def best_lag_correlation(a, b, max_lag=64):
    """Meilleure corrélation de `a` et `b` décalés de -max_lag..max_lag échantillons."""
    best = (-2.0, 0)
    for lag in range(-max_lag, max_lag + 1):
        if lag >= 0:
            c = correlation(a[lag:], b)
        else:
            c = correlation(a, b[-lag:])
        if c > best[0]:
            best = (c, lag)
    return best


def envelope(pcm, rate, win_ms=10):
    """Enveloppe RMS par fenêtres (pour comparer deux sons de fréquences différentes)."""
    w = max(1, int(rate * win_ms / 1000))
    out = []
    for i in range(0, len(pcm) - w + 1, w):
        s = 0
        for v in pcm[i:i + w]:
            s += v * v
        out.append(math.sqrt(s / w))
    return out


def active_length(pcm, thresh=256):
    """Nombre d'échantillons jusqu'au dernier dont l'amplitude dépasse `thresh`."""
    for i in range(len(pcm) - 1, -1, -1):
        if abs(pcm[i]) > thresh:
            return i + 1
    return 0
