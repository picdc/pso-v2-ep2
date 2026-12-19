"""Fichiers du disque : GDI contre CDI, exécutable patché contre original, noms ouverts par le jeu. Doc : 260c."""
import functools
import pathlib
import re
import struct
import unittest

import test_image_outils as O
from common import BASE, CDI, DECOMP, EXE, REPO, exe, needs, u32
from test_image_outils import IMAGES, SCRATCH, chaine, mot, par_image

EXTRAIT = SCRATCH / "p141" / "formats" / "dc" / "PSO"
SRC = DECOMP / "build" / "src" / "game"
# docs/dc/254 §1.5 : seuls mots changés par le GDI, {fichier: {position: (CD-R, GD-ROM)}}
MOTS_GD = {
    "/1ST_READ.BIN": {0x24CE0: (0x19ACE, 0xB06E)}, "/2_DP.BIN": {0x28C9D0: (0x19ACE, 0xB06E)},
    "/BROADBAND/FM_UTL.BIN": {0x6A2D0: (0x19ACE, 0xB06E)}, "/SG_DPLDR.BIN": {0x1200: (0x19ACE, 0xB06E)},
    "/MAIGO.BIN": {0x1404: (0x19ABE, 0xB05E), 0x1410: (0x19ACE, 0xB06E)},
}
# Changements permis de l'exécutable : {adresse: mot} et plages de code nouveau (docs 247 §3, 258 §3, 259 §3.3)
GD = {0x8C403CE8: 0xB06E}
P156 = {0x8C2F91F0: 0x8C296F60}
PLAGE156, PLAGE157, TALON = (0x8C296E00, 0x8C296FF0), (0x8C297040, 0x8C297190), (0x8C296D00, 0x8C296DDC)
P157 = {0x8C1E5E58: 0x8C297080, 0x8C23D304: 0x8C2970BC, 0x8C23DDB4: 0x8C2970E0}
REGLES = 0x8C260FA0                               # 4e mot de 157 : cible liée, contrôlée dans PLAGE157
PATCHS = {
    "base": (GD, []),
    "155": ({**GD, 0x8C030820: 0x0CF80000, 0x8C01002C: 0x8C296D00}, [TALON]),
    "156": ({**GD, **P156}, [PLAGE156]),
    "157": ({**GD, **P156, **P157}, [PLAGE156, PLAGE157]),
}


def ecarts(a, b):
    """Positions des mots de 32 bits qui diffèrent."""
    out = []
    for d in range(0, len(a), 4096):
        x, y = a[d:d + 4096], b[d:d + 4096]
        if x != y:
            out += [d + i for i in range(0, len(x), 4) if x[i:i + 4] != y[i:i + 4]]
    return out


def fautes_exe(neuf, nom):
    """L'exécutable d'une image : original + mots attendus + code dans ses plages, rien d'autre."""
    mots, plages = PATCHS[nom]
    vu, out = {}, []
    if len(neuf) != len(exe()):
        return ["taille"]
    for o in ecarts(exe(), neuf):
        a = BASE + o
        if not any(d <= a < f for d, f in plages):
            vu[a] = mot(neuf, o)
    if nom == "157" and not PLAGE157[0] <= vu.pop(REGLES, 0) < PLAGE157[1]:
        out.append("mot des règles du serveur")
    out += [f"{a:08X} : {vu.get(a, u32(a)):08X}, attendu {mots.get(a, u32(a)):08X}"
            for a in sorted(vu.keys() | mots.keys()) if vu.get(a) != mots.get(a)]
    for d, f in plages:
        if any(exe()[d - BASE:f - BASE]):
            out.append(f"{d:08X} : plage occupée dans l'original")
        if not any(neuf[d - BASE:f - BASE]):
            out.append(f"{d:08X} : plage sans code")
    return out


