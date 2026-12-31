"""Phase 296 : socle du fichier PSO_V25__SYS (ext/sauve296, tools/dc/sauve296.py, docs/dc/411-sauvegarde-socle.md).

Trois niveaux :
- manifeste et outil (sans banc) ;
- fonctions de l'extension seules sous qemu-sh4 (CRC, contrôle du bloc, estimation des compteurs) ;
- banc SH-4 du lot 4 (tests/invariants_sauvegarde.py, fausse carte) : FICHE et SAUVE sur l'image de la phase, conversion
  CONV-1 à CONV-3."""
import functools
import json
import random
import shutil
import struct
import subprocess
import tempfile
import unittest
import zlib

from common import REPO, tool
from test_code_machine import USER, Machine, Script, ext_image, extension, needs_build, needs_qemu

NOM = "sauve296"
IMAGE, EXT_T, LU = 0x16FC, 0xE84, 0x280
MARQUE = struct.unpack("<I", b"P25S")[0]
CONVERTI, REFAIT = 1, 2
ABSENT = 0xFFFFFF05                                     # buIsExistFile : pas de fichier de ce nom
SANS_CARTE = 0xFFFFFF01                                 # buIsExistFile : pas de carte dans ce lecteur (-255)


def man():
    return json.loads((REPO / "ext" / NOM / "ext.json").read_text(encoding="utf-8"))


def bloc(materiaux=bytes(8), drapeaux=0, n=0, banque=b""):
    """Bloc d'extension scellé, comme ext296_image."""
    e = bytearray(EXT_T)
    struct.pack_into("<IHHIII", e, 0, MARQUE, 1, EXT_T, 0, drapeaux, n)
    e[0x14:0x14 + len(banque)] = banque
    e[0xD34:0xD3C] = materiaux
    struct.pack_into("<I", e, 8, zlib.crc32(e))
    return bytes(e)


