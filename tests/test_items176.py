"""Phase 176, objets du Temple : fiches, textes, modèles, textures ; table de l'extension, boutiques."""
import collections
import functools
import json
import pathlib
import struct
import sys
import tempfile
import unittest
import unittest.mock

import test_donnees_objets as objets
from common import REPO, functions, needs, tool
from test_code_machine import LOG, USER, Machine, Script, _run, log_entries, needs_build, needs_qemu
from test_donnees_lecture import SOURCE, afs, disque

GC = REPO / "disc" / "extract" / "files"
FIRST, LAST = 0x254, 0x348
ARMES = [(0, 0x0B, 7), (0, 2, 8), (0, 2, 9), (0, 2, 10), (0, 2, 11), (0, 1, 8), (0, 1, 9), (0, 16, 7), (0, 16, 8)]
BOUCLIERS = [(1, 2, 0x3A + k) for k in range(5)]
UNITES = [(1, 3, 0x44 + k) for k in range(6)]
ARMES_178 = [(0, 3, 8), (0, 3, 9), (0, 7, 8), (0, 5, 8)]             # YAMATO, ASUKA, RED SCORPIO, MAHU
OUTILS = [(3, 14, 0x25 + k) for k in range(5)]                      # Moola, Parts of EGG BLASTER (179), trois Amplifier (183)
MERGES = [(1, 2, 0x3F + k) for k in range(3)]                       # RESTA, BARTA, ZONDE MERGE (183)
CADEAUX = [(3, 14, 0x2A + k) for k in range(3)]                     # AddSlot, Easter Egg, Jack-O'-Lantern (185)
NEUFS = ARMES + BOUCLIERS + UNITES + ARMES_178 + OUTILS + MERGES + CADEAUX
ARMES_186 = [(0, 7, 9), (0, 1, 10), (0, 5, 9), (0, 5, 10)]           # GUILTY LIGHT, DB's SWORD, GREENILL et REDRIA CARD
NEUFS += ARMES_186 + [(3, 14, 0x2D + k) for k in range(4)] + [(1, 2, 0x42 + k) for k in range(4)]   # outils et MERGE (186)
ARMES_187 = [(0, 5, 11), (0, 5, 12), (0, 5, 13), (0, 2, 12), (0, 1, 11)]   # trois CARD, FLOWEN'S SWORD, DB's SWORD
NEUFS += ARMES_187 + [(3, 14, 0x31 + k) for k in range(9)] + [(1, 2, 0x46 + k) for k in range(9)]   # outils et MERGE (187)
ARMES_188 = [(0, 3, 10), (0, 0x10, 9), (0, 2, 13), (0, 5, 14), (0, 5, 15), (0, 0x0E, 3), (0, 0x0D, 3), (0, 0x0D, 4), (0, 7, 10)]
NEUFS += ARMES_188 + [(3, 14, 0x3A)]                                          # Book of HITOGATA (188)
ARMES_189 = [(0, 3, 11)]                                                     # SANGE & YASHA
NEUFS += ARMES_189
ARMES_200 = [(0, 2, 14), (0, 2, 15), (0, 2, 16), (0, 5, 16)]                 # trois FLOWEN'S SWORD, RAINBOW BATON
MORCEAUX = [(3, 13, 9 + k) for k in range(8)]                                # Gi Gue's body … Rappy's Wing (200)
NEUFS += ARMES_200 + MORCEAUX + [(3, 14, 0x3B + k) for k in range(3)]       # Iritista, Syncesta, Star Amplifier (200)
ARMES_201 = [(0, 2, 17)] + [(0, 1, 12 + k) for k in range(5)] + [(0, 5, 17 + k) for k in range(7)] + [(0, 7, 11), (0, 7, 12),
                                                                                  (0, 0x0D, 5), (0, 0x0E, 4), (0, 6, 8)]
NEUFS += ARMES_201
ANNEAUX = [(1, 2, 0x4F + k) for k in range(48)]                               # anneaux de couleur (203)
NEUFS += ANNEAUX
ARMES_205 = [(0, g, 1) for g in (0x15, 0x2F, 0x45, 0x4E, 0x6D)]        # BURNING VISIT … POWER MASER (205)
NEUFS += ARMES_205 + [(3, 14, 0x3E + k) for k in range(4)]            # Photon Booster, Blue-black stone, Magic Water, Parasitic cell (205)
NEUFS += [(3, 14, 0x42 + k) for k in range(26)]                       # Photon Drop … Hunters Report (206)
MODELES_207 = [(1, 2, 0x7F + k) for k in range(6)]                    # boucliers à modèle GC (207)
NEUFS += MODELES_207
NEUFS += [(3, 14, 0x5C + k) for k in range(12)]                       # cellules de mag, Christmas Present (208)
MAGS_209 = [(2, 0x39 + k, 0) for k in range(9)]                       # mags du niveau 100 (209)
NEUFS += MAGS_209
NEUFS += [(0, 0x56, 1)]                                               # FATSIA (210)
NEUFS += [(3, 14, 0x68)]                                              # Parasitic gene "Flow" (211)
NEUFS += [(0, 0x02, 18), (0, 0x09, 8)]                                # DARK FLOW, DARK METEOR (212)
NEUFS += [(0, 0x89 + k, 0) for k in range(5)]                         # SWORDS … AXE, rang S du GC (276)
ARMES_327 = [(0, 7, 13), (0, 3, 12), (0, 3, 13), (0, 0x0D, 6), (0, 0x0D, 7), (0, 0x0D, 8), (0, 5, 24), (0, 5, 25)]   # Montague (327)
NEUFS += ARMES_327
NEUFS += [(0, 3, 14), (3, 14, 0x69)]                                  # S-BERILL'S HANDS #1, Berill Photon (409)
NEUFS += [(0, 5, 26), (3, 14, 0x6A)]                                  # AMORE ROSE, Heart Key (412)
ARMES = ARMES + ARMES_178 + ARMES_186 + ARMES_187 + ARMES_188 + ARMES_189 + ARMES_200 + ARMES_201
ARMES_LISTE, ARMES_N, ARMURES_LISTE, ARMURES_N = 0x8C4EC784, 0x8C4EC8C8, 0x8C4ECA68, 0x8C4ECA60
OUTILS_LISTE, OUTILS_N = 0x8C4ECC20, 0x8C4ECD88


@functools.lru_cache(None)
def fichiers():
    sys.path.insert(0, str(REPO / "tools"))
    notes = []
    it = tool("items176")
    eq = it._load("equilibrage")
    keep = eq.RAW
    sections = it._load("sections460")                                        # phase 460 : sections du GC, comparées une à une
    keep460 = sections.RAW
    sections.set_choice("gc")
    eq.set_choice("ep")                                                       # phase 287 : le défaut est gc, ces tests lisent ep
    try:
        d = it.generate(lambda n: disque().lire(n.rsplit("/", 1)[1]), GC, notes.append)
    finally:
        eq.set_choice(keep)
        sections.set_choice(keep460)
    return {k.rsplit("/", 1)[1]: v for k, v in d.items()}, notes


