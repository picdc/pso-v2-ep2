"""GDI : fichier .gdi, pistes, secteurs (EDC/ECC), IP.BIN, ISO9660, mots GD-ROM. Docs : docs/dc/254, 260c."""
import binascii
import random
import re
import struct
import unittest

import test_image_outils as O
from common import BASE, CDI, DECOMP, SLOW, exe, needs, sha1, slow, u32
from test_image_outils import HD, HD_DONNEES, HD_FIN, IMAGES, RAW, par_image, mot

FAD_PISTE, FAD_PVD = 0xB05E, 0xB06E               # 45000 + 150, puis + 16 (docs/dc/254 §1.5)
GDG_FS_PVD = 0x8C403CE8                           # symbols/globals.csv ; mot suivant : gdg_fs_def_tmode = 1


def fautes_gdi(texte, tailles):
    """Format du .gdi (docs/dc/254 §1.1) ; tailles : {fichier: octets}."""
    out = []
    if not texte.endswith(b"\r\n") or b"\n" in texte.replace(b"\r\n", b""):
        out.append("fins de ligne autres que CRLF")
    l = [x.split() for x in texte.decode("ascii").split("\r\n") if x]
    if l[0] != ["3"] or len(l) != 4 or any(len(x) != 6 for x in l[1:]):
        return out + ["nombre de pistes ou de champs"]
    fin = -150
    for no, (n, lba, typ, sect, nom, dec) in enumerate(l[1:], 1):
        lba, sect = int(lba), int(sect)
        if (int(n), int(typ), sect, int(dec)) != (no, (4, 0, 4)[no - 1], RAW, 0):
            out.append(f"piste {no} : numéro, type, secteur ou décalage")
        if nom not in tailles or tailles[nom] % RAW or not tailles[nom]:
            out.append(f"piste {no} : fichier absent ou taille non multiple de {RAW}")
            continue
        if lba < fin + 150 or no == 1 and lba:    # prégap de 150 secteurs
            out.append(f"piste {no} : LBA {lba} dans la piste précédente ou son prégap")
        fin = lba + tailles[nom] // RAW
        if no == 2 and fin > HD - 150:
            out.append("basse densité : déborde dans la zone haute densité")
        if no == 3 and (lba, fin) != (HD, HD_FIN):
            out.append("piste 3 : pas en 45000..549150")
    return out


def fautes_ip(ip, g):
    """IP.BIN d'un GD-ROM (docs/dc/254 §1.3)."""
    out = []
    if ip[:32] != b"SEGA SEGAKATANA SEGA ENTERPRISES" or ip[0x100:0x104] != b"TOC1":
        out.append("matériel, éditeur ou TOC1")
    # informations de périphérique : CRC-16 CCITT (départ FFFF) du numéro de produit et de la version
    if ip[0x20:0x2F] != b"%04X GD-ROM1/1 " % binascii.crc_hqx(ip[0x40:0x50], 0xFFFF):
        out.append("CRC ou support")
    if "/" + ip[0x60:0x70].decode().strip() not in g.fichiers:
        out.append("fichier de démarrage absent du disque")
    if mot(ip, 0x6004) != 0xAC010000:
        out.append(f"saut final {mot(ip, 0x6004):08X} : pas le début de 1ST_READ.BIN")
    if (mot(ip, 0x104), mot(ip, 0x288) >> 16, mot(ip, 0x28C) >> 16, mot(ip, 0x290)) != (
            0x41000000 | HD + 150, 0x4103, 0x4103, 0x41000000 | g.fin + 150):
        out.append("TOC : piste 3 ou fin de disque")
    return out


def fautes_iso(g):
    """Étendues, recouvrements, table des chemins, place déclarée. Les partages attendus sont dans Iso.partages()."""
    out = list(g.fautes)
    if out:
        return out
    prises = [(HD, HD + 18, "IP.BIN et descripteurs")]
    vol, pt = g._double(g.pvd, 80, "volume"), g._double(g.pvd, 132, "tables")
    if len(g.fautes) or HD + vol != g.fin or mot(g.pvd, 144) or mot(g.pvd, 152):
        out.append("PVD : volume ou tables facultatives")
    tables = []
    for ordre, o in (("<", 140), (">", 148)):
        lba = struct.unpack_from(ordre + "I", g.pvd, o)[0]
        prises.append((lba, lba + O.secteurs(pt), "table " + ordre))
        b, i, t = g.data(lba, O.secteurs(pt)), 0, []
        while i < pt:
            n, (x, parent) = b[i], struct.unpack_from(ordre + "IH", b, i + 2)
            t.append((b[i + 8:i + 8 + n], x, parent))
            i += 8 + n + n % 2
        tables.append(t)
    chemins = []                                  # chemin complet de chaque entrée, par le numéro du parent
    for nom, x, parent in tables[0]:
        chemins.append(("/" if nom == b"\0" else chemins[parent - 1][0] + nom.decode() + "/", x))
    if tables[0] != tables[1] or dict(chemins) != {p: r[0] for p, r in g.reps.items()} or len(chemins) != len(g.reps):
        out.append("tables des chemins L et M : différentes, ou autres que l'arborescence")
    prises += [(l, l + O.secteurs(n), p) for p, (l, n, _) in g.reps.items()]
    prises += [(l, l + max(1, O.secteurs(n)), p) for p, (l, n) in
               {e: (p, e) for p, e in sorted(g.fichiers.items())}.values()]   # une étendue partagée compte une fois
    prises.sort()
    for a, b in zip(prises, prises[1:]):
        if b[0] < a[1]:
            out.append(f"recouvrement : {a[2]} et {b[2]}")
    if prises[-1][1] > HD_DONNEES:
        out.append(f"{prises[-1][2]} : au-delà de 548999")
    return out