class Manifeste(unittest.TestCase):
    def test_detours_et_preuves(self):
        """Chaque fonction recompilée a son détour ; chaque motif est trouvé une fois dans sa preuve."""
        m = man()
        pf = {p["orig"]: p for p in m["proof_functions"]}
        self.assertEqual({h["at"]: h["target"] for h in m["hooks"] if h["kind"] == "detour"}, {a: p["label"] for a, p in pf.items()})
        self.assertEqual(sorted(pf), sorted(["8C17F434", "8C17FAA0", "8C18055C", "8C181708", "8C182354", "8C182D74", "8C17FBB0",
                                             "8C17E9C0", "8C03FA5C", "8C03FC64"]))
        for p in pf.values():
            text = (REPO / "decomp" / p["proof"]).read_text()
            for e in p["edits"]:
                self.assertEqual(text.count(e["find"]), 1, e["find"])

    def test_six_constructeurs(self):
        """Les six fonctions qui construisent le fichier (deux appels, quatre copies en ligne du corps) passent par
        ext296_image et 0x16FC + 0xE84 ; aucune autre fonction de la preuve n'appelle buMakeBackupFileImage pour la fiche."""
        m = man()
        text = (REPO / "decomp" / m["proof_functions"][0]["proof"]).read_text()
        body = text[text.index("inline void main_data_build_vmu_image_body(void) {"):]
        body = body[:body.index("\n}\n")]
        self.assertEqual(text.count("main_data_build_vmu_image_body();"), 6)
        self.assertEqual(text.count("buMakeBackupFileImage(char_file_vmu_buffer"), 1)
        self.assertIn("h.save_data = char_file_image;", body)
        for p in m["proof_functions"][:6]:
            rep = "".join(e["replace"] for e in p["edits"])
            self.assertIn("h.save_data = ext296_image();\n    h.save_size = sizeof(CharFile) + 0xE84;", rep)

    def test_mots(self):
        """Trois mots posés, et les trois de la phase 493 (doc 639) : le nom (une chaîne, tous ses lecteurs), le nombre de blocs (mov #15 -> #20) et le saut de
        « CONTINUE » (mot littéral de frontend_goto_start_menu_wrap : mov.l, jmp @r0, nop, puis ce mot)."""
        hooks = [h for h in man()["hooks"] if h["kind"] == "word"]
        self.assertEqual([h["target"] for h in hooks if "target" in h], ["ext296_continuer"])
        self.assertEqual([(h["at"], h["expect"]) for h in hooks if "target" in h], [("8C03FA30", "8C1CCA48")])
        from common import exe
        o = 0x8C03FA28 - 0x8C010000
        self.assertEqual(exe()[o:o + 12], bytes.fromhex("01d02b400900000048ca1c8c"))
        w = {h["at"]: (h["expect"], h["value"]) for h in hooks if "value" in h}
        self.assertEqual(set(w), {"8C32529C", "8C17E568", "8C0280A8", "8C0280AC", "8C16BDFC"})
        old, new = (struct.pack("<I", int(x, 16)) for x in w["8C32529C"])
        self.assertEqual((b"PSO_" + old + b"_SYS", b"PSO_" + new + b"_SYS"), (b"PSO______SYS", b"PSO_V25__SYS"))
        old, new = (struct.pack("<I", int(x, 16)) for x in w["8C17E568"])
        self.assertEqual((old[2:], new[2:]), (bytes([15, 0xE4]), bytes([20, 0xE4])))     # mov #imm,r4
        self.assertEqual(old[:2], new[:2])
        self.assertEqual(20 * 512, LU + IMAGE + EXT_T)                                    # 20 blocs tout juste

    def test_mots_sans_perte(self):
        """Phase 493 : les octets posés sont ceux que le patch du serveur écrit au même endroit (relevés en jeu) : le recevoir
        en plus ne change rien. Ses neuf autres retouches tombent dans les fonctions que l'extension remplace."""
        import invariants_sauvegarde as S
        from common import exe
        code, base = bytearray(exe()), 0x8C010000
        for h in man()["hooks"]:
            if h["kind"] == "word" and "value" in h:
                o = int(h["at"], 16) - base
                self.assertEqual(struct.unpack_from("<I", code, o)[0], int(h["expect"], 16), h["at"])
                struct.pack_into("<I", code, o, int(h["value"], 16))
        remplacees = {}
        for d in ("sauve296/ext.json", "banque297/core.json"):
            m = json.loads((REPO / "ext" / d).read_text(encoding="utf-8"))
            remplacees |= {h["at"]: h["target"] for h in m["hooks"] if h["kind"] == "detour"}
        vivants = 0
        for a, octets in S.SANS_PERTE.items():
            o, b = a - base, bytes.fromhex(octets)
            if a in (0x8C0280AA, 0x8C16BDFE):
                vivants += 1
                self.assertEqual(bytes(code[o:o + len(b)]), b, f"{a:08X}")
        self.assertEqual(vivants, 2)
        self.assertLessEqual({"8C17EC58", "8C18055C", "8C181708", "8C182354", "8C182D74"}, set(remplacees))

    def test_option(self):
        """--sauvegarde v25 (défaut) ajoute ext/sauve296 ; v2 n'ajoute rien ; autre valeur refusée."""
        s = tool("sauve296")

        class Z:
            INCLUDES = []
        for argv, want in (([], True), (["--sauvegarde", "v25"], True), (["--sauvegarde=v2"], False)):
            Z.INCLUDES = []
            a = ["build", *argv, "--work", "x"]
            s.configure(None, Z, a)
            self.assertEqual(a, ["build", "--work", "x"])
            self.assertEqual(Z.INCLUDES, [s.EXT, *s.SUITE] if want else [])
        with self.assertRaises(SystemExit):
            s.configure(None, Z, ["--sauvegarde", "v3"])
        src = (REPO / "tools" / "dc" / "image260.py").read_text(encoding="utf-8")
        self.assertIn("sauve296.configure(work, zone154, gains_gc=bool(gc) and equi242.eq.gc_any())", src)

    def test_entete(self):
        """Disposition du bloc (include/sauve296.h) : celle du doc 410 §2."""
        h = (REPO / "ext" / NOM / "include" / "sauve296.h").read_text(encoding="utf-8")
        for t in ("+0x000 'P25S'", "+0x004 1", "+0x006 0xE84", "+0x008 CRC-32", "+0x00C", "+0x010", "+0x014 places 61 à 200",
                  "+0xD34 puissance, esprit, esquive, défense, chance, précision", "+0xD3C"):
            self.assertIn(t, h)
        self.assertEqual(4 * 5 + 140 * 0x18 + 8 + 0x148, EXT_T)