@functools.lru_cache(None)
def pmt():
    with unittest.mock.patch.object(objets, "GROUPES", 0x8E):                 # phase 275 : « ???? » en 0x8E
        return objets.Pmt(objets.prs(fichiers()[0]["ITEMPMT.PRS"]))


@needs(SOURCE, GC)
class Donnees(unittest.TestCase):
    def test_fiches(self):
        """Lecteur indépendant de l'outil : mêmes défauts que le disque d'origine, objets d'origine gardés à l'octet."""
        with unittest.mock.patch.object(objets, "PMT_TAMPON", 0x9800), unittest.mock.patch.object(objets, "GROUPES", 0x8E):
            self.assertEqual(objets.fautes_pmt(pmt()), objets.PMT_CONNU)
        a, b = objets.pmt(), pmt()
        fb, old = dict(b.fiches), dict(a.fiches)
        old[(0, 0x8E, 0)] = old.pop((0, 0x89, 0))                             # phase 275 : « ???? » de 0x89 à 0x8E
        self.assertEqual(sorted(set(fb) - set(old)), sorted(NEUFS))
        for code, (i, x) in old.items():
            n = {0: 0x18, 1: 0x0C if code[1] == 3 else 0x18, 2: 0x14, 3: 0x10}[code[0]]
            j, y = fb[code]
            self.assertEqual((i, a.d[x:x + n]), (j, b.d[y:y + n]), code)
        self.assertEqual([b.fiches[c][0] for c in NEUFS], list(range(FIRST, LAST + 1)))

    def test_textes(self):
        """Nom et description de chaque objet neuf, dans les cinq langues ; les autres comme à l'origine."""
        f = fichiers()[0]
        for lang in objets.LANGUES:
            noms = [f"TEXT{lang}.PR{k}" for k in (2, 3)]
            t, o = objets.Textes(*(f[n] for n in noms)), objets.Textes(*(disque().lire(n) for n in noms))
            for i in range(FIRST, LAST + 1):
                self.assertTrue(t.lire(objets.NOMS, i) and (t.lire(objets.DESCRIPTIONS, i) or 0x32B <= i <= 0x333), (lang, hex(i)))  # mags 209 : sans description, comme sur GC
            for i, _ in objets.pmt().fiches.values():
                self.assertEqual(t.lire(objets.NOMS, i), o.lire(objets.NOMS, i))

    def test_archives(self):
        """Entrées d'origine identiques ; les neuves tiennent dans la place de 0x2000, une texture par nom."""
        f = fichiers()[0]
        for nom, n in (("ITEMMODEL.AFS", objets.MODELES), ("ITEMTEXTURE.AFS", objets.TEXTURES)):
            a, b = afs(disque().lire(nom)), afs(f[nom])
            self.assertEqual((a, len(b) - n, len(f[nom])), (b[:n], 81, len(disque().lire(nom))))
        place = objets.PLACE
        try:
            objets.PLACE = 0x2000
            fautes = objets.fautes_modeles(pmt(), afs(f["ITEMMODEL.AFS"]), afs(f["ITEMTEXTURE.AFS"]))
        finally:
            objets.PLACE = place
        # le contrôle suppose que tout bouclier après 0x27 a un modèle ; les BARRIER n'en ont pas (8C0E85D8 : 39 à 57)
        # les anneaux (203) prennent le modèle de l'anneau DC de même couleur : ring203.cpp, contrôlé par l'outil
        # les boucliers de la phase 207 prennent leurs entrées dans shield207.cpp, contrôlé par l'outil
        # les mags de la phase 209 prennent leurs entrées dans mag209.cpp, contrôlé par l'outil
        autres = [x for x in fautes if not any(str(c) in x for c in BOUCLIERS + ANNEAUX + MODELES_207 + MAGS_209)]
        self.assertEqual(autres, [f"archives : {objets.MODELES + 81} et {objets.TEXTURES + 81} fichiers"])

    def test_butin_ep2(self):
        """ITEMPT et ITEMRT : 40 entrées DC intactes puis 40 de l'épisode 2 (GC ItemPTl*, ItemRTl*), même taille de fichier."""
        f, notes = fichiers()                                                   # met aussi tools/ dans le chemin
        from convert import gsl
        codes = set(pmt().fiches)
        for nom, gnom, taille in (("ITEMPT.AFS", "itempt.gsl", 0x940), ("ITEMRT.AFS", "itemrt.gsl", 0x280)):
            a, b = afs(disque().lire(nom)), afs(f[nom])
            self.assertEqual((len(f[nom]), len(b), b[:40]), (len(disque().lire(nom)), 80, a))
            self.assertEqual({len(x) for x in b}, {taille})
            g = {e.name: e.data for e in gsl.read((GC / gnom).read_bytes())}
            for k in range(40):
                d, e = b[40 + k], g[f"Item{gnom[4:6].upper()}l{'nhvu'[k // 10]}{k % 10}.rel"]
                r, q = struct.unpack_from("<I", d, len(d) - 16)[0], struct.unpack_from(">I", e, len(e) - 16)[0]
                self.assertEqual(d[len(d) - 32:], a[k][len(d) - 32:], (nom, k))          # même pied, mêmes pointeurs
                if nom == "ITEMPT.AFS":
                    o, h = struct.unpack_from("<21I", d, r), struct.unpack_from(">21I", e, q)
                    self.assertEqual(d[o[7]:o[7] + 0x64], e[h[7]:h[7] + 0x64], k)           # taux de butin par rt
                    self.assertEqual(d[o[8]:o[8] + 0x64], e[h[8]:h[8] + 0x64], k)           # genre d'objet par rt
                    self.assertEqual(struct.unpack_from("<200H", d, o[6]), struct.unpack_from(">200H", e, h[6]), k)
                    self.assertEqual(d[o[10]:o[10] + 115], a[k][o[10]:o[10] + 115], k)      # valeurs des bonus : celles du DC
                else:
                    m, n, ar, bo = struct.unpack_from("<4I", d, r)
                    rares = [d[m + 4 * i:m + 4 * i + 4] for i in range(0x65)] + [d[bo + 4 * i:bo + 4 * i + 4] for i in range(30)]
                    for x in rares:
                        self.assertTrue(x == bytes(4) or (x[0] and tuple(x[1:]) in codes), (k, x.hex()))
                    gm = struct.unpack_from(">I", e, q)[0]
                    self.assertEqual(sum(1 for x in rares[:0x65] if x[0]),
                                     sum(1 for i in range(0x65) if e[gm + 4 * i] and e[gm + 4 * i + 1:gm + 4 * i + 4].hex()
                                         not in ()), k)
        self.assertIn("rares absents de la Ver.2, retirés : []", "\n".join(notes))

    def test_index_de_texture_uniques(self):
        """Deux textures de même index global seraient partagées par le jeu."""
        pvr = tool("weapon146").converters(REPO)["pvr"]
        g = [e.get("gbix") for d in afs(fichiers()[0]["ITEMTEXTURE.AFS"])[objets.TEXTURES:]
             for e in pvr.read_pvm(objets.prs(d)).entries]
        self.assertEqual(len(set(g)), len(g))
        self.assertEqual(len(g), 107)                                     # 277 : AXE, 2 textures ; 327 : 12 ; 412 : 1 ; 420 : 1