def fautes_gdfs(g, image):
    """Mots lus par gdfs_mount_disc (8C3757CE) : le descripteur du volume est là où le jeu le cherche."""
    fad = mot(image, GDG_FS_PVD - BASE)
    out = []
    if (fad, mot(image, GDG_FS_PVD - BASE + 4)) != (FAD_PVD, 1):
        out.append(f"gdg_fs_pvd {fad:X}")
    if not g.base <= fad - 150 < g.fin or g.data(fad - 150)[1:6] != b"CD001":
        out.append("pas de PVD au FAD lu par le jeu")
    return out


def variantes_ultimes(image, ip):
    """map_variations_ultimate (8C32FEB8) lue comme 8C1A9F28 map_variations_get_pairs, dans la RAM du jeu :
    l'exécutable en 8C010000 et l'IP.BIN, que le BIOS laisse en 8C008000. Rend {zone: [(base, variante)]}."""
    ram = ip + image                              # 8C008000..8C010000 puis l'exécutable
    d = {}
    for z in range(18):
        p, n = struct.unpack_from("<II", image, 0x8C32FEB8 + 8 * z - BASE)
        d[z] = [tuple(O.chaine(ram, mot(ram, p + 8 * k + c - 0x8C008000), 0x8C008000) for c in (0, 4)) for k in range(n)]
    return d


def fautes_variantes(v, fichiers):
    return [f"zone {z:X} variante {k} : {paire}" for z, l in v.items() for k, paire in enumerate(l)
            if None in paire or not {f"/PSO/SCENE/{paire[0].upper()}.PVM", f"/PSO/SCENE/{paire[1].upper()}N.REL"} <= fichiers.keys()]


