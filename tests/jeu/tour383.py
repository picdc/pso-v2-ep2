#!/usr/bin/env python3
"""Phase 383 (docs/dc/620-brouillards-ep2.md) : zones de brouillard de l'épisode 2, Dreamcast (Flycast) contre GameCube (Dolphin).

  python3 -I tests/jeu/tour383.py gc|dc|planche --sortie DIR [--gdi DISC.gdi] [--arrets CLE,CLE]

Reprend tests/jeu/tour382.py avec un arrêt par zone de brouillard (même carte, même point, même angle), en Normal et en Ultimate.
En plus : l'entrée de brouillard active et sa couleur, dans le champ `brume` de gc.json et dc.json."""
import pathlib
import struct
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tour382 as V  # noqa: E402

T, U = V.T, V.U
P383 = U.REPO.parent / "scratch" / "p383"
U.P392 = T.P390 = P383
T.DC_BASE[17] = 17

# (clé, étage, point, angle, nom) ; points : au sol, à l'intérieur du rayon de la zone, vers la vue la plus longue
POINTS = [
    ("est7", 7, (-250.0, -40.5, 160.0), 16384, "Jungle Est, salle 7 (entrée 69)"),
    ("est8", 7, (-318.7, -67.0, -789.5), 18432, "Jungle Est, salle 8 (entrée 69)"),
    ("tour1", 17, (-9918.3, -1.0, -10374.3), 6144, "Tour, salle 1 (entrée 79)"),
    ("tour3", 17, (-118.3, -1.0, -174.3), 6144, "Tour, salle 3 (entrée 78)"),
    ("tour30", 17, (20114.8, 0.0, 109.3), 40960, "Tour, salle 30 (entrée 76)"),
    ("haut20", 10, (-480.0, -3.0, 480.0), 49152, "Fonds marins haut, salle 20 (entrée 102)"),
    ("haut71", 10, (770.0, -30.0, 960.0), 16384, "Fonds marins haut, salle 71 (entrée 101)"),
    ("haut90", 10, (170.0, 30.0, 0.0), 49152, "Fonds marins haut, salle 90 (entrée 103)"),
    ("bas20", 11, (1010.0, -23.0, 0.0), 49152, "Fonds marins bas, salle 20 (entrée 106)"),
    ("bas71", 11, (-20.0, -20.0, 0.0), 16384, "Fonds marins bas, salle 71 (entrée 105)"),
    ("bas95", 11, (-622.5, -20.0, -280.0), 51200, "Fonds marins bas, salle 95 (entrée 107)"),
]
U.ARRETS[:] = [(f"{cle}-{'nu'[d // 3]}", 2, e, e, f"{nom}, {'Ultimate' if d else 'Normal'}", "vue",
                dict(variante=(0, 0), point=pt, angle=an, difficulte=d)) for d in (0, 3) for cle, e, pt, an, nom in POINTS]
T.ARRETS = U.ARRETS

BRUME = {}


def gc_brume(c, *a, **k):
    m = c.mem
    f = m.u32(0x80502190)
    n = m.u32(f + 0x184)
    BRUME.update(entree=struct.unpack(">i", m.lire(m.u32(f + 0x174 + 4 * n) + 0x40, 4))[0], couleur=hex(m.u32(f + 0x188) & 0xFFFFFF),
                 fin_debut=[round(v, 1) for v in struct.unpack(">2f", m.lire(f + 0x18C, 8))])
    return gc_sequence(c, *a, **k) | {"brume": dict(BRUME)}


def dc_brume(p, *a, **k):
    s = p.r32(0x8C4E928C + 4 * p.r32(0x8C4E929C))
    b = dict(entree=struct.unpack("<i", p.lire(s + 0x40, 4))[0], couleur=hex(p.r32(0x8C4E92A0) & 0xFFFFFF),
             loin=round(struct.unpack("<f", p.lire(0x8C4E92A4, 4))[0], 1))
    return dc_sequence(p, *a, **k) | {"brume": b}


def gc_poser(c, j, point, angle, fois=6):
    """Les salles de la Tour sont à 10 000 unités l'une de l'autre : la caméra met jusqu'à une minute à rejoindre le joueur."""
    poser(c, j, point, angle, fois)
    m, vue = c.mem, lambda: struct.unpack(">i", m.lire(m.u32(m.u32(0x80502190) + 0x174) + 0x40, 4))[0]
    if abs(point[0]) > 5000 or abs(point[2]) > 5000:
        f, fin = m.u32(0x80502190), time.time() + 150
        while m.u32(f + 0x184) == 0 and time.time() < fin:
            time.sleep(2)
        poser(c, j, point, angle, 2)
    T.log(P383, cote="gc", quoi="base", entree=vue())


def dc_aller(p, visite, etage, variante, diff):
    """La Tour (étage 17) n'est pas rattachée à la zone 0x12 hors quête : la zone est écrite aussi. Puis 999 PV, comme au GC."""
    if etage == 17:
        B, a = T.B, T.B.DC_ETAGES + 12 * 17
        p.lua(f"""local fm=flycast.memory
          fm.write32({visite.DIFF},{diff}); fm.write32({visite.DIFF2},{diff}); fm.write32({visite.DEPART},17)
          fm.write32({visite.TRAMES},0); fm.write32({visite.MODE + 4},{visite.HORS_LIGNE}); fm.write32({visite.MODE + 16},1)
          return function(k)
            if fm.read32({B.DC_ACTIF})==3 then fm.write32({a},0x12); fm.write32({a + 4},17); fm.write32({a + 8},0)
              fm.write32({B.DC_VARIANTES + 8 * 17},17); fm.write32({B.DC_VARIANTES + 8 * 17 + 4},0) end
            return k>5 and fm.read32({visite.DEPART})==0xFFFFFFFF or k>1200 end""", 60)
        visite.avance(p, 17)
        r = dict(variante_lue=[p.r32(B.DC_VARIANTES + 8 * 17), 0])
    else:
        r = aller(p, visite, etage, variante, diff)
    j = p.r32(visite.JOUEUR)
    for champ in ("pvmax", "pv"):
        T.B.dc_ecrire(p, j + T.B.DC[champ], struct.pack("<H", 999))
    return r


def dc_monstres(p, j):
    """Appelée une fois le joueur posé : même attente de la caméra à la Tour que gc_poser."""
    x, _y, z = struct.unpack("<3f", p.lire(j + T.B.DC["pos"], 12))
    if abs(x) > 5000 or abs(z) > 5000:
        for _ in range(60):
            if p.r32(0x8C4E929C):
                break
            p.images(120)
    return monstres(p, j)


gc_sequence, dc_sequence, aller, poser, monstres = T.gc_sequence, T.dc_sequence, T.dc_aller, U.gc_poser, T.B.dc_monstres
T.gc_sequence, T.dc_sequence, T.dc_aller, U.gc_poser = gc_brume, dc_brume, dc_aller, gc_poser
T.B.dc_monstres = dc_monstres

if __name__ == "__main__":
    sys.exit(U.main())