@functools.lru_cache(None)
def built():
    """L'extension liée seule (core.json), branchements posés."""
    with tempfile.TemporaryDirectory() as d:
        _run(["python3", "-I", str(REPO / "tools/dc/extension.py"), str(REPO / "ext/items176/core.json"), "--out", d])
        d = pathlib.Path(d)
        sym = {x.split()[1].lstrip("_"): int(x.split()[0], 16) for x in (d / "ext.map").read_text().splitlines()}
        pk, img = (d / "package.bin").read_bytes(), bytearray((d / "exe.bin").read_bytes())
    _m, _v, base, _size, bss, _c, n, _z = struct.unpack_from("<8I", pk)
    for a, v in struct.iter_unpack("<II", pk[32:32 + 8 * n]):
        struct.pack_into("<I", img, a - 0x8C010000, v)
    return bytes(img), {base: pk[32 + 8 * n:] + bytes(bss)}, sym


OTE, JETTE, CREE, MET = 0x8C022538, 0x8C02330C, 0x8C023BB4, 0x8C02231C   # sous-commandes 6x26, 6x29, 6x2B, 6x25


def preparer(s, premier, portes, niv):
    """Joueur en USER, de niveau niv ; l'objet « premier » (5 octets de code) en USER + 0x1400, puis les pièces portées
    [(place, code)]. ItemData gardé en +0x40 de l'objet ; lecture (vtable +0x84) et niveau (+0x4C) en trois lignes de SH-4."""
    joueur, code, lire, niveau = USER, USER + 0x1000, USER + 0x1200, USER + 0x1240
    prog = struct.pack("<24H", 0xE040, 0x340C, *(0x6146, 0x2512, 0x7504) * 5, 0x000B, 9, *(9,) * 5)
    s.fill(joueur, 0, 0x2000)
    for k, (v,) in enumerate(struct.iter_unpack("<I", prog)):
        s.w32(lire + 4 * k, v)
    s.w32(niveau, 0x000B504F).w32(niveau + 4, 0x00090009)
    s.w32(code + 0x84, lire).w32(code + 0x4C, niveau).w32(joueur + 0x18, code).w32(joueur + 0x3C, niv - 1)
    for k, (place, (a, b, c, d, e)) in enumerate([(None, premier)] + portes):
        o = USER + 0x1400 + 0x180 * k
        s.w32(o + 0x18, code).w32(o + 0x13C, joueur)
        s.w32(o + 0x40, a | b << 8 | c << 16 | d << 24).w32(o + 0x44, e << 8).w32(o + 0x4C, 0x100 + k)
        if place is not None:
            s.w32(joueur + 0xBCC + 4 * place, o)
    return USER + 0x1400


