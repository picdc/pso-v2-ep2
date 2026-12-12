"""Écriture PNG minimale (RGBA 8 bits) avec zlib, sans bibliothèque externe."""
import struct
import zlib


def write_png(path, w, h, rgba):
    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = bytearray()
    stride = 4 * w
    for y in range(h):
        raw.append(0)
        raw += rgba[y * stride:(y + 1) * stride]
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)


def psnr(a, b, alpha=False):
    """PSNR (dB) entre deux images RGBA de même taille, sur RGB (et A si demandé)."""
    import math
    se = 0
    n = 0
    step = 4
    for i in range(0, len(a), step):
        for c in range(4 if alpha else 3):
            d = a[i + c] - b[i + c]
            se += d * d
            n += 1
    if se == 0:
        return float('inf')
    return 10 * math.log10(255 * 255 * n / se)
