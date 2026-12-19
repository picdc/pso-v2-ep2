"""Mémoire : carte, tas, VRAM, RAM son et tampons d.rel du jeu d'origine et des patchs 155 à 157. Docs : 11, 260c.

Les décodeurs DC de tools/convert et les lecteurs de vidages de tools/study sont importés sans être testés ici."""
import functools
import importlib
import importlib.util
import struct
import sys
import unittest

import test_image_gdi as G
import test_image_outils as O
from common import BASE, CDI, DECOMP, EXE, REPO, exe, needs, u32
from test_image_outils import chaine, mot, par_image

FIN_EXE = BASE + O.TAILLE_EXE
RESERVE, HOST_FILE = 0x8CF80000, 0x8CFFFC00        # docs/dc/247 §3.1
VIDAGES = DECOMP / "dumps"
TAMPONS = 0x8C28FC28                               # area_direct_compile_buffer_sizes, u32[18] (8C030C28 scene_load_d_rel)
# Boss sans GSL : fichiers chargés par leurs chargeurs, {zone: (normal, Ultime)}
BOSS = {
    0xB: ("BM_BOSS1_DRAGON.BML BM_OBJ_BOSS1_COMMON.BML OBJ_BOSS1_COMMON.PVM",
          "BM_BOSS1_DRAGON_A.BML BM_OBJ_BOSS1_COMMON_A.BML OBJ_BOSS1_COMMON_A.PVM"),
    0xC: ("BM_BOSS2_DE_ROL_LE.BML BM_OBJ_BOSS2_COMMON.BML OBJ_BOSS2_COMMON.PVM",
          "BM_BOSS2_DE_ROL_LE_A.BML BM_OBJ_BOSS2_COMMON.BML OBJ_BOSS2_COMMON_A.PVM"),
    0xD: ("BM_BOSS3_VOLOPT.BML BM_BOSS3_VOLOPT_CAM.BML BM_BOSS3_VOLOPT_CAM2.BML",
          "BM_BOSS3_VOLOPT_AP.BML BM_BOSS3_VOLOPT_CAM.BML BM_BOSS3_VOLOPT_CAM2.BML"),
    0xE: ("DARKFALZ_DAT.BML DARKFALZ_CAM.BML BM_O_BOSS4.BML",) * 2,
}


@functools.lru_cache(None)
def convert(nom):
    if str(REPO / "tools") not in sys.path:
        sys.path.insert(0, str(REPO / "tools"))
    return importlib.import_module("convert." + nom)