@needs_qemu
@needs_build
class Extension(unittest.TestCase):
    def test_table(self):
        """Chaque variante neuve est trouvée ; celles du jeu, jamais."""
        img, seg, sym = built()
        s = Script()
        tardives = [(0x56, 1), (2, 18), (9, 8)]                                      # FATSIA (210), DARK FLOW, DARK METEOR (212)
        tardives += [c[1:] for c in ARMES_327] + [(3, 14), (5, 26)]
        codes = [c[1:] for c in ARMES] + tardives + [(1, 7), (2, 7), (2, 19), (0x0B, 6), (0x10, 6), (0x10, 10), (3, 7), (5, 27)]
        for g, v in codes:
            s.call(sym["ext176_find"], g, v)
        r = Machine(img, {}, seg).run(s)
        n = len(ARMES) + len(tardives)
        self.assertTrue(all(r[:n]) and len(set(r[:n])) == n)
        self.assertEqual(r[n:], [0] * 8)

    def boutique(self, fn, liste, nombre, depart, tours):
        """Codes vendus à chaque arrivage, à partir d'une liste déjà remplie."""
        img, seg, sym = built()
        s = Script()
        for _ in range(tours):
            s.fill(liste, 0x55, 21 * 20).w32(nombre, depart).call(sym[fn], keep=False).dump(nombre, 4).dump(liste, 21 * 20)
        r = Machine(img, {}, seg).run(s)
        out = []
        for n, d in zip(r[::2], r[1::2]):
            codes = [tuple(d[20 * k:20 * k + 3]) for k in range(21)]
            neufs = [k for k, c in enumerate(codes) if c != (0x55, 0x55, 0x55)]
            self.assertEqual(neufs, list(range(n - len(neufs), n)))          # rien au-delà du nombre annoncé
            out.append((n, [codes[k] for k in neufs]))
        return out

    def test_tampon_de_la_table(self):
        """L'ItemPMT tient dans le tampon que le jeu patché alloue."""
        taille, = struct.unpack_from("<I", built()[0], 0x8C15840C - 0x8C010000)
        self.assertEqual(taille, 0x9800)
        self.assertLessEqual(len(objets.prs(fichiers()[0]["ITEMPMT.PRS"])), taille)

    def test_boutiques(self):
        """Listes jamais dépassées ; tous les objets passent en quelques arrivages."""
        for fn, liste, nombre, place, tours, voulu in (
                ("ext176_sell_weapons", ARMES_LISTE, ARMES_N, 16, 18, ARMES),
                ("ext176_sell_shields", ARMURES_LISTE, ARMURES_N, 21, 6, BOUCLIERS + UNITES)):
            for depart in (place, 8):
                r = self.boutique(fn, liste, nombre, depart, tours)
                self.assertTrue(all(n == min(place, depart + len(c)) for n, c in r))
                self.assertEqual({x for _n, c in r for x in c}, set(voulu))

    def test_boutique_outils(self):
        """Un outil par arrivage : les 29 d'avant, puis Berill Photon (409) et Heart Key (412), à la place du dernier si la liste est pleine."""
        img, seg, sym = built()
        for depart, place in ((18, 17), (5, 5)):
            s = Script()
            for _ in range(32):
                s.w32(OUTILS_N, depart).call(sym["ext179_sell_tool"], keep=False).dump(OUTILS_N, 4).dump(OUTILS_LISTE + 20 * place, 20)
            r = Machine(img, {}, seg).run(s)
            self.assertEqual(set(r[::2]), {place + 1})
            vus = [tuple(x[:3]) for x in r[1::2]]
            self.assertEqual(vus, [(3, 14, v) for v in (*range(0x25, 0x42), 0x69, 0x6A, 0x25)])

    def test_etats(self):
        """Chaque unité Cure ne garde que de son état ; sans elle, la méthode du jeu est appelée."""
        img, seg, sym = built()
        etats = [("poison", 0x8C046A14, 22), ("paralysis", 0x8C046AD8, 23), ("slow", 0x8C046BE8, 25),
                 ("confusion", 0x8C046CE0, 26), ("freeze", 0x8C046DC8, 27), ("shock", 0x8C046F74, 24)]
        for k, (nom, base, _e) in enumerate(etats):                          # vtable du joueur, et elle seule
            mot = lambda a: struct.unpack_from("<I", img, a - 0x8C010000)[0]
            self.assertEqual((mot(0x8C26C918 + 4 * k), mot(0x8C26D318 + 4 * k)), (sym["ext177_" + nom], base))
        m = Machine(img, {a: (0, False) for _n, a, _e in etats}, seg)
        joueur, unite = USER, USER + 0x1000
        for place in (None, 9, 12):
            for porte in (22, 23, 24, 25, 26, 27, 19):
                s = Script().fill(joueur, 0, 0xC00).fill(unite, 0, 0x210).w32(unite + 0x1D8, porte)
                if place:
                    s.w32(joueur + 0xBCC + 4 * place, unite)
                for nom, _a, _e in etats:
                    s.call(sym["ext177_" + nom], joueur, 0x1234, keep=False)
                raw, = m.run(s.dump(LOG, 1024))
                vus = [(m.stubs[e[0]][0], e[1]) for e in log_entries(raw)]
                self.assertEqual(vus, [(a, joueur) for _n, a, e in etats if not place or e != porte])

    def test_combinaisons(self):
        """Usage permis ou grisé, puis sous-commandes envoyées : déséquiper, supprimer, créer, équiper, unités remises."""
        img, seg, sym = built()
        mot = lambda a: struct.unpack_from("<I", img, a - 0x8C010000)[0]
        self.assertEqual((mot(0x8C313A34 + 4 * 14), mot(0x8C313A34 + 4 * 13)), (sym["ext179_create"], 0x8C0E74E0))
        joueur = USER
        ote, jette, cree, met = OTE, JETTE, CREE, MET

        def prepare(s, outil, portes, niv):
            return preparer(s, (3, 14, outil, 0, 0), portes, niv)

        cane, garment = (0, 10, 0, 55, 0), (1, 1, 0x1C, 0, 4)
        cas = [(0x25, [(6, cane)], 100, 1, 1), (0x25, [(6, cane)], 99, 1, 0), (0x25, [(6, (0, 10, 0, 54, 0))], 100, 1, 0),
               (0x25, [(6, cane)], 100, 0, 0), (0x25, [], 200, 1, 0), (0x25, [(6, cane), (2, garment)], 200, 1, 0),
               (0x25, [(2, garment)], 1, 1, 1), (0x26, [(6, cane)], 200, 1, 0), (0x26, [(6, (0, 6, 4, 0, 0))], 90, 1, 1),
               (0x26, [(6, (0, 6, 5, 0, 0))], 200, 1, 0), (0x27, [(2, (1, 2, 0x3A, 0, 0))], 1, 1, 1),
               (0x28, [(2, (1, 2, 0x3A, 0, 0))], 200, 1, 0), (0x28, [(2, (1, 2, 0x3D, 0, 0))], 1, 1, 1),
               (0x29, [(2, (1, 2, 0x3E, 0, 0))], 1, 1, 1), (0x2D, [(2, (1, 2, 0x3A, 0, 0))], 1, 1, 1), (0x2E, [(2, (1, 2, 0x3B, 0, 0))], 1, 1, 1),
               (0x2F, [(2, (1, 2, 0x3C, 0, 0))], 1, 1, 1), (0x30, [(2, (1, 2, 0x3D, 0, 0))], 1, 1, 1),
               (0x30, [(2, (1, 2, 0x3A, 0, 0))], 200, 1, 0), (0x42, [(2, (1, 2, 0x3A, 0, 0))], 200, 1, 1),
               (0x3A, [(6, (0, 5, 0x0E, 9, 0))], 100, 1, 1), (0x3A, [(6, (0, 5, 0x0E, 8, 0))], 100, 1, 0),
               (0x3A, [(6, (0, 5, 0x0E, 9, 0))], 99, 1, 0), (0x3A, [(6, (0, 5, 0x0D, 9, 0))], 200, 1, 0),
               *((o, [(2, (1, 2, b, 0, 0))], 1, 1, 1) for o, b in zip(range(0x31, 0x3A), (
                   0x3B, 0x3C, 0x3C, 0x3C, 0x3D, 0x3D, 0x3E, 0x3E, 0x3E))), (0x31, [(2, (1, 2, 0x3C, 0, 0))], 200, 1, 0), (0x24, [], 1, 1, 1),
               (0x3B, [(6, (0, 5, 0, 20, 0))], 100, 1, 1), (0x3B, [(6, (0, 5, 0, 19, 0))], 200, 1, 0),      # Iritista (200)
               (0x3B, [(6, (0, 5, 4, 10, 0))], 140, 1, 1), (0x3B, [(6, (0, 5, 4, 10, 0))], 139, 1, 0),
               (0x3C, [(6, (0, 0x38, 0, 0, 0))], 100, 1, 1), (0x3C, [(6, (0, 0x38, 0, 0, 0))], 99, 1, 0),   # Syncesta
               (0x3C, [(6, (0, 0x1F, 0, 0, 0))], 100, 1, 1), (0x3D, [(6, (0, 0x0C, 3, 10, 0))], 130, 1, 1), # Star Amplifier
               (0x3D, [(2, garment)], 1, 1, 1), (0x3D, [(6, (0, 0x0C, 0, 14, 0))], 200, 1, 0),
               (0x3E, [(6, (0, 0x15, 0, 9, 0))], 1, 1, 1), (0x3E, [(6, (0, 0x15, 0, 8, 0))], 200, 1, 0),        # Photon Booster (205)
               (0x3E, [(6, (0, 0x6D, 0, 20, 0))], 1, 1, 1), (0x3E, [(6, (0, 0x6D, 0, 19, 0))], 200, 1, 0),
               (0x3E, [(6, (0, 0x15, 1, 30, 0))], 200, 1, 0),
               (0x3F, [(6, (0, 0x2F, 0, 25, 0))], 100, 1, 1), (0x3F, [(6, (0, 0x2F, 0, 25, 0))], 99, 1, 0),   # Blue-black stone
               (0x40, [(6, (0, 0x56, 0, 0, 0))], 100, 1, 1), (0x40, [(6, (0, 0x56, 1, 0, 0))], 200, 1, 1),    # Magic Water ; FATSIA (210)
               (0x41, [(2, (1, 1, 0x1D, 0, 0))], 1, 1, 1), (0x41, [(2, (1, 1, 0x22, 0, 0))], 1, 1, 1),        # Parasitic cell Type D
               (0x41, [(2, (1, 1, 0x2F, 0, 0))], 1, 1, 0),
               (0x5D, [(1, (2, 0x05, 100, 0, 0))], 1, 1, 1), (0x5D, [(1, (2, 0x05, 99, 0, 0))], 200, 1, 0),      # Heart of Angel (208)
               (0x5D, [(1, (2, 0x01, 100, 0, 0))], 200, 1, 0), (0x5C, [(1, (2, 0x23, 50, 0, 0))], 1, 1, 1),   # mauvais mag ; Chu Chu
               (0x61, [(1, (2, 0x00, 5, 0, 0))], 60, 1, 1), (0x61, [(1, (2, 0x00, 5, 0, 0))], 59, 1, 0),      # Kit of MARK3 : niveau 60
               (0x62, [(1, (2, 0x31, 60, 0, 0))], 70, 1, 1), (0x62, [(1, (2, 0x31, 59, 0, 0))], 70, 1, 0),   # MASTER SYSTEM
               (0x5E, [(1, (2, 0x2F, 100, 0, 0))], 1, 1, 1),
               (0x68, [(6, (0, 0x0B, 0, 75, 0))], 100, 1, 1), (0x68, [(6, (0, 0x0B, 0, 74, 0))], 100, 1, 0),   # Flow : Rod +75 (211)
               (0x68, [(6, (0, 0x0B, 0, 75, 0))], 99, 1, 0), (0x68, [(6, (0, 0x02, 0, 50, 0))], 200, 1, 1),   # niveau 100 ; Sword +50
               (0x69, [(6, (0, 3, 0x0C, 0, 0))], 1, 1, 1), (0x69, [(6, (0, 3, 0x0C, 0, 0))], 1, 0, 0),         # Berill Photon (409) : #0, sans condition
               (0x69, [(6, (0, 3, 0x0E, 0, 0))], 200, 1, 0), (0x69, [(6, (0, 3, 0x0D, 0, 0))], 200, 1, 0),
               (0x6A, [(6, (0, 0x0C, 0, 15, 0))], 100, 1, 1), (0x6A, [(6, (0, 0x0C, 0, 14, 0))], 100, 1, 0),   # Heart Key (412) : Wand +15, niveau 100
               (0x6A, [(6, (0, 0x0C, 3, 10, 0))], 129, 1, 0), (0x6A, [(6, (0, 0x24, 0, 0, 0))], 200, 1, 0),
               (0x6A, [(2, (1, 1, 0x1C, 0, 0))], 1, 1, 1), (0x6A, [(3, (1, 2, 0x15, 0, 0))], 1, 1, 1)]   # niveau 100 ; Sword +50 → DARK FLOW (212)                                                 # Devil : DEVIL'S WING -> TAIL
        for outil, portes, niv, permis, voulu in cas:
            m = Machine(img, {a: (v, False) for a, v in ((0x8C16380C, permis), (0x8C021EF8, joueur), (ote, 0), (jette, 0),
                                                         (cree, 0), (met, 0))}, seg)
            s = Script()
            o = prepare(s, outil, portes, niv)
            u, = m.run(s.call(sym["ext179_usable"], joueur, o + 0x40))
            self.assertEqual(u, voulu, (hex(outil), portes, niv))
            if outil in (0x24, 0x42):
                continue
            s = Script()
            prepare(s, outil, portes, niv)
            raw, = m.run(s.call(sym["ext179_use"], o, keep=False).dump(LOG, 1024))
            vus = [m.stubs[e[0]][0] for e in log_entries(raw)]
            self.assertEqual([a for a in vus if a in (ote, jette, cree, met)], [ote, jette, cree, met] * voulu)
        s = Script()                                                         # armure : deux unités remises à leur place
        o = prepare(s, 0x25, [(2, garment), (9, (1, 3, 0, 0, 0)), (12, (1, 3, 1, 0, 0))], 1)
        raw, = m.run(s.call(sym["ext179_use"], o, keep=False).dump(LOG, 1024))
        vus = [(m.stubs[e[0]][0], *e[1:4]) for e in log_entries(raw)]
        self.assertEqual([v[2:] for v in vus if v[0] == met], [(0xFFFFFFFF, 0), (0x102, 9), (0x103, 12)])
        self.assertEqual([v[2] for v in vus if v[0] in (ote, jette)], [0x101, 0x101])

    def test_combinaisons_d_armes(self):
        """« Use » sur SANGE, YASHA, HANDGUN:GULD, HANDGUN:MILLA : proposé, grisé selon la pièce portée, le grind et le niveau ;
        puis déséquiper et supprimer la pièce, supprimer l'arme utilisée, créer, équiper. Les autres armes : rien."""
        img, seg, sym = built()
        joueur = USER
        sange, yasha, guld, milla = (0, 0x10, 9, 0, 0), (0, 0x10, 7, 0, 0), (0, 0x42, 0, 9, 0), (0, 0x43, 0, 9, 0)
        cas = [(sange, [(0, yasha)], 100, 1, 1), (yasha, [(0, sange)], 100, 1, 1), (sange, [(0, yasha)], 99, 1, 0),
               (sange, [(0, yasha)], 100, 0, 0), (sange, [], 200, 1, 0), (sange, [(0, milla)], 200, 1, 0),
               (guld, [(0, milla)], 100, 1, 1), (milla, [(0, guld)], 100, 1, 1), (guld, [(0, (0, 0x43, 0, 8, 0))], 200, 1, 0),
               (guld, [(0, milla)], 99, 1, 0), (guld, [(0, yasha)], 200, 1, 0), ((0, 0x10, 8, 0, 0), [(0, yasha)], 200, 1, None), ((0, 0x10, 8, 0, 0), [], 200, 0, None),
               ((3, 14, 0x25, 0, 0), [(0, yasha)], 200, 1, None)]
        for arme, portes, niv, permis, voulu in cas:
            m = Machine(img, {a: (v, False) for a, v in ((0x8C16380C, permis), (0x8C074838, USER + 0x1400), (OTE, 0),
                                                         (JETTE, 0), (CREE, 0), (MET, 0))}, seg)
            s = Script()
            o = preparer(s, arme, portes, niv)
            a, u = m.run(s.call(sym["ext189_has_use"], o + 0x40).call(sym["ext189_usable"], joueur, o + 0x40))
            self.assertEqual(a, voulu is not None, arme)
            if voulu is not None:
                self.assertEqual(u, voulu, (arme, portes, niv))
            if arme[0] == 0:                                                 # drapeaux : « Use » proposé, grisé par la combinaison seule
                s = Script()
                preparer(s, arme, portes, niv)
                f2, f1 = m.run(s.call(sym["ext179_item_test_usage_flags"], o + 0x40, 2, joueur)
                               .call(sym["ext179_item_test_usage_flags"], o + 0x40, 1, joueur))
                self.assertEqual((f2, f1), (1, 1 - voulu) if voulu is not None else (0, 1 - permis), (arme, portes, niv))
            s = Script()
            preparer(s, arme, portes, niv)
            r, raw = m.run(s.call(sym["ext189_use"], joueur, 0x100).dump(LOG, 1024))
            vus = [(m.stubs[e[0]][0], *e[1:3]) for e in log_entries(raw) if m.stubs[e[0]][0] in (OTE, JETTE, CREE, MET)]
            self.assertEqual(r, voulu is not None)
            attendu = [(OTE, joueur, 0x101), (JETTE, joueur, 0x101), (JETTE, joueur, 0x100), (CREE, joueur), (MET, joueur)]
            self.assertEqual([v[:len(w)] for v, w in zip(vus, attendu)] if voulu else vus, attendu if voulu else [])
        mot = lambda a: struct.unpack_from("<I", img, a - 0x8C010000)[0]
        self.assertEqual(mot(0x8C0240F0 + 8), sym["ext189_player_send_use_item_6x27"])

    def test_addslot(self):
        """Un emplacement de plus, quatre au plus, chez le joueur comme chez les autres ; grisé sans armure ou à quatre."""
        img, seg, sym = built()
        joueur, outil, armure, donnees = USER, USER + 0x1400, USER + 0x1800, USER + 0x1C00
        for local in (joueur, 0):
            m = Machine(img, {0x8C021EF8: (local, False), 0x8C023BB4: (0, False)}, seg)
            for depart, porte, apres in ((0, 1, 1), (3, 1, 4), (4, 1, 4), (2, 0, 2)):
                s = Script().fill(joueur, 0, 0x2000).w32(outil + 0x13C, joueur).w32(armure + 0x1D8, depart | 0x55667700)
                s.w32(joueur + 0xBCC + 8, armure * porte).w32(donnees, 0x2A0E03)
                usable, _, d = m.run(s.call(sym["ext185_usable"], joueur, donnees).call(sym["ext185_use"], outil, donnees)
                                     .dump(armure + 0x1D8, 4))
                self.assertEqual((usable, d), (int(apres > depart), apres | 0x55667700))

    def test_mags_niveau_100(self):
        """Évolution du niveau 100 (GC FUN_80111b5c) : type de la table selon section % 3, sexe et classe ; égalité de stats exigée."""
        img, seg, sym = built()
        mag, joueur, EVOLVE = USER, USER + 0x1000, 0x8C080074
        table = [0x39, 0x3B, 0x3A, 0x3B, 0x3A, 0x3B, 0x3D, 0x3C, 0x3D, 0x3C, 0x3D, 0x3E, 0x41, 0x3F, 0x41, 0x40, 0x41, 0x40]
        stats = [(30, 40, 20, 10), (20, 40, 10, 30), (10, 40, 20, 30), (20, 40, 20, 15)]   # def, pow, dex, mind : s = 0, 1, 2 ; niveau 95
        for classe in (0x25, 0x2A, 0x45, 0x52, 0x89, 0x8A):                 # hunter, ranger, force ; homme, femme
            m = Machine(img, {EVOLVE: (0, False)}, seg)
            sc, voulu = Script().fill(mag, 0, 0x200).fill(joueur, 0, 0x820).w32(mag + 0x13C, joueur).w32(joueur + 0x818, classe), []
            for section in range(10):
                for k, (d, pw, dx, mi) in enumerate(stats):
                    sc.w8(joueur + 0x814, section).w32(mag + 0x1E8, d * 100 | pw * 100 << 16).w32(mag + 0x1EC, dx * 100 | mi * 100 << 16)
                    sc.call(sym["ext209_level100"], mag)
                    if k == section % 3:
                        rang = 0 if classe & 0x20 else 6 if classe & 0x40 else 12
                        voulu.append(table[section % 3 * 2 + bool(classe & 2) + rang])
            *rendus, raw = m.run(sc.dump(LOG, 0x800))
            self.assertEqual(rendus, [0] * 40)                                  # le talon ne change pas le type
            vus = [e[2] for e in log_entries(raw) if m.stubs[e[0]][0] == EVOLVE and e[1] == mag]
            self.assertEqual(vus, voulu, hex(classe))

    def test_cadeaux(self):
        """Chaque tirage possible donne un objet de la table, avec les poids du GC ; un autre joueur ne crée rien."""
        img, seg, sym = built()
        joueur, outil, donnees, sac = USER, USER + 0x1400, USER + 0x1C00, USER + 0x1D00
        src = (REPO / "ext/items176/gift185.cpp").read_text()
        table = [tuple(int(x, 0) for x in l.strip(" {},").split(",")) for l in src.splitlines() if l.startswith("    { 0x")]
        self.assertEqual([sum(t[4] for t in table if t[0] == g) for g in (0x2B, 0x2C, 0x67)], [100, 100, 100])
        neufs = [t for t in table if t[1:3] == (3, 14) and t[3] >= 0x5C]           # cellules de la phase 208
        rose = (0x2B, 0, 5, 26, 7)                                                 # AMORE ROSE (412)
        self.assertIn(rose, table)
        self.assertEqual([(t[0], t[3], t[4]) for t in neufs], [(0x2C, 0x5C, 13), (0x2C, 0x66, 13)] + [
            (0x67, v, w) for v, w in ((0x5D, 15), (0x5E, 15), (0x60, 15), (0x61, 15), (0x62, 10), (0x63, 7), (0x64, 5), (0x65, 3), (0x5F, 15))])
        table = [t for t in table if t not in neufs] + neufs
        noms, fiches = objets.Textes(*(disque().lire(f"TEXTENGLISH.PR{k}") for k in (2, 3))), objets.pmt().fiches
        self.assertEqual([noms.lire(objets.NOMS, fiches[x[1:4]][0]).decode() for x in table if x not in neufs and x != rose], [
            "SONIC KNUCKLE", "WOK OF AKIKO'S SHOP", "ROCKET PUNCH", "HUGE BATTLE FAN", "RABBIT WAND", "DRILL LAUNCHER", "MARINA'S BAG",
            "PANTHER'S CLAW", "Cell of MAG 502", "Cell of MAG 213", "Parts of RoboChao", "Heart of Opa Opa", "Heart of Pian",
            "Heart of Chao"])
        for g in (0x2B, 0x2C, 0x67):
            poids = {t[1] | t[2] << 8 | t[3] << 16: t[4] for t in table if t[0] == g}
            vus = collections.Counter()
            for tirage in range(sum(poids.values())):
                m = Machine(img, {0x8C021EF8: (joueur, False), 0x8C023BB4: (0, True),
                                  0x8C12BD28: (tirage + 3 * sum(poids.values()), False)}, seg)
                s = Script().fill(joueur, 0, 0x2000).w32(outil + 0x13C, joueur).w32(donnees, 0x0E03 | g << 16)
                raw, = m.run(s.call(sym["ext185_use"], outil, donnees, keep=False).dump(LOG, 256))
                (e,) = [e for e in log_entries(raw) if m.stubs[e[0]][0] == 0x8C023BB4]
                self.assertEqual((e[1], e[6]), (joueur, 0))
                vus[e[5]] += 1
            self.assertEqual(vus, poids)
        m = Machine(img, {0x8C021EF8: (0, False), 0x8C023BB4: (0, False), 0x8C12BD28: (0, False)}, seg)
        s = Script().fill(joueur, 0, 0x2000).w32(outil + 0x13C, joueur).w32(donnees, 0x2B0E03)
        raw, = m.run(s.call(sym["ext185_use"], outil, donnees, keep=False).dump(LOG, 256))
        self.assertEqual([m.stubs[e[0]][0] for e in log_entries(raw)], [0x8C021EF8])
        for n, voulu in ((29, 1), (30, 0)):
            s = Script().fill(joueur, 0, 0x2000).w32(joueur + 0xBC8, sac).w32(sac + 0x20, n).w32(donnees, 0x2B0E03)
            self.assertEqual(m.run(s.call(sym["ext185_usable"], joueur, donnees)), [voulu])

    def test_merge(self):
        """Gain du porteur d'un MERGE : sa technique seule, et jamais un monstre ni un autre bouclier."""
        img, seg, sym = built()
        joueur, o, vt = USER, USER + 0x1000, USER + 0x1400
        f32 = lambda x: struct.unpack("<I", struct.pack("<f", x))[0]
        # relais : r6 -> fr4, appel de ext183_power, fr0 -> r0
        relais = struct.pack("<10HI", 0x4F22, 0x465A, 0xF40D, 0xD003, 0x400B, 9, 0x4F26, 0xF01D, 0x000B, 0x005A, sym["ext183_power"])

        def puissance(s, t):
            for k, (v,) in enumerate(struct.iter_unpack("<I", relais)):
                s.w32(USER + 0x1900 + 4 * k, v)
            r, = m.run(s.call(USER + 0x1900, joueur, t, f32(100.0)))
            return struct.unpack("<f", struct.pack("<I", r))[0]

        def prepare(variante, place=2, pid=0):
            s = Script().fill(joueur, 0, 0x2000).w32(joueur + 0x20, pid).w32(joueur + 0x184, USER + 0x1800)
            s.w32(USER + 0x1800, 400 << 16)                                  # MST 400
            for k in range(50):
                s.w32(vt + 4 * k, 0x8C000000 + k)
            s.w32(o + 0x18, vt).w32(o + 0x138, variante).w32(o + 0x13C, joueur).w32(o + 0x1E4, 1)
            if variante:
                s.call(sym["ext183_setup"], o, keep=False)
            return s.w32(joueur + 0xBCC + 4 * place, o)
        m = Machine(img, {0x8C021EF8: (joueur, False), 0x8C19373C: (7, False)}, seg)
        for variante, tech, gain in ((0x3F, 15, 1.0), (0x40, 3, 0.3), (0x41, 6, 0.3), (0x42, 16, 1.0), (0x43, 13, 1.0),
                                     (0x44, 0, 0.3), (0x45, 4, 0.3), (0x46, 10, 1.0), (0x47, 1, 0.3),
                                     (0x48, 2, 0.3), (0x49, 0, 0.2), (0x4A, 5, 0.3), (0x4B, 3, 0.2), (0x4C, 7, 0.3), (0x4D, 8, 0.3),
                                     (0x4E, 6, 0.2)):
            large = 3 if variante in (0x49, 0x4B, 0x4E) else 1               # RED, BLUE, YELLOW : les trois de l'élément
            for t in range(19):
                g = gain if tech <= t < tech + large else 0.0
                r = puissance(prepare(variante), t)
                self.assertAlmostEqual(r, 100.0 + 300.0 * g, 3, (variante, t))
            r = puissance(prepare(variante, pid=4), tech)
            self.assertEqual(r, 100.0)
            r = puissance(prepare(0), tech)
            self.assertEqual(r, 100.0)
        for k in range(16):                                                  # modèle et texture demandés, pose
            raw, n, add, tex = m.run(prepare(0x3F + k).call(sym["ext183_activate"], o, keep=False)
                                     .dump(LOG, 1024).dump(o + 0x142, 2).dump(o + 0x1E4, 4).dump(o + 0x1C4, 4))
            vus = [e[1:5] for e in log_entries(raw) if m.stubs[e[0]][0] == 0x8C19373C]
            self.assertEqual([tuple(v) for v in vus], [(0, 1, objets.MODELES + k - 0xD1, objets.TEXTURES + k)])
            self.assertEqual((n, add, tex), (b"\x24\0", 0, 7))

    def test_portee_de_resta(self):
        """Le curseur de visée : portée doublée pour Deband, Shifta, Resta et Anti avec leur MERGE, rien d'autre ne bouge."""
        img, seg, sym = built()
        self.assertEqual(struct.unpack_from("<I", img, 0x8C0DA17C - 0x8C010000)[0], sym["ext183_lockon_configure"])
        joueur, o, vt, curseur, relais = USER, USER + 0x1000, USER + 0x1400, USER + 0x1800, USER + 0x1F00
        f32 = lambda x: struct.unpack("<I", struct.pack("<f", x))[0]
        m = Machine(img, {0x8C021EF8: (joueur, False), 0x8C0D98CC: (0, False)}, seg)
        for variante, typ, tech, voulu in ((0x3F, 3, 15, 395.0), (0x40, 3, 15, 200.0), (0x3F, 3, 13, 200.0), (0x3F, 4, 15, 200.0),
                                           (0x42, 3, 16, 395.0), (0x43, 3, 13, 395.0), (0x42, 3, 13, 200.0), (0x44, 3, 0, 200.0),
                                           (0x46, 3, 10, 395.0), (0x46, 4, 10, 200.0), (0x49, 3, 1, 200.0)):
            s = Script().fill(joueur, 0, 0x2000).w32(o + 0x138, variante).w32(o + 0x18, vt).w32(joueur + 0xBCC + 12, o)
            s.call(sym["ext183_setup"], o, keep=False)
            s.w32(curseur + 0x40 + 2 * 0xFC + 0x2C, f32(200.0)).w32(curseur + 0x40 + 2 * 0xFC + 0x40, f32(5.0))
            # relais : cinquième argument (la technique) sur la pile
            for k, (v,) in enumerate(struct.iter_unpack("<I", struct.pack("<10HI", 0x4F22, 0xE000 | tech, 0x2F06, 0xD003, 0x400B,
                                                                          9, 0x7F04, 0x4F26, 0x000B, 9, sym["ext183_lockon_configure"]))):
                s.w32(relais + 4 * k, v)
            r, = m.run(s.call(relais, curseur, joueur, 2, typ, keep=False).dump(curseur + 0x40 + 2 * 0xFC + 0x2C, 4))
            self.assertEqual(struct.unpack("<f", struct.pack("<I", r))[0], voulu, (variante, typ, tech))

    def test_butin_ep2(self):
        """Tables + 40 en partie d'épisode 2 (quest_floor_maps_active 2 ou 3), rechargées à l'entrée d'une zone ; rt jusqu'à 0x63."""
        img, seg, sym = built()
        CHARGE, ALEA, DEFI, VARIANCES = 0x8C193A98, 0x8C219CC8, 0x8C21A2C0, 0x8C21979C
        DIFF, SECTION, EN_DEFI, AFS0, AFS1, PT, RT, MODE = (0x8C480EC0, 0x8C341DB8, 0x8C516418, 0x8C516400, 0x8C516404,
                                                             0x8C51640C, 0x8C516410, 0x8C527F44)
        m = Machine(img, {CHARGE: (USER + 0x1000, False), ALEA: (0, False), DEFI: (0, False), VARIANCES: (0, False)}, seg)

        def lus(mode, *fn):
            s = Script().w32(DIFF, 2).w32(SECTION, 7).w32(EN_DEFI, 0).w32(AFS0, USER).w32(AFS1, USER + 4).w32(MODE, mode)
            for f in fn:
                s.call(f, keep=False)
            raw, = m.run(s.dump(LOG, 1024))
            return [(e[1], e[2]) for e in log_entries(raw) if m.stubs[e[0]][0] == CHARGE]
        for mode, plus in ((0, 0), (1, 0), (2, 40), (3, 40)):
            self.assertEqual(lus(mode, 0x8C219DE0, 0x8C219E60), [(USER, 27 + plus), (USER + 4, 27 + plus)], mode)
        verif = sym["ext202_loot_check"]
        self.assertEqual(lus(3, 0x8C219DE0, 0x8C219E60, verif), [(USER, 67), (USER + 4, 67)])   # rien de plus
        s = Script().w32(DIFF, 0).w32(SECTION, 0).w32(EN_DEFI, 0).w32(AFS0, USER).w32(AFS1, USER + 4).w32(MODE, 0)
        s.call(0x8C219DE0, keep=False).w32(MODE, 2).call(verif, keep=False).call(verif, keep=False)
        raw, = m.run(s.dump(LOG, 1024))
        self.assertEqual([e[2] for e in log_entries(raw) if m.stubs[e[0]][0] == CHARGE], [0, 40, 40])
        pt, objet = USER + 0x1000, USER + 0x1800
        for rt, taux, voulu in ((0x3D, 100, 3), (0x63, 100, 3), (0x3D, 0, 0), (0x64, 100, 0)):
            s = Script().fill(pt, 0, 0x200).w32(pt + 0x1C, pt + 0x100).w8(pt + 0x100 + min(rt, 0x63), taux)
            s.w32(PT, pt).w32(RT, 0).fill(objet, 0, 0x14)
            r, = m.run(s.call(0x8C219B04, USER + 0x1C00, rt, 1, objet, keep=False).dump(objet, 4))
            self.assertEqual(r & 0xFF, voulu, (hex(rt), taux))

    def test_plusieurs_rares(self):
        """Phase 462 : liste d'un monstre, un seul nombre au sort, bornes exactes ; sans liste, le tirage du jeu, mêmes appels qu'avant."""
        img, seg, sym = built()
        ALEA, SUITE = 0x8C219CC8, (0x8C21943C, 0x8C219488, 0x8C219594, 0x8C219680, 0x8C219718, 0x8C21976C, 0x8C21974C)
        chance = lambda c: (2 << max(0, (c >> 3) - 4)) * ((c & 7) + 7)
        t, objet = USER + 0x1000, USER + 0x1800
        cases = {5: bytes([0xE1, 1, 2, 9]), 6: bytes([0x90, 3, 0, 1]), 0x63: bytes([0xD0, 0, 1, 2])}
        lignes = [(3, bytes([0xF8, 1, 1, 1])), (0x85, bytes([0xE7, 0, 5, 6])), (0x86 + 0x40, bytes([0xF8, 1, 1, 3])),
                  (0x85, bytes([0x60, 2, 4, 0])), (0xE3, bytes([0xE0, 3, 0xD, 4])), (0x85, bytes([0xE8, 3, 0xE, 0x42]))]

        def tirer(monstre, r):
            m = Machine(img, {ALEA: (r, False), **{f: (0, False) for f in SUITE}}, seg)
            s = Script().fill(t, 0, 0x300).w32(0x8C516410, t).w32(t, t + 0x40).w32(t + 4, len(lignes)).w32(t + 8, t + 0x10).w32(t + 12, t + 0x200)
            for k, c in cases.items():
                s.w32(t + 0x40 + 4 * k, struct.unpack("<I", c)[0])
            for k, (z, c) in enumerate(lignes):
                s.w8(t + 0x10 + k, z).w32(t + 0x200 + 4 * k, struct.unpack("<I", c)[0])
            s.fill(objet, 0, 0x14)
            rendu = m.run(s.call(sym["ext462_rare"], USER + 0x1C00, monstre, objet).dump(objet, 4).dump(LOG, 1024))
            appels = [m.stubs[e[0]][0] for e in log_entries(rendu[2])]
            return rendu[0], struct.pack("<I", rendu[1])[:3], appels
        for monstre in (5, 0x63, 6, 7):
            liste = [cases[monstre]] if monstre in cases else []
            liste += [c for z, c in lignes if z == 0x80 + monstre]
            bas = 0
            for c in liste:
                for r in (bas, bas + chance(c[0]) - 1):
                    ok, vu, appels = tirer(monstre, r)
                    self.assertEqual((ok, vu), (1, c[1:]), (monstre, hex(r)))
                    self.assertEqual(appels.count(ALEA), 3 if c[1] == 0 else 1)                # une arme tire aussi ses bonus
                    self.assertTrue(set(appels) - {ALEA})
                bas += chance(c[0])
            for r in (bas, 0xFFFFFFFE):
                ok, vu, appels = tirer(monstre, r)
                self.assertEqual((ok, vu, appels), (0, bytes(3), [ALEA] if liste else []), (monstre, hex(r)))

    def test_anneaux(self):
        """Anneau de couleur (variante DC 0x4F + 8 × couleur + k) : le modèle de l'anneau DC de même couleur ; le reste inchangé."""
        img, seg, sym = built()
        m = Machine(img, {}, seg)
        voulu = {0x4F: 51, 0x56: 51, 0x57: 55, 0x5F: 52, 0x67: 54, 0x6F: 57, 0x77: 56, 0x7E: 56}
        voulu.update({t: t for t in (0x27, 0x33, 0x39, 0x3A, 0x4E, 0x7F, 0x80)})
        s = Script()
        for t in voulu:
            s.call(sym["ext203_shield_look"], t)
        self.assertEqual(dict(zip(voulu, m.run(s))), voulu)

    def test_photon_drop(self):
        """Classe d'outil 0x1A : Photon Drop (id 0x2FF), quelles que soient les tables chargées (phase 411)."""
        img, seg, sym = built()
        for charge, voulu in ((40, 0x2FF), (0, 0x2FF), (-1, 0x2FF)):
            m = Machine(img, {}, seg)
            s = Script().w32(sym["ext202_loot_loaded"], charge & 0xFFFFFFFF)
            for c in (0x1A, 0x19, 0x1B, 0):
                s.call(sym["ext206_tool_class"], c)
            self.assertEqual(m.run(s), [voulu, 0x19, 0x1B, 0], charge)

    def test_boucliers_a_modele(self):
        """Variantes DC 0x7F à 0x84 : boucliers à modèle de la phase 207 ; ni les anneaux ni la suite."""
        img, seg, sym = built()
        voulu = {t: int(0x7F <= t <= 0x84) for t in (0x27, 0x3F, 0x4F, 0x7E, 0x7F, 0x82, 0x84, 0x85, 0x17F)}
        voulu[0x17F] = 1                                                     # l'octet de variante seul compte
        s = Script()
        for t in voulu:
            s.call(sym["ext207_is_modeled"], t)
        self.assertEqual(dict(zip(voulu, Machine(img, {}, seg).run(s))), voulu)

    def test_tables_de_sauts(self):
        """Une fonction recompilée ne doit pas ressauter dans le code qu'elle remplace (table d'un « switch »)."""
        _img, seg, _sym = built()
        (base, code), = seg.items()
        mots = {v for v, in struct.iter_unpack("<I", code[:len(code) & ~3])}
        lieux = json.loads((REPO / "ext/items176/core.json").read_text())["proof_functions"]
        tailles = functions()
        for f in lieux:
            a = int(f["orig"], 16)
            fin = min(x for x in tailles if x > a)
            self.assertEqual([hex(v) for v in mots if a < v < fin], [], f["func"])


if __name__ == "__main__":
    unittest.main()