# ---- qemu : fonctions de l'extension seules ----------------------------------------------------------------------
@functools.lru_cache(None)
def built():
    img, seg = ext_image(NOM)
    return img, seg, extension(NOM)["sym"]


A, B = USER, USER + 0x2000


@needs_qemu
@needs_build
class Fonctions(unittest.TestCase):
    def run_(self, setup, fn, *args, dump=None):
        img, seg, sym = built()
        s = Script()
        setup(s, sym)
        s.call(sym["_" + fn], *args)
        if dump:
            s.dump(*dump)
        return Machine(img, {}, seg).run(s)

    def test_crc_et_controle(self):
        """ext296_crc : CRC-32 de zlib, champ +8 compté à 0 ; ext296_valide : marque, version, taille et CRC."""
        rng = random.Random(296)
        for k in range(4):
            e = bytearray(rng.randbytes(EXT_T))
            want = zlib.crc32(e[:8] + bytes(4) + e[12:])
            got, = self.run_(lambda s, _y: s.data(A, e), "ext296_crc", A)
            self.assertEqual(got, want)
        bon = bytearray(bloc(bytes(range(8)), 1, 77, rng.randbytes(0xD20)))
        cas = {"bon": (bytes(bon), 1)}
        for nom, (pos, x) in {"marque": (0, 1), "version": (4, 1), "taille": (6, 1), "crc": (8, 1), "contenu": (0x500, 4),
                              "compteurs": (0xD34, 1), "réserve": (EXT_T - 1, 0x80)}.items():
            f = bytearray(bon)
            f[pos] ^= x
            cas[nom] = (bytes(f), 0)
        for nom, (e, want) in cas.items():
            got, = self.run_(lambda s, _y: s.data(A, e), "ext296_valide", A)
            self.assertEqual(got, want, nom)

    def test_limite(self):
        """Limite GC : 250 pour les humains (0 HUmar, 3 RAmar, 6 FOmarl), 150 pour les six autres classes."""
        for c in range(9):
            self.assertEqual(self.run_(lambda s, _y: None, "ext296_limite", c)[0], 250 if c in (0, 3, 6) else 150, c)

    def base(self, cls, lvl):
        """Stats de la classe à ce niveau, par le jeu lui-même (char_file_set_level 8C027B60)."""
        img, seg, _sym = built()
        s = Script().fill(B, 0, 0x400).call(0x8C027B60, cls, B, lvl).dump(B + 0x34C, 14)
        return struct.unpack("<7h", Machine(img, {}, seg).run(s)[1])

    def estimer(self, cls, lvl, stats):
        d = bytearray(0x41C)
        d[0x3A1] = cls & 0xFF
        struct.pack_into("<7h", d, 0x34C, *stats)
        struct.pack_into("<i", d, 0x364, lvl)
        return self.run_(lambda s, _y: s.data(A, d).fill(B, 0xEE, 8), "ext296_estimer", A, B, dump=(B, 8))[1]

    LIRE, RENDRE = 0x8C1A8B10, 0x8C011EC0                # TGStream_load_file_alloc, syFree_wrap

    def estimer_gc(self, cls, lvl, st, table):
        """Construction en gc : ext296_gains nomme un fichier ; le chargeur rend G (0 : absent). Rend (compteurs, appels)."""
        from test_code_machine import LOG, log_entries
        img, seg, sym = built()
        d = bytearray(0x41C)
        d[0x3A1] = cls
        struct.pack_into("<7h", d, 0x34C, *st)
        struct.pack_into("<i", d, 0x364, lvl)
        G, NOM = USER + 0x8000, USER + 0x7000
        s = Script().data(A, d).data(NOM, b"G.BIN\0\0\0").w32(sym["_ext296_gains"], NOM)
        if table is not None:
            s.data(G, table)
        s.call(sym["_ext296_estimer"], A, B).dump(B, 8).dump(LOG, 0x100)
        stubs = {self.LIRE: (G if table is not None else 0, False), self.RENDRE: (0, False)}
        _r, m, log = Machine(img, stubs, seg).run(s)
        return m, [((self.LIRE, self.RENDRE)[x[0]], x[1]) for x in log_entries(log)], NOM, G

    def test_gains_fichier(self):
        """Phase 437 : la table du disque, lue dans un fichier (9 000 octets), donne la même estimation que la table du disque
        chargée ; une table changée change l'estimation. Une lecture, et le bloc du tas est rendu."""
        from common import exe
        t = tool("sauve296").gains_dc(exe())
        self.assertEqual(len(t), 9 * 200 * 5)
        for cls, lvl in ((2, 40), (7, 120), (8, 199)):
            b = self.base(cls, lvl)
            st = (b[0] + 30, b[1] + 10, b[2] + 4, b[3], b[4] + 12, b[5] + 60, b[6] + 6)
            ref = self.estimer(cls, lvl, st)
            m, log, nom, g = self.estimer_gc(cls, lvl, st, t)
            self.assertEqual(m, ref, (cls, lvl))
            self.assertEqual(log, [(self.LIRE, nom), (self.RENDRE, g)])
            plus = bytearray(t)
            plus[(cls * 200 + 1) * 5] += 10                                                  # +10 ATP au niveau 2
            self.assertEqual(self.estimer_gc(cls, lvl, st, bytes(plus))[0][0], ref[0] - 5)

    def test_gains_absent(self):
        """Fichier absent ou tas plein : la table chargée par le jeu, rien à rendre."""
        b = self.base(2, 40)
        st = (b[0] + 30, *b[1:])
        m, log, nom, _g = self.estimer_gc(2, 40, st, None)
        self.assertEqual((m, log), (self.estimer(2, 40, st), [(self.LIRE, nom)]))

    def test_fichier_du_disque(self):
        """L'outil ajoute le fichier et garde ceux d'avant ; le module porte son nom, sans dossier."""
        import pathlib
        z = tool("sauve296")
        out = z.fichiers(lambda *a: {"/PSO/X.BIN": b"x"})(None, None, None, lambda s: None)
        self.assertEqual({k: len(v) for k, v in out.items()}, {"/PSO/X.BIN": 1, z.FICHIER: 9000})
        with tempfile.TemporaryDirectory() as d:
            src = (z.module_dc(d).parent / "gains_dc.cpp").read_text(encoding="utf-8")
        self.assertIn('ext296_gains = "SAUVE437_GAINS.BIN"', src)
        self.assertLess(len(pathlib.PurePosixPath(z.FICHIER).name), 32)

    def test_estimation(self):
        """Compteurs estimés : (stat - base de la classe à son niveau) / 2 (/ 20 en ATA), au moins 0 ; somme des six
        ramenée à la limite (phase 298, doc 413) ; deux octets réservés à 0."""
        for cls, lvl in ((0, 0), (3, 50), (4, 99), (8, 150), (5, 199)):
            b = self.base(cls, lvl)
            atp, mst, evp, hp, dfp, ata, lck = b
            self.assertEqual(self.estimer(cls, lvl, b), bytes(8), (cls, lvl))                 # aucun matériau
            got = self.estimer(cls, lvl, (atp + 20, mst + 7, evp - 30, hp + 99, dfp + 2, ata + 205, lck + 1))
            self.assertEqual(got, bytes([10, 3, 0, 1, 0, 10, 0, 0]), (cls, lvl))
        b = self.base(1, 80)                                                                 # HUnewearl : 150
        got = self.estimer(1, 80, (b[0] + 400, b[1] + 200, b[2], b[3], b[4] + 100, b[5], b[6] + 100))   # 200+100+50+50 = 400
        self.assertEqual(got[:5], bytes([75, 37, 0, 18, 18]))
        self.assertLessEqual(sum(got[:5]), 150)
        b = self.base(0, 80)                                                                 # HUmar : 250
        got = self.estimer(0, 80, (b[0] + 200, b[1], b[2] + 100, b[3], b[4] + 100, b[5] + 20 * 300, b[6] + 100))
        self.assertEqual(got, bytes([45, 0, 22, 22, 22, 136, 0, 0]))                         # 250 et 300 de précision : 550
        self.assertEqual(self.estimer(12, 5, self.base(0, 5)), bytes(8))                    # classe hors table : 0
        self.assertEqual(self.estimer(0, 500, self.base(0, 199)), bytes(8))                 # niveau borné à 199


