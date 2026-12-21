"""Carte mémoire GC pour le banc (phase 220, reprise de l'étude 341 §3) : adapter une sauvegarde PSO GC japonaise (GPOJ)
à GPOP (Europe), pour Dolphin. Les fichiers .gci sont des données de jeu : jamais dans le dépôt (scratch/p220/).

  python3 -I tests/jeu/carte_gc.py systeme JP_SYSTEM.gci NATIF_SYSTEM.gci SORTIE.gci [--langue N] [--serie-jp]
      date de création (= graine du chiffrement des fiches) du fichier JP ; n° de série de carte du fichier NATIF
      (créé par le jeu dans la carte de Dolphin) ; langue (1 = anglais) ; CRC32 du système recalculé.
  python3 -I tests/jeu/carte_gc.py region FICHIER.gci SORTIE.gci          GPOJ -> GPOP (en-tête GCI seul)
  python3 -I tests/jeu/carte_gc.py greffe NATIF.gcid SOURCE.gcid SORTIE.gcid [--signature A205B064] [--sans-serie]
      contenu déchiffré de SOURCE dans l'enveloppe de NATIF ; signature des personnages (GPOP attend A205B064).

Fichiers .gcid : sorties de « newserv decrypt-gci-save » ; rechiffrer par « newserv encrypt-gci-save --sys=SYSTEME.gci ».
Disposition (.gci) : en-tête GCI 0x40, en-tête PSO jusqu'à 0x2088 ; système : CRC32 @0x2088 (calculé champ à zéro sur
0x11C octets), langue @0x208F, n° de série de carte @0x2198 (8 o), date de création @0x21A0. Fiche : 7 personnages de
0x2798 octets dès 0x2088 + 4, signature à +0x424 de chacun ; n° de série, clé, mot de passe à 0x2088 + 0x1152C (0x30 o).
"""
import pathlib
import sys
import zlib

SYS_CRC, SYS_LANGUE, SYS_SERIE, SYS_FIN = 0x2088, 0x208F, 0x2198, 0x21A4
CORPS, PERSOS, PERSO, SIGNATURE, SERIE_FICHE = 0x2088, 7, 0x2798, 0x424, 0x1152C


def systeme(jp, natif, langue=1, serie_jp=False):
    d = bytearray(jp)
    d[3] = ord("P")
    d[SYS_LANGUE] = langue
    if not serie_jp:
        d[SYS_SERIE:SYS_SERIE + 8] = natif[SYS_SERIE:SYS_SERIE + 8]
    d[SYS_CRC:SYS_CRC + 4] = bytes(4)
    d[SYS_CRC:SYS_CRC + 4] = zlib.crc32(bytes(d[SYS_CRC:SYS_FIN])).to_bytes(4, "big")
    return bytes(d)


def region(d):
    d = bytearray(d)
    if d[:3] != b"GPO":
        raise SystemExit("pas une sauvegarde PSO GC")
    d[3] = ord("P")
    return bytes(d)


def greffe(natif, source, signature=None, sans_serie=False):
    d = bytearray(natif)
    d[CORPS:] = source[CORPS:]
    if signature:
        for i in range(PERSOS):
            o = CORPS + 4 + i * PERSO + SIGNATURE
            if d[o:o + 4] != bytes(4):
                d[o:o + 4] = signature
    if sans_serie:
        d[CORPS + SERIE_FICHE:CORPS + SERIE_FICHE + 0x30] = bytes(0x30)
    return bytes(d)


def main(a):
    lire = lambda f: pathlib.Path(f).read_bytes()
    if a[:1] == ["systeme"] and len(a) >= 4:
        langue = int(a[a.index("--langue") + 1]) if "--langue" in a else 1
        out, dest = systeme(lire(a[1]), lire(a[2]), langue, "--serie-jp" in a), a[3]
    elif a[:1] == ["region"] and len(a) == 3:
        out, dest = region(lire(a[1])), a[2]
    elif a[:1] == ["greffe"] and len(a) >= 4:
        sig = bytes.fromhex(a[a.index("--signature") + 1]) if "--signature" in a else None
        out, dest = greffe(lire(a[1]), lire(a[2]), sig, "--sans-serie" in a), a[3]
    else:
        sys.exit(__doc__)
    pathlib.Path(dest).write_bytes(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
