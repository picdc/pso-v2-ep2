"""Phase 176, objets du Temple : fiches, textes, modèles, textures ; table de l'extension, boutiques."""
import functools
import pathlib
import struct
import sys
import tempfile
import unittest

import test_donnees_objets as objets
from common import REPO, needs, tool
from test_code_machine import LOG, USER, Machine, Script, _run, log_entries, needs_build, needs_qemu
from test_donnees_lecture import SOURCE, afs, disque

GC = REPO / "disc" / "extract" / "files"
FIRST, LAST = 0x254, 0x26B
ARMES = [(0, 0x0B, 7), (0, 2, 8), (0, 2, 9), (0, 2, 10), (0, 2, 11), (0, 1, 8), (0, 1, 9), (0, 16, 7), (0, 16, 8)]
BOUCLIERS = [(1, 2, 0x3A + k) for k in range(5)]
UNITES = [(1, 3, 0x44 + k) for k in range(6)]
ARMES_178 = [(0, 3, 8), (0, 3, 9), (0, 7, 8), (0, 5, 8)]             # YAMATO, ASUKA, RED SCORPIO, MAHU
NEUFS = ARMES + BOUCLIERS + UNITES + ARMES_178
ARMES = ARMES + ARMES_178
ARMES_LISTE, ARMES_N, ARMURES_LISTE, ARMURES_N = 0x8C4EC784, 0x8C4EC8C8, 0x8C4ECA68, 0x8C4ECA60


@functools.lru_cache(None)
def fichiers():
    sys.path.insert(0, str(REPO / "tools"))
    notes = []
    d = tool("items176").generate(lambda n: disque().lire(n.rsplit("/", 1)[1]), GC, notes.append)
    return {k.rsplit("/", 1)[1]: v for k, v in d.items()}, notes


@functools.lru_cache(None)
def pmt():
    return objets.Pmt(objets.prs(fichiers()[0]["ITEMPMT.PRS"]))


@needs(SOURCE, GC)
class Donnees(unittest.TestCase):
    def test_fiches(self):
        """Lecteur indépendant de l'outil : mêmes défauts que le disque d'origine, objets d'origine gardés à l'octet."""
        self.assertEqual(objets.fautes_pmt(pmt()), objets.PMT_CONNU)
        a, b = objets.pmt(), pmt()
        self.assertEqual(sorted(set(b.fiches) - set(a.fiches)), sorted(NEUFS))
        for code, (i, x) in a.fiches.items():
            n = {0: 0x18, 1: 0x0C if code[1] == 3 else 0x18, 2: 0x14, 3: 0x10}[code[0]]
            j, y = b.fiches[code]
            self.assertEqual((i, a.d[x:x + n]), (j, b.d[y:y + n]), code)
        self.assertEqual([b.fiches[c][0] for c in NEUFS], list(range(FIRST, LAST + 1)))

    def test_textes(self):
        """Nom et description de chaque objet neuf, dans les cinq langues ; les autres comme à l'origine."""
        f = fichiers()[0]
        for lang in objets.LANGUES:
            noms = [f"TEXT{lang}.PR{k}" for k in (2, 3)]
            t, o = objets.Textes(*(f[n] for n in noms)), objets.Textes(*(disque().lire(n) for n in noms))
            for i in range(FIRST, LAST + 1):
                self.assertTrue(t.lire(objets.NOMS, i) and t.lire(objets.DESCRIPTIONS, i), (lang, hex(i)))
            for i, _ in objets.pmt().fiches.values():
                self.assertEqual(t.lire(objets.NOMS, i), o.lire(objets.NOMS, i))

    def test_archives(self):
        """Entrées d'origine identiques ; les neuves tiennent dans la place de 0x2000, une texture par nom."""
        f = fichiers()[0]
        for nom, n in (("ITEMMODEL.AFS", objets.MODELES), ("ITEMTEXTURE.AFS", objets.TEXTURES)):
            a, b = afs(disque().lire(nom)), afs(f[nom])
            self.assertEqual((a, len(b) - n, len(f[nom])), (b[:n], 9, len(disque().lire(nom))))
        place = objets.PLACE
        try:
            objets.PLACE = 0x2000
            fautes = objets.fautes_modeles(pmt(), afs(f["ITEMMODEL.AFS"]), afs(f["ITEMTEXTURE.AFS"]))
        finally:
            objets.PLACE = place
        # le contrôle suppose que tout bouclier après 0x27 a un modèle ; les BARRIER n'en ont pas (8C0E85D8 : 39 à 57)
        self.assertEqual([x for x in fautes if not any(str(c) in x for c in BOUCLIERS)],
                         [f"archives : {objets.MODELES + 9} et {objets.TEXTURES + 9} fichiers"])

    def test_index_de_texture_uniques(self):
        """Deux textures de même index global seraient partagées par le jeu."""
        pvr = tool("weapon146").converters(REPO)["pvr"]
        g = [e.get("gbix") for d in afs(fichiers()[0]["ITEMTEXTURE.AFS"])[objets.TEXTURES:]
             for e in pvr.read_pvm(objets.prs(d)).entries]
        self.assertEqual(len(set(g)), len(g))
        self.assertEqual(len(g), 15)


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


@needs_qemu
@needs_build
class Extension(unittest.TestCase):
    def test_table(self):
        """Chaque variante neuve est trouvée ; celles du jeu, jamais."""
        img, seg, sym = built()
        s = Script()
        codes = [c[1:] for c in ARMES] + [(1, 7), (2, 7), (2, 12), (0x0B, 6), (0x10, 6), (0x10, 9), (3, 7), (5, 7)]
        for g, v in codes:
            s.call(sym["ext176_find"], g, v)
        r = Machine(img, {}, seg).run(s)
        self.assertTrue(all(r[:13]) and len(set(r[:13])) == 13)
        self.assertEqual(r[13:], [0] * 8)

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

    def test_boutiques(self):
        """Listes jamais dépassées ; tous les objets passent en quelques arrivages."""
        for fn, liste, nombre, place, tours, voulu in (
                ("ext176_sell_weapons", ARMES_LISTE, ARMES_N, 16, 5, ARMES),
                ("ext176_sell_shields", ARMURES_LISTE, ARMURES_N, 21, 6, BOUCLIERS + UNITES)):
            for depart in (place, 8):
                r = self.boutique(fn, liste, nombre, depart, tours)
                self.assertTrue(all(n == min(place, depart + len(c)) for n, c in r))
                self.assertEqual({x for _n, c in r for x in c}, set(voulu))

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


if __name__ == "__main__":
    unittest.main()