def fautes_contenu(c, g):
    """Chaque fichier du CDI est dans l'image, au même nom, à la même taille et aux mêmes octets, mots GD-ROM à part."""
    out = [f"nom en trop ou absent : {p}" for p in sorted(c.fichiers.keys() ^ g.fichiers.keys())]
    vus = set()
    for p in sorted(c.fichiers.keys() & g.fichiers.keys()):
        (lc, n), (lg, m) = c.fichiers[p], g.fichiers[p]
        if p == "/DP_ADDRESS.JPN" or (lc, lg) in vus:
            continue
        vus.add((lc, lg))
        if n != m:
            out.append(f"{p} : {m} octets au lieu de {n}")
        elif p in MOTS_GD:
            a, b = c.lire(p), g.lire(p)
            fin = len(a) // 4 * 4
            if {o: (mot(a, o), mot(b, o)) for o in ecarts(a[:fin], b[:fin])} != MOTS_GD[p] or a[fin:] != b[fin:]:
                out.append(f"{p} : autre chose que les mots GD-ROM a changé")
        else:
            for d in range(0, O.secteurs(n), 2048):
                k = min(2048, O.secteurs(n) - d)
                if c.data(lc + d, k) != g.data(lg + d, k):
                    out.append(f"{p} : contenu différent vers +{d * 2048}")
                    break
    return out


@needs(CDI, EXE)
class Contenu(unittest.TestCase):
    @par_image
    def test_fichiers_identiques_au_cdi(self, g):
        self.assertEqual(fautes_contenu(O.cdi(), g), [])

    def test_executable_du_cdi(self):
        j = O.cdi().lire("/DP_ADDRESS.JPN")
        self.assertEqual(len(j), O.TAILLE_EXE)
        self.assertTrue(O.decoder(j) == exe(), "décodage différent de dp_address.dec")

    @par_image
    def test_executable_patche(self, g):
        e, reste = g.exe()
        self.assertEqual(fautes_exe(e, g.nom), [])
        self.assertEqual(bool(reste), g.nom == "155")

    @par_image
    def test_code_156_du_patch_newserv(self, g):
        # seconde source du code de 156 : la charge (496 derniers octets) des lignes .binary du patch newserv
        if g.nom not in ("156", "157"):
            return
        s = (REPO / "patches" / "newserv" / "ProgressionOnlineToOffline.s").read_text()
        b = bytes.fromhex("".join(re.findall(r"^\s*\.binary\s+([0-9A-F]+)", s, re.M)))
        d, f = PLAGE156
        self.assertEqual(g.exe()[0][d - BASE:f - BASE], b[d - f:])

    def test_paquet_155(self):
        """Paquet de l'extension : au premier secteur après l'exécutable (docs/dc/247 §3.2)."""
        if not (IMAGES["155"][0] / "track03.bin").exists():
            self.skipTest("image 155 absente")
        self.assertEqual(fautes_paquet(O.gdi("155").lire("/DP_ADDRESS.JPN")), [])

    @needs(EXTRAIT)
    def test_extrait_vient_du_cdi(self):
        c, n = O.cdi(), 0
        for p in EXTRAIT.rglob("*"):
            if p.is_file():
                self.assertTrue(p.read_bytes() == c.lire("/PSO/" + p.relative_to(EXTRAIT).as_posix().upper()), p)
                n += 1
        self.assertGreater(n, 1000)