@functools.lru_cache(None)
def dc_heap():
    s = importlib.util.spec_from_file_location("dc_heap", REPO / "tools" / "study" / "dc_heap.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def carte(image):
    """Zones de la RAM lues dans le code : [(début, fin, nom)]."""
    r = lambda a: mot(image, a - BASE)
    bsg = r(0x8C40004C)                            # _BSG_END : fin du .bss
    # 8C03071C system_init : début = (_BSG_END arrondi à 32) + 32 ; fin = littéral 8C030820 | segment de _BSG_END
    tas = ((bsg | 0x80000000) & 0xFFFFFFE0) + 0x20, bsg & 0xE0000000 | r(0x8C030820)
    return [
        (r(0x8C34D828), r(0x8C34D830), "pile"),    # _INIT 8C34D788 remplit de « SEGA » de 8C00C000 à 8C00F400
        (BASE, BASE + len(image), "exécutable"),
        (r(0x8C28FBF0), bsg, ".bss"),              # _B_BGN.._BSG_END, mis à zéro par 8C34D7C8 _INITSCT
        (*tas, "tas"),
        *([(RESERVE, HOST_FILE, "extension")] if tas[1] <= RESERVE else []),
        (HOST_FILE, 0x8D000000, "host_file_regs") if tas[1] <= RESERVE else (0x8D000000, 0x8D000000, "fin"),
    ]


def fautes_carte(c):
    out = [f"{n} : {a:08X}..{b:08X} vide ou hors RAM" for a, b, n in c if not 0x8C000000 <= a <= b <= 0x8D000000 or
           a == b and n != "fin"]
    s = sorted(c)
    return out + [f"{x[2]} ({x[1]:08X}) recouvre {y[2]} ({y[0]:08X})" for x, y in zip(s, s[1:]) if y[0] < x[1]]


def bloc(n):
    """Coût d'un syMalloc : unités de 32 octets et en-tête de 32 (8C379C6A)."""
    return (n + 31) // 32 * 32 + 32 if n else 0


def texels(d):
    return convert("maps").pvm_texture_bytes(d) if d[:4] == b"PVMH" else 0


@functools.lru_cache(None)
def contenu(nom):
    """(octets au tas, octets de textures) d'une GSL, d'un BML ou d'un PVM de /PSO."""
    d = O.cdi().lire("/PSO/" + nom)
    h = v = 0
    for n, b in ([(e.name.upper(), e.payload()) for e in convert("gsl").read(d)] if nom.endswith(".GSL") else [(nom, d)]):
        if n.endswith(".BML"):
            for e in convert("bml").read(b).entries:
                h += e.dsize or len(e.data)
                v += texels(e.texture()) if e.tex else 0
        elif n.endswith(".PVM"):
            v += texels(b)
        else:
            h += len(b)
    return h, v


@functools.lru_cache(None)
def zones():
    """Chaque variante de carte : [(zone, Ultime, nom, tas, pointe, VRAM)] (modèle de docs/11 §2.4)."""
    c, out = O.cdi(), []
    t = lambda n: c.fichiers.get("/PSO/SCENE/" + n, (0, 0))[1]
    for ult, l in enumerate((variantes(0x8C32FCB8), variantes(0x8C32FEB8))):
        for z, paires in l.items():
            g = chaine(exe(), u32(0x8C32F8B4 + 4 * z))
            noms = [g.upper()] if g else BOSS[z][ult].split() if z in BOSS else []
            h, v = (sum(x) for x in zip((0, 0), *map(contenu, noms)))
            for tex, var in {(a.upper(), b.upper()) for a, b in paires}:
                fixe = sum(bloc(t(var + s)) for s in ("N.REL", "C.REL", "T.REL", "R.REL", ".TAM", "S.NJ", "S.NJM"))
                pv = {tex + ".PVM", tex + "S.PVM", var + "S.PVM"} & {p[11:] for p in c.fichiers if p.startswith("/PSO/SCENE/")}
                pic = max([bloc(t(var + "D.REL"))] + [bloc(t(p)) for p in pv if t(p) > 0x40000])
                base = fixe + bloc(u32(TAMPONS + 4 * z))
                out.append((z, ult, var, base + h, base + pic, v + sum(texels(c.lire("/PSO/SCENE/" + p)) for p in pv)))
    return out


def variantes(table):
    """{zone: paires} d'une table MapVariationList ; celle des cartes Ultimes passe par l'IP.BIN du CDI."""
    image = exe() if table == 0x8C32FEB8 else exe()[:0x8C32FEB8 - BASE] + exe()[table - BASE:table - BASE + 144] + \
        exe()[0x8C32FEB8 - BASE + 144:]
    return G.variantes_ultimes(image, O.cdi().data(105000, 16))


@functools.lru_cache(None)
def fixes():
    """Parties fixes (tas, VRAM) de chaque vidage pris en terrain : occupation mesurée moins modèle de la zone."""
    h, out = dc_heap(), []
    for p in sorted(VIDAGES.glob("*.bin")):
        r = h.Ram(str(p))
        z = r.s32(h.GL["current_floor"])
        if z and not r.s32(h.GL["quest_floor_maps_active"]):
            v = r.s32(0x8C45C908)                  # current_map_variation
            nom = variantes(0x8C32FCB8)[z][v][1].upper()
            m = next(x for x in zones() if x[2] == nom)
            pris = sum(n for _, n, libre in h.walk(r)[0] if libre is False)
            out.append((p.name, nom, pris - m[3], 0x400000 - h.vram_free(r)[0] - m[5]))
    return out


def fautes_drel(tampons):
    """scene_compile_direct_objects (8C030E2C) : une entrée qui ne tient pas est mise à 0 et arrête sa section."""
    c, out, n = O.cdi(), [], 0
    for table in (0x8C32FCB8, 0x8C32FEB8):
        for z, paires in variantes(table).items():
            for _, var in paires:
                q = convert("maps").direct_compile_size_drel(c.lire(f"/PSO/SCENE/{var.upper()}D.REL"))
                n += 1
                if not 0 < q <= tampons[z]:
                    out.append(f"{var} : {q} octets pour {tampons[z]}")
    return out, n


def anneaux(image):
    """Premier octet des tampons de flux ADX : 0x200000 - ports * 0x4040 (8C36162A mwSndOpenPort)."""
    r, h = lambda a: mot(image, a - BASE), lambda a: struct.unpack_from("<H", image, a - BASE)[0]
    # r8 = 16 - n ; r8 = (r8 << 8) + r8 ; r8 <<= 6 : pas de 0x4040
    assert [h(0x8C361720 + 2 * i) for i in (0, 1, 2, 3, 5, 6, 7)] == [0x7810, 0x6383, 0x4818, 0x383C, 0x4808, 0x4808, 0x4808]
    pas, taille, haut = 0x101 << 6, h(0x8C3617E4), r(0x8C3617F0)
    # 8C10052C snd_adxt_init : 2 flux de musique à 2 voies, 1 flux d'effets à 1 voie ; un port par voie
    musiques, voies, effets = h(0x8C100580) & 0xFF, h(0x8C100552) & 0xFF, h(0x8C100598) & 0xFF
    return haut - (musiques * voies + effets) * pas, pas, taille


def fautes_mlt(b, limite):
    """Banque Manatee : unités {étiquette, banque, adresse AICA, taille, position, taille du fichier, 0, 0}."""
    if b[:4] != b"SMLT":
        return ["étiquette"]
    out, u = [], [struct.unpack_from("<4s7I", b, 0x20 + 0x20 * i) for i in range(mot(b, 8))]
    z = sorted((x[2], x[2] + x[3], x[0] + b"%d" % x[1]) for x in u if x[3])
    if not z or z[0][0] < 0x18000:                 # le pilote MANATEE.DRV est dessous
        out.append("sur le pilote")
    out += [f"{x[2]} recouvre {y[2]}" for x, y in zip(z, z[1:]) if y[0] < x[1]]
    if z[-1][1] > limite:
        out.append(f"finit en {z[-1][1]:#x}, au-dessus de {limite:#x}")
    out += [f"{x[0]}{x[1]} : données hors du fichier ou plus grandes que la place" for x in u
            if x[4] != 0xFFFFFFFF and (x[4] + x[5] > len(b) or x[5] > x[3])]
    return out


def banques():
    """MLT du jeu (/PSO). DPETC/DP2SOUND.MLT est celle de Dream Passport, un autre programme."""
    return {p: O.cdi().lire(p) for p in O.cdi().fichiers if p.startswith("/PSO/") and p.endswith(".MLT")}


@needs(EXE)
class Carte(unittest.TestCase):
    def test_origine(self):
        c = carte(exe())
        self.assertEqual(fautes_carte(c), [])
        self.assertEqual({n: (a, b) for a, b, n in c}["tas"], (0x8C5DDC20, 0x8D000000))
        self.assertEqual(c[2][0], FIN_EXE)         # le .bss commence où finit le fichier
        self.assertEqual(u32(0x8C01002C), 0x8C34D788)   # mot d'entrée lu par KATSUO.SEA : _INIT
        self.assertEqual((u32(0x8C033660), u32(0x8C03366C)), (0x60000, 0x10000))        # obj_heap, alt_heap (8C033498)

    @par_image
    def test_patchs(self, g):
        e = g.exe()[0]
        self.assertEqual(fautes_carte(carte(e)), [])
        fin = carte(e)[3][1]
        # seule la phase 155 a une extension ; 156 et 157 tiennent dans l'exécutable et gardent tout le tas
        self.assertEqual(fin, RESERVE if g.nom == "155" else 0x8D000000)

    @par_image
    def test_tampon_du_chargeur(self, g):
        # 1ST_READ.BIN lit DP_ADDRESS.JPN en 8C800000 ; l'exécutable décodé (8C010000, 0x10241C mots) s'arrête avant,
        # et le paquet d'une extension doit être entier sous sa destination 8CF80000
        n = O.secteurs(g.fichiers["/DP_ADDRESS.JPN"][1]) * 2048
        self.assertLess(BASE + 4 * O.CLE, 0x8C800000)
        self.assertLessEqual(0x8C800000 + n, RESERVE)


@needs(CDI, EXE)
class Son(unittest.TestCase):
    def test_anneaux_adx(self):
        self.assertEqual(anneaux(exe()), (0x1EBEC0, 0x4040, 0x4000))

    def test_banques_sous_les_anneaux(self):
        b = banques()
        self.assertEqual(len([p for p in b if "/SE_" in p]), 17)
        for p, d in b.items():
            self.assertEqual(fautes_mlt(d, anneaux(exe())[0]), [], p)

    def test_pilote(self):
        self.assertLessEqual(O.cdi().fichiers["/PSO/MANATEE.DRV"][1], 0x18000)

    @needs(VIDAGES / "pso-ram.bin")
    def test_anneaux_dans_les_vidages(self):
        # mwg_sb_obj (8C550D58, objets de 0x68) : adresses AICA en +0x38, +0x3C ; nombre de voies lu par les non nuls
        for p in VIDAGES.glob("*.bin"):
            r = dc_heap().Ram(str(p))
            a = {r.u32(0x8C550D58 + 0x68 * i + c) for i in range(8) for c in (0x38, 0x3C)} - {0}
            self.assertEqual(a, {0x200000 - k * 0x4040 for k in range(1, 6)}, p.name)


@needs(CDI, EXE)
class Zones(unittest.TestCase):
    def test_tampons_drel(self):
        f, n = fautes_drel([u32(TAMPONS + 4 * z) for z in range(18)])
        self.assertEqual(f, [])
        self.assertGreater(n, 100)

    @needs(VIDAGES / "pso-ram.bin")
    def test_tas_des_vidages(self):
        """Le parcours des blocs couvre le tas sans trou, et la réserve de 512 Kio de 155 y tient toujours."""
        h = dc_heap()
        self.assertEqual((h.HEAP0, h.HEAPN), carte(exe())[3][:2])
        for p in VIDAGES.glob("*.bin"):
            b, libres = h.walk(h.Ram(str(p)))
            self.assertNotIn(None, [x[2] for x in b], p.name)
            self.assertEqual(b[-1][0] + b[-1][1], h.HEAPN, p.name)
            self.assertEqual({x[0] for x in b if x[2]}, set(libres), p.name)
            self.assertGreater(max(libres.values()), 0x8D000000 - RESERVE, p.name)

    @needs(VIDAGES / "pso-ram.bin")
    def test_modele_etalonne(self):
        """La partie fixe déduite de chaque vidage est la même à 1 % : le modèle de zone vaut pour Forêt 1 et Grottes 1."""
        f = fixes()
        self.assertGreaterEqual(len({x[1] for x in f}), 4)
        tas = [x[2] for x in f]
        self.assertLess(max(tas) - min(tas), min(tas) // 100, f)
        # VRAM : la partie commune dépend de la zone (textures d'objets) ; elle ne bouge pas entre vidages d'une zone
        for z in ("MAP_FOREST01", "MAP_CAVE01"):
            v = [x[3] for x in f if x[1].startswith(z)]
            self.assertLess(max(v) - min(v), min(v) // 100, f)

    @needs(VIDAGES / "pso-ram.bin")
    def test_tas_de_chaque_zone(self):
        """Toute variante, Ultime comprise, tient avec la partie fixe la plus lourde, même sans les 512 Kio de 155."""
        self.assertEqual(fautes_zones(RESERVE), [])
        self.assertEqual(len({x[0] for x in zones()}), 18)

    @needs(VIDAGES / "pso-ram.bin")
    def test_vram_de_chaque_zone(self):
        fixe = max(x[3] for x in fixes())           # Forêt 1
        for p in VIDAGES.glob("*.bin"):            # _nj_tex_max_free_size : 4 Mio de textures
            self.assertEqual(dc_heap().Ram(str(p)).u32(0x8C58CAC8), 0x400000)
        self.assertEqual([x[2] for x in zones() if x[5] + fixe > 0x400000], [])


def fautes_zones(fin_du_tas):
    place = fin_du_tas - carte(exe())[3][0] - max(x[2] for x in fixes())
    return [f"{x[2]} : tas {x[3]}, pointe {x[4]}, place {place}" for x in zones() if max(x[3], x[4]) > place]


@needs(CDI, EXE)
class Mutations(unittest.TestCase):
    def test_carte(self):
        for a, v in ((0x8C030820, 0x0D080000), (0x8C40004C, 0x8CFFFFE0), (0x8C28FBF0, 0x8C400000), (0x8C34D830, 0x8C020000)):
            e = bytearray(exe())
            struct.pack_into("<I", e, a - BASE, v)
            self.assertTrue(fautes_carte(carte(bytes(e))), hex(a))
        # réserve oubliée : le tas irait jusqu'à 8D000000 par-dessus l'extension
        self.assertTrue(fautes_carte(carte(exe()) + [(RESERVE, HOST_FILE, "extension")]))

    def test_mlt(self):
        b = banques()["/PSO/SE_BOSS04.MLT"]
        n = 0x20 + 0x20 * 8                        # dernière unité : finit 544 octets sous les anneaux
        for o, v in ((n + 0xC, mot(b, n + 0xC) + 0x240), (n + 8, mot(b, n + 8) - 0x20), (0x28, 0x10000), (n + 0x10, len(b))):
            d = bytearray(b)
            struct.pack_into("<I", d, o, v)
            self.assertTrue(fautes_mlt(bytes(d), 0x1EBEC0), hex(o))

    def test_drel(self):
        # un tampon plus petit de 0x1000 ne suffit plus pour les zones réglées au plus juste par Sega
        t = [u32(TAMPONS + 4 * z) for z in range(18)]
        for z in (0, 1, 2, 4, 5, 0xB, 0xE):
            self.assertTrue(fautes_drel(t[:z] + [t[z] - 0x1000] + t[z + 1:])[0], hex(z))

    @needs(VIDAGES / "pso-ram.bin")
    def test_zones(self):
        self.assertTrue(fautes_zones(RESERVE - 0x80000))   # une réserve de 1 Mio ne passerait plus