class Gdi(unittest.TestCase):
    @par_image
    def test_fichier_gdi_et_pistes(self, g):
        t = {p.name: p.stat().st_size for p in g.dossier.iterdir()}
        self.assertEqual(fautes_gdi(g.texte, t), [])

    @par_image
    def test_sha1_de_la_documentation(self, g):
        for l in (g.dossier / "SHA1SUMS").read_text().splitlines():
            s, f = l.split()
            if f != "track03.bin":
                self.assertEqual(sha1(g.dossier / f), s, f)
            else:
                self.assertEqual(s, IMAGES[g.nom][1])
                if SLOW:
                    self.assertEqual(sha1(g.dossier / f), s)

    @par_image
    def test_secteurs_echantillon(self, g):
        r = random.Random(158)
        l = sorted(set(range(HD, HD + 90)) | set(r.sample(range(HD, g.fin), 2000)) | {g.fin - 1})
        self.assertEqual(O.fautes_secteurs(b"".join(map(g.raw, l)), l), [])
        t1 = (g.dossier / "track01.bin").read_bytes()
        self.assertEqual(O.fautes_secteurs(t1, range(len(t1) // RAW)), [])

    @par_image
    @slow
    def test_secteurs_tous(self, g):
        for d in range(HD, g.fin, 4096):
            l = range(d, min(d + 4096, g.fin))
            self.assertEqual(O.fautes_secteurs(g.mm[(d - HD) * RAW:(d - HD + len(l)) * RAW], l)[:5], [])

    @par_image
    def test_piste_audio_muette(self, g):
        self.assertFalse(any((g.dossier / "track02.raw").read_bytes()))

    @par_image
    def test_fin_de_zone_vide(self, g):
        # les GD-ROM laissent 549000..549149 vides (docs/dc/254 §1.1) ; l'outil annonce aussi la place libre à zéro
        haut = max(l + O.secteurs(n) for l, n in g.fichiers.values())
        for d in [*range(haut, HD_DONNEES, 9973), *range(HD_DONNEES, HD_FIN)]:
            self.assertFalse(any(g.data(d)), d)

    @par_image
    def test_ip_bin(self, g):
        self.assertEqual(fautes_ip(g.data(HD, 16), g), [])

    @par_image
    @needs(CDI)
    def test_ip_bin_seuls_ecarts_documentes(self, g):
        # docs/dc/254 §1.3 : le saut, et les 27 mots de +0x150 (dont le sens est contrôlé par le test suivant)
        a = O.cdi().data(105000, 16)
        permis = set(range(0x6004, 0x6008)) | set(range(0x150, 0x1BC))
        b = g.data(HD, 16)
        self.assertEqual([hex(i) for i in range(len(a)) if a[i] != b[i] and i not in permis], [])

    @needs(CDI)
    def test_cdi_variantes_ultimes(self):
        """Référence : sur le CDI, les 18 listes Ultimes se résolvent toutes, grâce à l'IP.BIN pour cinq zones."""
        c = O.cdi()
        v = variantes_ultimes(exe(), c.data(105000, 16))
        self.assertEqual(fautes_variantes(v, c.fichiers), [])
        self.assertEqual(v[10][0], ("map_aancient03", "map_aancient03_00"))
        self.assertEqual([u32(0x8C32FF08)] + [u32(a) for a in (0x8C32FD8C, 0x8C32FDE4, 0x8C32FE14, 0x8C32FE44)],
                         [0x8C008150, 0x8C008178, 0x8C008187, 0x8C008196, 0x8C0081A8])

    @needs(CDI, DECOMP / "dumps" / "pso-ram.bin")
    def test_ip_bin_reste_en_ram(self):
        # vidage vierge, jeu lancé : ces octets sont toujours ceux de l'IP.BIN du disque
        r = (DECOMP / "dumps" / "pso-ram.bin").read_bytes()
        self.assertEqual(r[0x8150:0x81BC], O.cdi().data(105000)[0x150:0x1BC])

    @par_image
    def test_gdi_variantes_ultimes(self, g):
        """Le jeu de l'EP lit dans l'IP.BIN (8C008150..8C0081BB) la liste de Ruines 3 Ultime et quatre noms de carte.
        Un GDI qui efface ces octets casse Ruines 3 Ultime et la variante 5 de Grottes 1, 3 et Mines 1, 2."""
        self.assertEqual(fautes_variantes(variantes_ultimes(g.exe()[0], g.data(HD, 16)), g.fichiers), [])

    @par_image
    def test_iso(self, g):
        self.assertEqual(fautes_iso(g), [])
        self.assertEqual(len(g.reps), 16)

    @par_image
    def test_partages_d_origine(self, g):
        # docs/dc/254 §1.6 : film (cinq langues) et trois paires de musiques ; rien de plus, rien de moins
        attendu = {frozenset("/PSO/" + x for x in l.split()) for l in (
            "PSO_OP3600.SFD PSO_OP3600E.SFD PSO_OP3600F.SFD PSO_OP3600G.SFD PSO_OP3600S.SFD",
            "MACHINE.ADX MACHIN_B.ADX", "DUEL1.ADX MAMBO.ADX", "CHU_F.ADX DUEL2.ADX")}
        self.assertEqual(g.partages(), attendu)
        if CDI.exists():
            self.assertEqual(O.cdi().partages(), attendu)

    @par_image
    def test_mots_gdrom_du_jeu(self, g):
        # le code de montage compare la piste 3 à 0xB05E (erreur -0x33, 8C3757CE) : c'est bien le LBA de la piste
        self.assertEqual(FAD_PISTE, HD + 150)
        self.assertEqual(fautes_gdfs(g, g.exe()[0]), [])

    @par_image
    def test_mots_gdrom_des_programmes(self, g):
        # aucun programme ne garde un FAD de CD-R : 0x19ACE (PVD) ou 0x19ABE (piste), en clair ou sous le XOR
        cdr = [struct.pack("<I", v ^ k) for v in (0x19ACE, 0x19ABE) for k in (0, O.CLE)]
        for p in g.fichiers:
            if re.search(r"^(/[^/]+|/BROADBAND/[^/]+)\.(BIN|JPN|SEA|DRV|INI)$", p):
                b = g.lire(p)
                for c in cdr:
                    i = b.find(c)
                    while i >= 0:
                        self.assertNotEqual(i % 4, 0, f"{p}+{i:#x}")
                        i = b.find(c, i + 1)
        for p, o in (("/1ST_READ.BIN", 0x24CE0), ("/2_DP.BIN", 0x28C9D0), ("/BROADBAND/FM_UTL.BIN", 0x6A2D0)):
            self.assertEqual(struct.unpack_from("<2I", g.lire(p), o), (FAD_PVD, 1), p)   # gdg_fs_pvd, def_tmode

    @par_image
    def test_demarrage_en_clair(self, g):
        # un GD-ROM ne désembrouille pas : 1ST_READ.BIN commence par le talon SH-4 du jeu (nop ×2) et nomme ses fichiers
        b = g.lire("/1ST_READ.BIN")
        self.assertEqual(b[:0x2C], exe()[:0x2C])
        for n in (b"iwashi.sea", b"katsuo.sea", b"dp_address.jpn"):
            self.assertIn(n, b)
            self.assertIn("/" + n.decode().upper(), g.fichiers)


class Mutations(unittest.TestCase):
    """Contre-épreuves : une copie abîmée en mémoire doit être refusée."""

    def setUp(self):
        for nom, (d, _) in IMAGES.items():
            if (d / "track03.bin").exists():
                self.g = O.gdi(nom)
                return
        self.skipTest("aucun GDI")

    def test_fichier_gdi(self):
        t = {p.name: p.stat().st_size for p in self.g.dossier.iterdir()}
        x = self.g.texte
        for a, b in ((b"45000", b"45150"), (b" 2352 track03", b" 2048 track03"), (b"450 0", b"400 0"), (b"\r\n", b"\n"),
                     (b"track02.raw", b"track04.raw")):
            self.assertTrue(fautes_gdi(x.replace(a, b, 1), t), a)
        self.assertTrue(fautes_gdi(x, {**t, "track03.bin": t["track03.bin"] - RAW}))

    def test_secteur(self):
        lba = HD + 16
        bon = bytearray(self.g.raw(lba))
        for pos, quoi in ((5, "synchro"), (13, "en-tête"), (500, "EDC"), (2065, "EDC"), (2070, "réserve"),
                          (2100, "ECC P"), (2300, "ECC Q")):
            s = bon.copy()
            s[pos] ^= 0x10
            f = O.fautes_secteurs(bytes(s), [lba])
            self.assertTrue(any(quoi in x for x in f), (pos, f))
        self.assertTrue(O.fautes_secteurs(bytes(bon), [lba + 1]))

    def test_ip(self):
        ip = self.g.data(HD, 16)
        for pos, v in ((0x6004, struct.pack("<I", 0xAC00E1A0)), (0x104, b"\x5f"), (0x290, b"\0"), (0x62, b"X"), (0x45, b"9"),
                       (0x25, b"C")):
            self.assertTrue(fautes_ip(ip[:pos] + v + ip[pos + len(v):], self.g), hex(pos))

    def test_iso(self):
        g, r = self.g, self.g.reps["/PSO/"][0]
        sec, i, l = g.data(r), 0, []
        while sec[i]:
            l.append(i)
            i += sec[i]
        a, b = l[3], l[4]
        double = lambda v: struct.pack("<I", v) + struct.pack(">I", v)
        self.assertTrue(fautes_iso(g.muter(r, a + 2, b"\xff")))                           # un seul ordre d'octets
        self.assertTrue(fautes_iso(g.muter(r, a + 2, double(mot(sec, b + 2) + 1))))       # recouvrement
        self.assertTrue(fautes_iso(g.muter(r, a + 2, double(HD_DONNEES))))                # hors de la zone
        self.assertTrue(fautes_iso(g.muter(r, a + 33, b"ZZZ")))                           # tri
        self.assertTrue(fautes_iso(g.muter(HD + 16, 80, double(1000))))                   # volume
        self.assertTrue(fautes_iso(g.muter(HD + 16, 1, b"X")))                            # PVD
        self.assertTrue(fautes_iso(g.muter(mot(g.pvd, 140), 12, b"Z")))                   # table des chemins
        self.assertNotEqual(g.muter(r, a + 2, sec[b + 2:b + 18]).partages(), g.partages())  # partage nouveau

    def test_gdfs(self):
        self.assertTrue(fautes_gdfs(self.g, exe()))                                      # l'exécutable du CD-R

    @needs(CDI)
    def test_variantes(self):
        c = O.cdi()
        ip = c.data(105000, 16)
        for pos in (0x150, 0x178, 0x1A8):
            self.assertTrue(fautes_variantes(variantes_ultimes(exe(), ip[:pos] + b"\xff" + ip[pos + 1:]), c.fichiers))
        # cause du défaut des GDI : les 108 octets de l'IP.BIN du CDI remis en place suffisent
        g = self.g.muter(HD, 0x150, ip[0x150:0x1BC])
        self.assertEqual(fautes_variantes(variantes_ultimes(g.exe()[0], g.data(HD, 16)), g.fichiers), [])
