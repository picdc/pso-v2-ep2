"""Aides de la campagne d'essais (phase 310, docs/dc/430-campagne-essais.md) : arriver vite au cas à voir.

Tout passe par la mémoire, jamais par le disque :
- fiche du personnage (char_file_part1, 8C4EC4E0 ; tools/fiche_gc_dc.py) : classe, niveau, stats, objets, techniques,
  écrite en ville puis relue par le jeu au lancement suivant d'une partie (aller()) ;
- octet d'une règle GC (8C2B7D40 + N, doc 370) ;
- appel direct d'une fonction du jeu (appel_local.py).

  p = pilote.Partie(gdi, "p310-x", 141, "4-5"); campagne.demarrer(p, 2)
  f = campagne.fiche(p); campagne.classe(f, "FOnewm"); campagne.objets(f, [bytes.fromhex("030000000001")])
  campagne.poser_fiche(p, f); campagne.aller(p, 1, diff=3)
"""
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(ICI.parents[1] / "tools"))
import banc_gc_dc  # noqa: E402
import fiche_gc_dc as F  # noqa: E402
import visite  # noqa: E402

REGLES = 0x8C2B7D40
JOUEUR = visite.JOUEUR
# Drapeaux de classe (+0x818 du joueur, +0x34 de l'apparence) : 1 homme, 2 femme, 4 humain, 8 newman, 0x10 androïde,
# 0x20 chasseur, 0x40 tireur, 0x80 force (arch/31 : 0x20, 0x40, 0x10, 8, 2 prouvés ; le reste suit la même suite).
DRAPEAUX = dict(HUmar=0x25, HUnewearl=0x2A, HUcast=0x31, RAmar=0x45, RAcast=0x51, RAcaseal=0x52, FOmarl=0x86,
                FOnewm=0x89, FOnewearl=0x8A)


def demarrer(p, episode=1):
    """Titre -> hors ligne -> épisode -> ville."""
    p.images(60)
    p.accelerer()
    banc_gc_dc.dc_menu(p, visite, episode)


def fiche(p):
    return bytearray(p.lire(p.r32(F.PTR_DC), F.TAILLE))


def poser_fiche(p, f):
    banc_gc_dc.dc_ecrire(p, p.r32(F.PTR_DC), bytes(f))


def classe(f, nom):
    """Change la classe ; apparence remise aux premières valeurs (costume, peau, visage, tête, cheveux)."""
    a = F.APPARENCE
    f[a + 0x31] = F.CLASSES.index(nom)
    struct.pack_into("<I", f, a + 0x34, DRAPEAUX[nom])
    for i in range(5):
        struct.pack_into("<H", f, a + 0x38 + 2 * i, 0)


def niveau(f, n, **stats):
    """Niveau n (1 à 200) et stats de base données (atp=..., mst=..., hp=..., ...).
    Le jeu repart de l'EXP : pour changer le niveau, voir niveau_exp."""
    struct.pack_into("<I", f, F.STATS + 0x18, n - 1)
    for k, v in stats.items():
        struct.pack_into("<H", f, F.STATS + 2 * F.NOMS_STATS.index(k), v)


NIVEAUX = 0x8C32A148                                 # player_level_deltas : 9 classes x 200 x 12 octets, EXP cumulée en +8


def niveau_exp(p, f, n):
    """Niveau n et l'EXP cumulée qui va avec (sans elle, le jeu repart de l'EXP et rend l'ancien niveau)."""
    k = f[F.APPARENCE + 0x31]
    exp = p.r32(NIVEAUX + 12 * (200 * k + n - 1) + 8)
    struct.pack_into("<II", f, F.STATS + 0x18, n - 1, exp)
    return exp


def meseta(f, m):
    struct.pack_into("<I", f, F.STATS + 0x20, m)


def objets(f, liste):
    """Inventaire : liste de (données 12 octets, données2 4 octets, équipé) ou de données seules. Remplace tout."""
    f[F.OBJETS:F.OBJETS + F.NB_OBJETS * F.OBJET] = bytes(F.NB_OBJETS * F.OBJET)
    for i, x in enumerate(liste):
        d, d2, eq = (x, b"", False) if isinstance(x, (bytes, bytearray)) else (tuple(x) + (b"", False))[:3]
        o = F.OBJETS + i * F.OBJET
        f[o] = 1
        struct.pack_into("<I", f, o + 4, 0x4C if eq else 0)        # 0x4C : équipé, comme la fiche d'origine
        f[o + 8:o + 0x14] = (bytes(d) + bytes(12))[:12]
        struct.pack_into("<I", f, o + 0x14, 0x00010000 + i)
        f[o + 0x18:o + 0x1C] = (bytes(d2) + bytes(4))[:4]
    f[0] = len(liste)


def techniques(f, niveaux):
    """{numéro de technique : niveau 1..30} ; les autres restent."""
    for t, n in niveaux.items():
        f[F.TECHNIQUES + t] = n - 1


def aller(p, etage, diff=0, variante=(0, 0)):
    """Relance la partie hors ligne à l'étage (la fiche posée est relue) ; rend l'adresse du joueur."""
    banc_gc_dc.dc_aller(p, visite, etage, variante, diff)
    return p.r32(JOUEUR)


def regle(p, n, v=None):
    """Lit (v None) ou écrit l'octet de la règle n."""
    if v is not None:
        p.lua(f"flycast.memory.write8({REGLES + n},{v})")
    return p.lire(REGLES + n, 1)[0]


def s16(p, a):
    return struct.unpack("<h", p.lire(a, 2))[0]


def u16(p, a):
    return struct.unpack("<H", p.lire(a, 2))[0]


def w16(p, a, v):
    p.lua(f"flycast.memory.write16({a},{v & 0xFFFF})")


def w8(p, a, v):
    p.lua(f"flycast.memory.write8({a},{v & 0xFF})")


def trouver_monstres(p, visites=40, attente=60):
    """Pose le joueur sur les objets de l'étage, l'un après l'autre, jusqu'à ce que des monstres vivent ; rend
    [(adresse, relevé)] (banc_gc_dc.dc_monstres). PV du joueur remis au max à chaque pas."""
    import scenes
    j = p.r32(JOUEUR)
    vus = set()
    for _q, _v, x, y, z in scenes.entites(p):
        cle = (round(x / 80), round(z / 80))
        if cle in vus or not -1e5 < x < 1e5:
            continue
        vus.add(cle)
        if len(vus) > visites:
            break
        banc_gc_dc.dc_ecrire(p, j + 0x3C, struct.pack("<3f", x, y + 2, z))
        w16(p, j + 0x330, u16(p, j + 0x198))
        p.images(attente)
        m = banc_gc_dc.dc_monstres(p, j)
        if m:
            return m
    return []