# ---- banc SH-4 : invariants et conversion -----------------------------------------------------------------------
def _banc():
    try:
        import banc
        return banc.needs_banc
    except Exception as e:                               # noqa: BLE001
        return unittest.skip(f"banc : {e}")


needs_banc = _banc()
STUB = """
    .text
    .global _s
_s: mov.l   Lt,r1
    mov.l   @r1+,r2
    mov.l   @r1+,r0
    mov.l   @r1+,r3
    cmp/eq  r0,r4
    bt      1f
    rts
    mov     r3,r0
1:  tst     r2,r2
    bt      2f
    mov.l   @r1+,r3
    mov.l   @r1+,r0
    cmp/eq  r3,r5
    bt      3f
    bra     1b
    add     #-1,r2
2:  mov.l   @r1,r0
3:  rts
    nop
    .balign 4
Lt: .long TABLE
"""


@functools.lru_cache(None)
def stub_noms(table):
    """buIsExistFile selon le lecteur (r4) et le nom (r5). Table : nombre n, lecteur de la carte, valeur pour les autres
    lecteurs (pas de carte), n couples (adresse du nom, valeur), valeur par défaut."""
    with tempfile.TemporaryDirectory() as d:
        d = __import__("pathlib").Path(d)
        (d / "s.s").write_text(STUB)
        subprocess.run(["sh-elf-as", "--isa=sh4", "-little", "--defsym", f"TABLE={table:#x}", "-o", d / "s.o", d / "s.s"], check=True)
        subprocess.run(["sh-elf-ld", "-EL", "-Ttext=0", "-e", "0", "-o", d / "s.elf", d / "s.o"], check=True)
        subprocess.run(["sh-elf-objcopy", "-O", "binary", "-j", ".text", d / "s.elf", d / "s.bin"], check=True)
        return (d / "s.bin").read_bytes()