def fautes_paquet(j):
    o = (O.TAILLE_EXE + 2047) // 2048 * 2048
    if any(j[O.TAILLE_EXE:o]):
        return ["octets entre l'exécutable et le paquet"]
    magie, ver, base, charge, bss, somme, n, zero = struct.unpack_from("<8I", j, o)
    corps = j[o + 32:o + 32 + 8 * n + charge]
    out = []
    if (magie, ver, zero) != (0x584F5350, 1, 0) or charge % 32 or bss % 32 or len(j) != o + 32 + 8 * n + charge:
        out.append("en-tête")
    if sum(struct.unpack(f"<{len(corps) // 4}I", corps[:len(corps) // 4 * 4])) & 0xFFFFFFFF != somme:
        out.append("somme")
    if not (base == 0x8CF80000 and base + charge + bss <= 0x8CFFFC00):   # réserve ; 8CFFFC00 : host_file_regs
        out.append("réserve")
    if [struct.unpack_from("<2I", corps, 8 * i) for i in range(n)] != [(0x8C2F91F0, 0x8CF80160)]:  # docs/dc/257 §3.1
        out.append("branchements")
    return out


# ---- noms ouverts par le jeu -------------------------------------------------------------------------------------
# Absents dès l'origine (absents aussi du GD-ROM PAL de Sega) : la démonstration du salon TGS (modes de démo), les
# fichiers des éditeurs de la machine de développement, un jingle jamais joué (snd_play_jingle 0..3 → index 11..14).
ABSENTS = {
    **dict.fromkeys(["TGS_JAPANESE.SFD", "BATTLE.ADX", *(f"PSO_DEMO_00{i}.BIN" for i in range(1, 7))],
                    "démo de salon, str_TGS_JAPANESE_SFD.c"),
    **dict.fromkeys(["SETENTRY.DAT", "ENEMYENTRY.DAT", "CAMERAENTRY.DAT", "PARTICLEENTRY00.DAT"],
                    "éditeurs : TEditor_save_host_file / host_file_load"),
    "FOGINFO.BIN": "brouillard : fichier de l'éditeur, aucun appel dans le C décompilé",
    "PSO_DEMO.BIN": "fichier VMU écrit par TDemoCtrl (vmu_save_file_8C01024C)",
    "J_CLEAR.ADX": "jingle_file_names[6], jamais joué",
}
# Suffixes ou formats complétés à l'exécution (filename_with_suffix, sprintf), pas des noms entiers
SUFFIXES = {"C.REL", "N.REL", "D.REL", "T.REL", "R.REL", "S.NJ", "AD.DAT", "D.DAT", "O.DAT", "O_D.DAT", "O_C1.DAT",
            "E.DAT", "E_D.DAT", "E_C1.DAT", "JAPANESE.REL",
            "ENGLISH.REL", "GERMAN.REL", "FRENCH.REL", "SPANISH.REL"}
EXT = "adx|acx|afs|bin|bml|dat|drv|fon|gsl|lng|mlt|prs|pr2|pr3|pvm|rel|sfd|tam"


def noms_gsl(b):
    """Index d'une GSL : 256 entrées de 0x30 octets, la première vide termine (8C1A863C gsl_open_archive)."""
    out = {}
    for i in range(256):
        n = b[0x30 * i:0x30 * i + 0x20].split(b"\0")[0].decode("latin1").upper()
        if not n:
            break
        out[n] = struct.unpack_from("<3I", b, 0x30 * i + 0x20)
    return out


@functools.lru_cache(None)
def disque():
    """(fichiers seuls, noms des GSL) du CDI : le jeu est dans /PSO, ses cartes dans SCENE, ses placements dans SET."""
    c = O.cdi()
    gsl = {}
    for p, (lba, _) in c.fichiers.items():
        if p.startswith("/PSO/") and p.endswith(".GSL"):
            gsl[p[5:]] = noms_gsl(c.data(lba, 6))
    return {p.rsplit("/", 1)[1]: p for p in c.fichiers}, gsl


def chaines_de_fichiers(image):
    """Noms de fichiers en dur dans les données du jeu (8C28FB30..8C34D000) : {nom: adresse}. Une chaîne commence après
    un octet non imprimable ; si un pointeur vise l'intérieur du bloc (octet de donnée imprimable devant), il gagne."""
    d, f = 0x8C28FB30 - BASE, 0x8C34D000 - BASE
    cibles = set(struct.unpack(f"<{len(image) // 4}I", image))
    out = {}
    for m in re.finditer(rb"[\x20-\x7e]{5,}(?=\0)", image[d:f]):
        a, t = BASE + d + m.start(), m.group()
        k = next((i for i in range(len(t)) if a + i in cibles), 0)
        n = t[k:].decode()
        if re.fullmatch(rf"[\w\-]+\.({EXT})", n, re.I):
            out[n.upper()] = a + k
    return out


def fautes_noms(noms, seuls, gsl):
    dans = {n for g in gsl.values() for n in g}
    return [f"{n} ({a:08X})" for n, a in sorted(noms.items())
            if n not in seuls and n not in dans and n not in ABSENTS and n not in SUFFIXES and not n.startswith("_")]


def appels():
    """Chargements à nom littéral du C décompilé : [(fonction, adresse de la chaîne)]. Les commentaires sont ôtés."""
    f = ("LoadPvmFileTls|psoLoadTexturePvmFile|load_file|load_file_alloc|load_file_sct|load_rel_file|load_rel_file_into|"
         "snd_play_bgm|load_texture_prs_pvm|load_pr2_pr3|gsl_open_archive|async_file_reader_queue_file|gdFsOpen|"
         "snd_load_se_bank_file|demo_load_packet_file|TMovie_ctor")
    out = set()
    for p in SRC.rglob("*.c"):
        t = re.sub(r"/\*.*?\*/", "", p.read_text(errors="replace"), flags=re.S)
        for m in re.finditer(rf"\b({f})\s*\(([^;]*?)\);", t):
            for s in re.finditer(r"\bs_[^\s,()]*_(8c[0-9a-f]{6})\b(?: \+ (\d+))?", m[2]):
                a = int(s[1], 16) + int(s[2] or 0)
                if a < 0x8C419060:                # au-delà : tampon du .bss, nom fait à l'exécution
                    out.add((m[1], a))
    return sorted(out)


def fautes_appels(l, image, seuls, gsl):
    dans = {n for g in gsl.values() for n in g}
    out = []
    for f, a in l:
        n = (chaine(image, a) or "?").upper()
        n = {"load_texture_prs_pvm": [n + ".PRS"], "load_pr2_pr3": [n + ".PR2", n + ".PR3"]}.get(f, [n])
        # le lecteur asynchrone, gdFs, ADXT et les films n'ouvrent que des fichiers seuls (arch/11 §5, §11.4)
        seul = f in ("async_file_reader_queue_file", "gdFsOpen", "snd_play_bgm", "TMovie_ctor", "gsl_open_archive",
                     "load_texture_prs_pvm")
        out += [f"{f}({x}) {a:08X}" for x in n if x not in ABSENTS and x not in seuls and (seul or x not in dans)]
    return out


@needs(CDI, EXE)
class Noms(unittest.TestCase):
    def test_noms_en_dur(self):
        noms = chaines_de_fichiers(exe())
        self.assertGreater(len(noms), 500)
        self.assertEqual(fautes_noms(noms, *disque()), [])

    def test_exceptions_encore_utiles(self):
        # une exception qui ne correspond plus à rien, ou à un fichier présent, doit être retirée
        noms, (seuls, gsl) = chaines_de_fichiers(exe()), disque()
        for n in ABSENTS:
            self.assertIn(n, noms)
            self.assertNotIn(n, seuls)

    @needs(SRC)
    def test_appels_a_nom_litteral(self):
        l = appels()
        self.assertGreater(len(l), 150)
        self.assertEqual(fautes_appels(l, exe(), *disque()), [])

    def test_tables_par_zone(self):
        """Archive GSL (8C32F8B4), banque de sons (8C3081D8) et cartes normales (8C32FCB8) de chaque zone."""
        seuls, _ = disque()
        gsl = [chaine(exe(), u32(0x8C32F8B4 + 4 * i)) for i in range(18)]
        self.assertEqual([i for i in range(18) if not gsl[i]], [11, 12, 13, 14, 15])   # boss et salon : pas de GSL
        for n in filter(None, gsl + [chaine(exe(), u32(0x8C3081D8 + 4 * i)) for i in range(16)]):
            self.assertIn(n.upper(), seuls)
        for z in range(18):
            p, n = u32(0x8C32FCB8 + 8 * z), u32(0x8C32FCBC + 8 * z)
            self.assertGreater(n, 0)
            for k in range(n):
                tex, var = (chaine(exe(), u32(p + 8 * k + c)).upper() for c in (0, 4))
                for x in (tex + ".PVM", var + "N.REL", var + "C.REL"):
                    self.assertIn("/PSO/SCENE/" + x, O.cdi().fichiers, f"zone {z:X} variante {k}")

    def test_tailles_attendues(self):
        # 8C0E9E68 gd_files_match_sizes : films (8C290E68) et musiques (8C290E98), listes {nom, taille} finies par 0
        c = O.cdi()
        for a, mini in ((0x8C290E68, 5), (0x8C290E98, 30)):
            n = 0
            while u32(a + 4):
                nom = chaine(exe(), u32(a)).upper()
                self.assertEqual(c.fichiers["/PSO/" + nom][1], u32(a + 4), nom)
                a, n = a + 8, n + 1
            self.assertGreaterEqual(n, mini)

    def test_nombre_de_fichiers_afs(self):
        """Partitions AFS : 8C30119C {partition, nombre, nom, noms} × 14 (8C034A70), puis les objets (8C194160)."""
        c = O.cdi()
        t = [(chaine(exe(), u32(0x8C30119C + 16 * i + 8)), u32(0x8C30119C + 16 * i + 4)) for i in range(14)]
        for nom, n in t + [("ItemTexture.afs", 0xEB), ("ItemModel.afs", 0xE4)]:
            b = c.data(c.fichiers["/PSO/" + nom.upper()][0])
            self.assertEqual((b[:4], mot(b, 4)), (b"AFS\0", n), nom)


class Mutations(unittest.TestCase):
    def setUp(self):
        d = IMAGES["base"][0]
        if not (d / "track03.bin").exists() or not CDI.exists():
            self.skipTest("GDI de base ou CDI absent")
        self.g = O.gdi("base")

    def test_contenu(self):
        c, g = O.cdi(), self.g
        lba = g.fichiers["/PSO/ITEMPMT.PRS"][0]
        self.assertTrue(fautes_contenu(c, g.muter(lba, 100, bytes([g.data(lba)[100] ^ 1]))))
        lba = g.fichiers["/MAIGO.BIN"][0] + 2
        self.assertTrue(fautes_contenu(c, g.muter(lba, 0x410, struct.pack("<I", 0x19ACE))))   # mot CD-R oublié
        self.assertTrue(fautes_contenu(c, g.muter(lba, 0x500, b"\x5a\xa5")))

    def test_executable(self):
        for nom in PATCHS:
            if not (IMAGES[nom][0] / "track03.bin").exists():
                continue
            e = O.gdi(nom).exe()[0]
            for a in (0x8C012884, 0x8C297200, *PATCHS[nom][0]):
                o = a - BASE
                self.assertTrue(fautes_exe(e[:o] + bytes([e[o] ^ 1]) + e[o + 1:], nom), f"{nom} {a:08X}")
            self.assertTrue(fautes_exe(e, "base" if nom != "base" else "156"))

    def test_paquet(self):
        if not (IMAGES["155"][0] / "track03.bin").exists():
            self.skipTest("image 155 absente")
        j = O.gdi("155").lire("/DP_ADDRESS.JPN")
        for o in (0x409060, 0x409800, 0x409808, 0x409820, 0x409824, 0x409900):
            self.assertTrue(fautes_paquet(j[:o] + bytes([j[o] ^ 1]) + j[o + 1:]), hex(o))

    def test_noms(self):
        seuls, gsl = disque()
        noms = chaines_de_fichiers(exe())
        for n in ("MANATEE.DRV", "SE_BOSS04.MLT", "ITEMTEXTURE.AFS"):
            self.assertTrue(fautes_noms(noms, {k: v for k, v in seuls.items() if k != n}, gsl), n)
        a = noms["SE_BOSS04.MLT"] - BASE
        self.assertTrue(fautes_noms(chaines_de_fichiers(exe()[:a] + b"x" + exe()[a + 1:]), seuls, gsl))

    @needs(SRC)
    def test_appels(self):
        seuls, gsl = disque()
        self.assertTrue(fautes_appels(appels(), exe(), {k: v for k, v in seuls.items() if k != "PLYMOTIONDATA.PR3"}, gsl))
