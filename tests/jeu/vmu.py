"""Image de carte mémoire VMU (128 Kio, fichier de Flycast) : liste, lecture et place libre (phase 296).

Système de fichiers de la VMU : 256 blocs de 512 octets ; bloc racine 255 (FAT en +0x46, répertoire en +0x4A, sa taille
en +0x4C) ; FAT : un mot de 16 bits par bloc (0xFFFC libre, 0xFFFA fin de chaîne) ; entrée de répertoire de 32 octets :
type (0x33 données, 0xCC jeu), copie, premier bloc, nom (12), date BCD (8), taille en blocs, décalage de l'en-tête.
Lecture seule ; aucune donnée de carte n'est versionnée.

  python3 -I tests/jeu/vmu.py CARTE.bin [NOM]       # liste, ou sha1 et taille d'un fichier"""
import hashlib
import struct
import sys

BLOC, LIBRE, FIN = 512, 0xFFFC, 0xFFFA


class Carte:
    def __init__(self, octets):
        if len(octets) != 256 * BLOC:
            raise ValueError(f"carte de {len(octets)} octets, 131072 attendus")
        self.o = bytes(octets)
        r = self.bloc(255)
        self.fat_at, self.rep_at, self.rep_n = struct.unpack_from("<H", r, 0x46)[0], *struct.unpack_from("<HH", r, 0x4A)
        self.fat = struct.unpack_from("<256H", self.bloc(self.fat_at))
        self.utiles = struct.unpack_from("<H", r, 0x50)[0] or 200

    def bloc(self, n):
        return self.o[n * BLOC:(n + 1) * BLOC]

    def fichiers(self):
        """{nom: (premier bloc, taille en blocs, type)}"""
        out = {}
        for k in range(self.rep_n):
            d = self.bloc(self.rep_at - k)
            for i in range(0, BLOC, 32):
                e = d[i:i + 32]
                if e[0] in (0x33, 0xCC):
                    out[e[4:16].decode("latin-1")] = (struct.unpack_from("<H", e, 2)[0], struct.unpack_from("<H", e, 0x18)[0], e[0])
        return out

    def lire(self, nom):
        debut, n, _t = self.fichiers()[nom]
        out, b = [], debut
        for _ in range(n):
            out.append(self.bloc(b))
            b = self.fat[b]
        return b"".join(out)

    def libres(self):
        return sum(1 for b in range(self.utiles) if self.fat[b] == LIBRE)


def main():
    c = Carte(open(sys.argv[1], "rb").read())
    if len(sys.argv) > 2:
        f = c.lire(sys.argv[2])
        print(sys.argv[2], len(f) // BLOC, "blocs", hashlib.sha1(f).hexdigest())
        return
    for nom, (debut, n, t) in sorted(c.fichiers().items()):
        print(f"{nom:12} {n:3} blocs (bloc {debut}, type {t:02X})")
    print(c.libres(), "blocs libres")


if __name__ == "__main__":
    main()