@needs_banc
@needs_build
@unittest.skipUnless(shutil.which("sh-elf-as"), "absent : sh-elf-as")
class Banc296(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import essais as E
        import invariants as I
        import invariants_sauvegarde as S
        from banc import ARENA, Banc
        cls.E, cls.I, cls.S, cls.ARENA = E, I, S, ARENA
        img, seg, sym = built()
        cls.img, cls.seg, cls.sym = img, seg, sym

        def neuve():
            b = E.regler(Banc(img, seg))
            E.preparer(b, 0)
            return b
        cls.j = I.Appel(neuve(), (), neuve)
        cls.vivant = sym["_ext296_vif"]

    def test_format(self):
        """L'image de la phase écrit PSO_V25__SYS sur 20 blocs, avec bloc d'extension ; l'original, PSO______SYS sur 15."""
        S = self.S
        self.assertEqual(S.format_de(self.j), S.Format("PSO_V25__SYS", 20, True))
        self.assertEqual(S.format_de(S.origine()), S.ANCIEN)

    def test_invariants_fiche_et_sauve(self):
        """FICHE-1 à 8 et SAUVE-1 à 10 (paramétriques : nom, blocs, image chiffrée égale à l'original, bloc scellé)."""
        ids = {i for i in self.I.REGLES if i.startswith(("FICHE-", "SAUVE-"))}
        self.assertEqual(len(ids), 18)
        img, seg, _s = built()
        self.assertEqual(self.I.verifier(img, seg, ids=ids), {})

    # -- outils de la fausse carte --
    def console(self, existe, libre=200, choix=1, cles=(0x1234567, 0x89ABCDE), fichier=None, occupee=0):
        """Console de la phase avec une carte : existe = {nom: valeur de buIsExistFile} ; fichier sur la carte."""
        S = self.S
        c = S.Console(self.j.neuve())
        c.cles(*cles)
        c.regler(1, 0, occupee, {"title_choice_flag_get": choix, "r11.libshinobi.a._buGetDiskFree": libre,
                                 "r11.libshinobi.a._buDeleteFile": 0})
        noms = {"nouveau": 0x8C325298, "ancien": self.sym["_ext296_ancien"], "gcd": 0x8C3252E9, "2gc": 0x8C32533A}
        table, code = self.ARENA + 0x3F000, self.ARENA + 0x3F100
        rows = [(noms[n], v) for n, v in existe.items()]
        c.b.poke(table, struct.pack(f"<III{2 * len(rows)}II", len(rows), 0, SANS_CARTE, *[x for r in rows for x in r], ABSENT))
        c.b.poke(code, stub_noms(table))
        c.b.poke(S.sdk("buIsExistFile"), S._hw(0xD001, 0x402B, 0x0009, 0x0009) + struct.pack("<I", code))
        t = dict(c.b._stubs)
        t.pop(S.sdk("buIsExistFile"), None)
        c.b.stubs(t)
        c.inserer(fichier or S.fichier_origine("vraie")[1])
        return c

    def appel(self, c, fn, *args):
        x = c.b.run(self.sym["_" + fn], args, pas=10**8, r15=self.E.SP, suite=True)
        self.assertEqual(x.issue, "retour", fn)
        return x

    def lire(self, fichier, cles=(0x1234567, 0x89ABCDE)):
        """Fichier relu par l'image de la phase : (fiche, bloc vivant)."""
        S = self.S
        k = S.Console(self.j.neuve())
        k.cles(*cles)
        k.poser(b"\xEE" * S.P1, b"\xEE" * S.P2)
        k.inserer(fichier)
        self.assertEqual(k.tache(7), [8, 9, 0])
        return k.fiche(), k.b.peek(self.vivant, EXT_T)

    def estime(self, c, p1):
        c.b.poke(self.ARENA + 0x3E000, p1)
        c.b.run(self.sym["_ext296_estimer"], (self.ARENA + 0x3E000, self.ARENA + 0x3E800), pas=10**6, r15=self.E.SP, suite=True)
        return c.b.peek(self.ARENA + 0x3E800, 8)

    def test_conv1_conversion(self):
        """CONV-1 : « CONTINUE », PSO_V25__SYS absent, PSO______SYS présent, place suffisante : une seule écriture, sous le
        nouveau nom, 20 blocs ; même fiche ; bloc neuf marqué « converti », compteurs estimés ; ancien fichier ni écrit
        ni effacé."""
        S = self.S
        for libre, gc in ((20, 0), (200, 0), (50, ABSENT)):
            c = self.console({"nouveau": ABSENT, "ancien": 0, "gcd": ABSENT, "2gc": gc}, libre)
            c.poser(b"\xEE" * S.P1, b"\xEE" * S.P2)
            x = self.appel(c, "ext296_convert")
            self.assertEqual(x.r[0], 1, (libre, gc))
            qui, f = c.carte()
            self.assertEqual(qui[1:], ("PSO_V25__SYS", 20, 1), (libre, gc))
            self.assertNotIn(S.sdk("buDeleteFile"), [y[0] for y in x.journal])
            self.assertIsNone(S.ext_faute(c.format, f))
            (p1, p2), e = self.lire(f)
            q1, q2 = S.vraie_fiche()
            self.assertEqual((p1[:3] + p1[4:], p2), (q1[:3] + q1[4:], q2))
            self.assertEqual(struct.unpack_from("<I", e, 0xC)[0], CONVERTI)
            self.assertEqual(e[0xD34:0xD3C], self.estime(c, q1))
            self.assertEqual(c.b.r32(self.sym["_ext296_conv"]), 0)

    def test_conv2_rien_ecrit(self):
        """CONV-2 : rien n'est écrit si « NEW GAME », si le nouveau fichier existe, si la carte manque de place (VMU
        pleine : 19 blocs avec le fichier de cartes, 49 sans), si l'ancien vient d'une autre console, ou si la carte reste
        occupée ; la fiche en mémoire n'est pas changée par une lecture refusée."""
        S = self.S
        ok = {"nouveau": ABSENT, "ancien": 0, "2gc": 0}
        for nom, k in {"NEW GAME": dict(choix=0), "nouveau présent": dict(existe={**ok, "nouveau": 0}),
                       "ancien absent": dict(existe={**ok, "ancien": ABSENT}), "carte occupée (nouveau)": dict(existe={**ok, "nouveau": 0xFFFFFFFF}),
                       "19 blocs libres": dict(libre=19), "49 blocs, sans cartes": dict(existe={**ok, "2gc": ABSENT}, libre=49),
                       "autre console": dict(cles=(0x1234568, 0x89ABCDF)), "carte toujours occupée": dict(occupee=1)}.items():
            c = self.console(k.get("existe", ok), k.get("libre", 200), k.get("choix", 1), k.get("cles", (0x1234567, 0x89ABCDE)),
                             occupee=k.get("occupee", 0))
            temoin = S.fiche_hasard(9)
            c.poser(*temoin)
            x = self.appel(c, "ext296_convert")
            self.assertEqual((x.r[0], c.carte()[0][3]), (0, 0), nom)
            self.assertEqual(c.fiche(), temoin, nom)
            self.assertEqual(c.b.r32(self.sym["_ext296_conv"]), 0, nom)

    def test_conv3_relecture(self):
        """CONV-3 : un fichier PSO_V25__SYS relu rend son bloc tel quel (compteurs compris) ; bloc abîmé : fiche lue, bloc
        refait (« refait », compteurs estimés) ; image abîmée : tout refusé, bloc vivant intact ; personnage neuf : bloc vide."""
        S = self.S
        c = S.Console(self.j.neuve())
        c.cles(0x1234567, 0x89ABCDE)
        c.poser(*S.vraie_fiche())
        e = bloc(bytes([9, 8, 7, 6, 5, 4, 0, 0]), 0, 0, bytes(range(256)) * 3)
        c.b.poke(self.vivant, e)
        self.assertEqual(c.tache(4), [5, 6, 0])
        _q, f = c.carte()
        self.assertEqual(f[LU + IMAGE:LU + IMAGE + EXT_T], e)
        self.assertEqual(f[0:16], b"PSOV2.5/MAIN    ")                     # commentaire VMU
        (p1, p2), lu = self.lire(f)
        self.assertEqual(lu, e)
        g = bytearray(f)
        g[LU + IMAGE + 0x600] ^= 1
        (p1, p2), lu = self.lire(bytes(g))
        self.assertEqual(p2, S.vraie_fiche()[1])
        self.assertEqual(struct.unpack_from("<I", lu, 0xC)[0], REFAIT)
        self.assertEqual(lu[0xD34:0xD3C], self.estime(c, S.vraie_fiche()[0]))
        self.assertEqual(lu[:8], bloc()[:8])                                              # scellé à la prochaine écriture
        k = S.Console(self.j.neuve())
        k.cles(0x1234567, 0x89ABCDE)
        k.b.poke(self.vivant, e)
        temoin = S.fiche_hasard(9)
        k.poser(*temoin)
        h = bytearray(f)
        h[LU + 0x40] ^= 1
        k.inserer(bytes(h))
        k.tache(7)
        self.assertEqual((k.fiche(), k.b.peek(self.vivant, EXT_T)), (temoin, e))
        n = S.Console(self.j.neuve())
        n.regler(faux={"load_file_alloc": S.TAMPON, "syFree_wrap_8C011EC0": 0})
        n.b.poke(self.vivant, e)
        self.assertEqual(n.tache(2), [4, 5, 6, 0])
        self.assertEqual(n.carte()[1][LU + IMAGE:LU + IMAGE + EXT_T], bloc())

    def test_conv4_continuer(self):
        """CONV-4 : « CONTINUE » (frontend_goto_start_menu_wrap, 8C03FA28) passe par la conversion, puis l'écran de choix
        de carte ; carte à l'ancien fichier seul et sans place : écran TAdVmuSpace (raison 0), rien d'écrit ; nouveau
        fichier ailleurs : choix de carte."""
        S = self.S
        n = S.noms()
        ecrans = {n[k]: k for k in ("frontend_screen_goto_vt8C281D5C", "frontend_screen_goto_vt8C273464",
                                    "vmu_space_screen_set_reason")}
        ok = {"nouveau": ABSENT, "ancien": 0, "2gc": 0}
        for nom, existe, libre, ecrits, vus in (
                ("conversion", ok, 200, 1, [(n["frontend_screen_goto_vt8C281D5C"],)]),
                ("pleine", ok, 19, 0, [(n["vmu_space_screen_set_reason"], 0), (n["frontend_screen_goto_vt8C273464"],)]),
                ("nouveau présent", {**ok, "nouveau": 0}, 19, 0, [(n["frontend_screen_goto_vt8C281D5C"],)])):
            c = self.console(existe, libre)
            t = dict(c.b._stubs)
            t.update(dict.fromkeys(ecrans, 0))
            c.b.stubs(t)
            c.poser(b"\xEE" * S.P1, b"\xEE" * S.P2)
            x = c.b.run(0x8C03FA28, (), pas=10**8, r15=self.E.SP, suite=True)
            self.assertEqual(x.issue, "retour", nom)
            self.assertEqual(c.carte()[0][3], ecrits, nom)
            got = [y for y in x.journal if y[0] in ecrans]
            self.assertEqual([y[:len(v)] for y, v in zip(got, vus)], vus, nom)
            self.assertEqual(len(got), len(vus), nom)

    def test_titre(self):
        """Titre : le nouveau fichier, sinon l'ancien (« CONTINUE » possible avant la conversion) ; aucun : -1."""
        for existe, want in (({"nouveau": 0, "ancien": ABSENT}, 0), ({"nouveau": ABSENT, "ancien": 0}, 0),
                             ({"nouveau": ABSENT, "ancien": ABSENT}, 0xFFFFFFFF), ({"nouveau": 0xFFFFFFFF, "ancien": 0}, 0xFFFFFFFE)):
            c = self.console(existe)
            self.assertEqual(self.appel(c, "ext296_find_sys").r[0], want, existe)
