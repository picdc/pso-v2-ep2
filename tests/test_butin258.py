"""Phase 258 : ItemPT et ItemRT de l'épisode 1 selon --equilibrage (tools/dc/items176.py build_loot, docs/dc/378)."""
import functools
import struct
import sys
import unittest

from common import REPO, needs, tool
from test_donnees_lecture import SOURCE, afs, disque

GC = REPO / "disc" / "extract" / "files"
SANS_DC = set()                                     # plus aucun depuis la phase 411
RENOMMES = ("010232", "030d04", "030d05")           # RICO'S EARRINGS, C-bringer's Right Arm, Delsabre's Left Arm : même code, autre nom


@functools.lru_cache(None)
def items():
    return tool("items176")


@functools.lru_cache(None)
def loot(choice):
    """Fichiers de butin et notes, construits avec --equilibrage CHOICE."""
    it = items()
    sys.path.insert(0, str(REPO / "tools"))
    eq = it._load("equilibrage")
    keep = eq.RAW
    eq.set_choice(choice)
    try:
        C = it.w146.converters(REPO)
        gcd = it.w146.GcDisc(str(GC))
        gc = C["itempmt"].parse(C["prs"].decompress(gcd.read("ItemPMT.prs")), True)
        read = lambda n: disque().lire(n.rsplit("/", 1)[1])
        pr = [read(f"PSO/TEXTENGLISH.PR{k}") for k in (2, 3)]
        notes = []
        out = it.build_loot(C, read, gcd, gc, read("PSO/ITEMPMT.PRS"), pr, notes.append)
        code = it.loot_code_map(C, gc, read("PSO/ITEMPMT.PRS"), pr, gcd.read("TextEnglish.pr2"))
    finally:
        eq.set_choice(keep)
    return {k.rsplit("/", 1)[1]: v for k, v in out.items()}, notes, code


def gsl_files(name):
    from convert import gsl
    return {e.name: e.data for e in gsl.read((GC / name).read_bytes())}


@needs(SOURCE, GC)
class Butin258(unittest.TestCase):
    def test_ep_identique(self):
        """ep : les 40 entrées Ep1 sont celles du disque ; les 40 Ep2 ne dépendent pas de l'option."""
        ep, notes, _c = loot("ep")
        gc, _n, _c = loot("gc")
        for nom in ("ITEMPT.AFS", "ITEMRT.AFS"):
            a, b, c = afs(disque().lire(nom)), afs(ep[nom]), afs(gc[nom])
            self.assertEqual(b[:40], a)
            self.assertEqual(b[40:], c[40:])
            self.assertEqual(len(gc[nom]), len(disque().lire(nom)))
        self.assertIn("tables du disque", "\n".join(notes))

    def test_chaque_case_suit_l_option(self):
        """gc:HU : N et V du disque ; H et U du GC, table par table et case par case."""
        f, notes, code = loot("gc:HU")
        pt, rt = gsl_files("itempt.gsl"), gsl_files("itemrt.gsl")
        disk = {n: afs(disque().lire(n)) for n in ("ITEMPT.AFS", "ITEMRT.AFS")}
        b = {n: afs(f[n]) for n in disk}
        R = items().rel_root
        lost = set()
        for k in range(40):
            d = k // 10
            gname = "nhvu"[d] + str(k % 10)
            x, dx = b["ITEMPT.AFS"][k], disk["ITEMPT.AFS"][k]
            y, dy = b["ITEMRT.AFS"][k], disk["ITEMRT.AFS"][k]
            if d in (0, 2):
                self.assertEqual((x, y), (dx, dy), k)
                continue
            self.assertEqual(x[len(x) - 32:], dx[len(dx) - 32:], k)                  # même disposition DC
            e = pt[f"ItemPT{gname}.rel"]
            o, h = struct.unpack_from("<21I", x, R(x, False)), struct.unpack_from(">21I", e, R(e, True))
            for i, n in enumerate(items().PT_SIZES):
                if n is None:
                    continue
                if i == items().PT_KEEP_DC:
                    self.assertEqual(x[o[i]:o[i] + n], dx[o[i]:o[i] + n], (k, i))      # valeurs des bonus : du DC
                elif i in items().PT_U16:
                    self.assertEqual(struct.unpack_from(f"<{n // 2}H", x, o[i]), struct.unpack_from(f">{n // 2}H", e, h[i]), (k, i))
                else:
                    self.assertEqual(x[o[i]:o[i] + n], e[h[i]:h[i] + n], (k, i))
            g = rt[f"ItemRT{gname}.rel"]
            m, _n, ar, bo = struct.unpack_from("<4I", y, R(y, False))
            gm, gn, ga, gb = struct.unpack_from(">4I", g, R(g, True))
            cases = [(y[m + 4 * i:m + 4 * i + 4], g[gm + 4 * i:gm + 4 * i + 4]) for i in range(0x65)]
            cases += [(y[bo + 4 * i:bo + 4 * i + 4], g[gb + 4 * i:gb + 4 * i + 4]) for i in range(gn)]
            self.assertEqual([y[ar + i] for i in range(gn)], [g[ga + i] for i in range(gn)], k)
            for mine, theirs in cases:
                c = code(theirs[1:]) if theirs[0] else None
                if theirs[0] and c is None:
                    lost.add(theirs[1:].hex())
                    self.assertEqual(mine, bytes(4), (k, theirs.hex()))
                elif theirs[0]:
                    self.assertEqual(mine, bytes([theirs[0], *c]), (k, theirs.hex()))
                else:
                    self.assertEqual(mine, bytes(4), k)
        self.assertTrue(lost <= SANS_DC, lost)
        self.assertIn(f"cases vidées : {sorted(lost)}", "\n".join(notes))
        self.assertIn("rares absents de la Ver.2, retirés : []", "\n".join(notes))

    def test_rares_renommes(self):
        """gc : les trois rares au nom corrigé par le GC gardent leur code et tombent ; aucune case de l'épisode 1 n'est vidée."""
        f, notes, code = loot("gc")
        self.assertIn("cases vidées : []", "\n".join(notes))
        vus = b"".join(afs(f["ITEMRT.AFS"])[:40])
        for c in map(bytes.fromhex, RENOMMES):
            self.assertEqual(code(c), tuple(c))
            self.assertIn(c, vus)

    def test_classe_photon_drop(self):
        """Classe d'outil 0x1A (Photon Drop) : poids nul partout dans les tables du disque, non nul dans celles du GC (phase 411)."""
        def poids(e):
            return struct.unpack_from("<10H", e, struct.unpack_from("<21I", e, items().rel_root(e, False))[15] + 20 * 0x1A)
        disk = afs(disque().lire("ITEMPT.AFS"))
        self.assertEqual({poids(e) for e in disk}, {(0,) * 10})
        gc = afs(loot("gc")[0]["ITEMPT.AFS"])
        self.assertEqual([poids(gc[k])[0] for k in range(0, 80, 10)], [15, 20, 50, 80] * 2)


if __name__ == "__main__":
    unittest.main()
