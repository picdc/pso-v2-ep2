"""Phase 297 : banque à 200 places (ext/banque297, docs/dc/412-banque-200.md).

Trois niveaux :
- la forme : fonctions détournées, bornes, plus aucun lecteur de l'ancien tableau ;
- les fonctions de la banque sous qemu-sh4 : allers-retours de 0 à 200 objets, dépôt du 201e, retrait au milieu, quête ;
- le banc SH-4 avec la fausse carte : sauvegarde, rechargement, sauvegarde coupée, fichier converti, bloc refait."""
import functools
import json
import re
import struct
import unittest

from common import REPO, tool
from test_code_machine import USER, Machine, Script, ext_image, extension, needs_build, needs_qemu
from test_regles25x import refs
from test_sauve296 import CONVERTI, EXT_T, IMAGE, LU, REFAIT, bloc, needs_banc

NOM = "banque297"
PART2P, N, MESETA, ANCIENNE = 0x8C4EC4E4, 0x8C4EBC20, 0x8C4EBC24, 0x8C4EB680
P2, D, S = USER + 0x10000, USER, USER + 0x100          # partie 2, objet donné, sortie
VIDE = struct.pack("<12sII4x", b"", 0xFFFFFFFF, 0)      # ItemData_clear : identifiant à -1


def man(n="core.json"):
    return json.loads((REPO / "ext" / NOM / n).read_text(encoding="utf-8"))


def obj(k, n=1):
    """Objet k de la banque : des armes toutes différentes ; place de 24 octets, comme rangée par le jeu."""
    return struct.pack("<4B8xIIHH", 0, 1 + k % 12, k // 12, 0, 0x1000 + k, 0, n, 1)


class Forme(unittest.TestCase):
    def test_detours(self):
        """Dix-neuf détours : les treize fonctions de la banque et six fonctions recompilées, chaque motif trouvé une fois."""
        m = man()
        d = {h["at"]: h["target"] for h in m["hooks"]}
        self.assertEqual({h["kind"] for h in m["hooks"]}, {"detour"})
        pf = {p["orig"]: p["label"] for p in m["proof_functions"]}
        self.assertEqual(sorted(pf), ["8C15C0E8", "8C15C250", "8C15C690", "8C17EC58", "8C17F34C", "8C1A7034"])
        self.assertEqual({a: d[a] for a in pf}, pf)
        self.assertEqual(sorted(set(d) - set(pf)), ["8C15B5E4", "8C15B640", "8C15B6C4", "8C15B718", "8C15B82C", "8C15B8F4", "8C15B9C8",
                                                    "8C15BAA0", "8C15BB2C", "8C15BCB0", "8C15BD88", "8C15BDB4", "8C15BE38"])
        for p in m["proof_functions"]:
            text = (REPO / "decomp" / p["proof"]).read_text()
            for e in p["edits"]:
                self.assertEqual(text.count(e["find"]), 1, e["find"])

    def test_ancien_tableau_sans_lecteur(self):
        """Les quatorze mots qui visent 8C4EB680 sont tous dans des fonctions détournées ; le nombre et les mésètas restent
        en place, donc leurs autres lecteurs (comptoir, liste de retrait) ne changent pas."""
        from common import exe, functions
        img, fn = exe(), functions()
        debuts = sorted(fn)
        import bisect
        detours = {int(h["at"], 16) for h in man()["hooks"]}
        mots = [0x8C010000 + o for o in range(0, len(img) - 3, 4) if struct.unpack_from("<I", img, o)[0] == ANCIENNE]
        self.assertEqual(len(mots), 14)
        self.assertLessEqual({debuts[bisect.bisect_right(debuts, a) - 1] for a in mots}, detours)
        # aucun mot ne vise l'intérieur du tableau
        self.assertEqual([o for o in range(0, len(img) - 3, 4) if ANCIENNE < struct.unpack_from("<I", img, o)[0] < N], [])

    def test_vidages(self):
        """Fiche vidée : trois chemins vident la banque de l'image écrite, tous préviennent ext296_image ; deux appelants de
        char_file_wipe_items_and_bank, qui vide aussi l'extension."""
        s = json.loads((REPO / "ext" / "sauve296" / "ext.json").read_text(encoding="utf-8"))
        pf = {p["func"]: p for p in s["proof_functions"] + man()["proof_functions"]}
        text = (REPO / "decomp" / pf["char_file_force_save"]["proof"]).read_text()
        self.assertEqual(text.count("memset(char_file_image->bank.bank, 0,"), 3)
        self.assertEqual(sorted(n for n, p in pf.items() if any("ext296_sans_banque = 1;" in e["replace"] for e in p["edits"])),
                         ["char_file_force_save", "char_file_save_reload_check", "char_file_save_to_vmu"])
        r = refs()
        if r:
            self.assertEqual(sorted(r[0x8C17F34C]), ["TLobby_on_checksum_reply", "char_file_decode_loaded_image"])

    def test_option(self):
        """Liée seulement avec le fichier PSO_V25__SYS : --sauvegarde v2 garde la banque d'origine."""
        s = tool("sauve296")

        class Z:
            INCLUDES = []
        for v, want in (("v25", True), ("v2", False)):
            Z.INCLUDES = []
            s.configure(None, Z, ["--sauvegarde", v])
            self.assertEqual(REPO / "ext" / NOM / "core.json" in Z.INCLUDES, want)
        src = (REPO / "ext" / NOM / "banque297.cpp").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"#define PLACES\s+(\d+)", src), ["200"])


# ---- qemu ------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def built():
    img, seg = ext_image(NOM)
    return img, seg, extension(NOM)["sym"]


@needs_qemu
@needs_build
class Qemu(unittest.TestCase):
    def setUp(self):
        self.img, self.seg, sym = built()
        self.table, self.vif = sym["_ext297_banque"], sym["_ext296_vif"]

    def lancer(self, s):
        return Machine(self.img, {}, self.seg).run(s)

    def depart(self):
        return Script().fill(P2, 0, 0x12D8).w32(PART2P, P2).call(0x8C15B5E4, keep=False)

    def remplir(self, s, objets):
        """Table posée d'un bloc : objets, places vides, nombre."""
        o = b"".join(objets).ljust(200 * 24, b"\0")
        for k in range(0, len(o), 4):
            v, = struct.unpack_from("<I", o, k)
            s.w32(self.table + k, v)
        return s.w32(N, len(objets)).w32(MESETA, 4321)

    def etat(self, s):
        return (s.dump(self.table, 4800).dump(N, 8).dump(P2 + 0x244, 0x5A8).dump(self.vif, EXT_T))

    def test_aller_retour(self):
        """0, 1, 59, 60, 61, 199 et 200 objets : rangés (60 dans la fiche, le reste dans le bloc), relus à l'identique."""
        for n in (0, 1, 59, 60, 61, 199, 200):
            l = [obj(k) for k in range(n)]
            s = self.remplir(self.depart(), l).call(0x8C15B6C4, keep=False).dump(P2 + 0x244, 0x5A8).dump(self.vif, EXT_T)
            s.fill(self.table, 0xEE, 4800).w32(N, 0xEE).w32(MESETA, 0xEE).call(0x8C15B640, keep=False)
            fiche, ext, table, compte = self.lancer(s.dump(self.table, 4800).dump(N, 8))
            self.assertEqual(struct.unpack_from("<II", fiche), (min(n, 60), 4321), n)
            self.assertEqual(fiche[8:], b"".join(l[:60]).ljust(0x5A0, b"\0"), n)
            self.assertEqual(struct.unpack_from("<I", ext, 0x10)[0], n)
            self.assertEqual(ext[0x14:0xD34], b"".join(l[60:]).ljust(0xD20, b"\0"), n)
            self.assertEqual(table[:24 * n], b"".join(l), n)
            self.assertFalse(any(table[k + 0x16] for k in range(24 * n, 4800, 24)), n)
            self.assertEqual(struct.unpack("<II", compte), (n, 4321))

    def test_depot(self):
        """Dépôts un à un : le 61e et le 200e entrent, le 201e est refusé et rien ne change."""
        s = self.depart()
        for k in range(200):
            s.data(D, obj(k)[:20]).call(0x8C15B718, D, 1)
        s.call(0x8C15BE38).dump(self.table, 4800).data(D, obj(200)[:20]).call(0x8C15B718, D, 1)
        *r, libre, avant, refus, apres, compte = self.lancer(s.dump(self.table, 4800).dump(N, 8))
        self.assertEqual((r, libre, refus), ([1] * 200, 0, 0))
        self.assertEqual(avant, b"".join(obj(k) for k in range(200)))
        self.assertEqual((apres, struct.unpack("<II", compte)[0]), (avant, 200))

    def test_outils_en_pile(self):
        """Banque pleine : un outil déjà en pile entre encore (place 10 - pile), un nouvel outil non."""
        mono, autre = bytes([3, 0, 0]), bytes([3, 6, 0])
        l = [obj(k) for k in range(199)] + [struct.pack("<12sIIHH", mono, 7, 0, 4, 1)]
        s = self.remplir(self.depart(), l)
        for code in (mono, autre):
            s.data(D, code.ljust(20, b"\0")).call(0x8C15BCB0, D).call(0x8C15B718, D, 5)
        r = self.lancer(s.dump(self.table + 199 * 24, 24).dump(N, 8))
        self.assertEqual(r[:4], [6, 1, 0, 0])
        self.assertEqual(struct.unpack_from("<H", r[4], 0x14)[0], 9)
        self.assertEqual(struct.unpack("<II", r[5])[0], 200)

    def test_retrait_au_milieu(self):
        """Retrait des places 0, 59, 60, 130 et 199 d'une banque pleine, comme la fenêtre (retirer, tasser, ranger), puis
        relecture : l'objet rendu est le bon, les 199 autres restent, dans l'ordre, sans perte ni double."""
        l = [obj(k) for k in range(200)]
        for i in (0, 59, 60, 130, 199):
            s = self.remplir(self.depart(), l).call(0x8C15B82C, i, S).dump(S, 20).call(0x8C15B9C8, i, 1, keep=False)
            s.call(0x8C15BDB4, keep=False).call(0x8C15B6C4, keep=False).call(0x8C15B640, keep=False)
            r, rendu, table, compte, fiche, ext = self.lancer(self.etat(s))
            reste = l[:i] + l[i + 1:]
            self.assertEqual((r, rendu), (1, l[i][:20]), i)
            self.assertEqual(table[:199 * 24], b"".join(reste), i)
            self.assertEqual(table[199 * 24:], VIDE, i)
            self.assertEqual(struct.unpack("<II", compte)[0], 199)
            self.assertEqual(struct.unpack_from("<I", ext, 0x10)[0], 199)
            self.assertEqual(fiche[8:] + ext[0x14:0xD34], table)
        s = self.remplir(self.depart(), l)                                       # hors bornes, place vide : rien
        for i in (200, 0x7FFFFFFF, 0xFFFFFFFF):
            s.call(0x8C15B82C, i, S).call(0x8C15B8F4, i, S, S + 0x20).call(0x8C15B9C8, i, 1, keep=False)
        *r, compte = self.lancer(s.dump(N, 4).call(0x8C15B9C8, 5, 1, keep=False).call(0x8C15B9C8, 5, 1, keep=False).dump(N, 4))
        self.assertEqual(r, [0] * 6 + [200])
        self.assertEqual(compte, 199)

    def test_quete(self):
        """Commande DE (8C15BAA0) : l'objet pris dans la seconde moitié est retiré, le nombre baisse, et la fiche suit : il ne
        revient pas quand le comptoir relit la fiche."""
        l = [obj(k) for k in range(150)]
        s = self.remplir(self.depart(), l).call(0x8C15B6C4, keep=False).data(D, l[120][:12] + bytes(8))
        s.call(0x8C15BAA0, D).dump(N, 4).call(0x8C15B640, keep=False).dump(N, 4).dump(self.table, 4800).call(0x8C15BAA0, D).dump(N, 4)
        r, n1, n2, table, encore, n3 = self.lancer(s)
        self.assertEqual((r, n1, n2, encore, n3), (1, 149, 149, 0, 149))
        self.assertEqual(table[:150 * 24], b"".join(l[:120]) + VIDE + b"".join(l[121:]))

    def test_nombre_repare(self):
        """Nombre faux dans la fiche (doc 271) : recompté à la lecture ; fiche sans aucun objet : l'extension est ignorée."""
        l = [obj(k) for k in range(100)]
        s = self.remplir(self.depart(), l).call(0x8C15B6C4, keep=False).w32(P2 + 0x244, 33).w32(self.vif + 0x10, 7)
        s.call(0x8C15B640, keep=False).dump(N, 4).fill(P2 + 0x244, 0, 0x5A8).call(0x8C15B640, keep=False).dump(N, 4)
        n1, n2 = self.lancer(s)
        self.assertEqual((n1, n2), (100, 0))

    def test_tri(self):
        """Fermeture de la fenêtre de dépôt : 200 objets triés par code, aucun perdu."""
        l = [obj((k * 77) % 200) for k in range(200)]
        s = self.remplir(self.depart(), l).call(0x8C15BD88, keep=False).dump(self.table, 4800)
        t, = self.lancer(s)
        got = [t[k:k + 24] for k in range(0, 4800, 24)]
        self.assertEqual(got, sorted(l, key=lambda x: x[:3]))


# ---- banc SH-4, fausse carte -------------------------------------------------------------------------------------
@needs_banc
@needs_build
class Carte(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import essais as E
        import invariants as I
        import invariants_sauvegarde as S
        from banc import Banc
        cls.I, cls.S = I, S
        img, seg, sym = built()

        def neuve():
            b = E.regler(Banc(img, seg))
            E.preparer(b, 0)
            return b
        cls.j = I.Appel(neuve(), (), neuve)
        cls.table, cls.vif = sym["_ext297_banque"], sym["_ext296_vif"]
        cls.pleine = [obj(k) for k in range(200)]

    def console(self, objets=None, suite=None, combat=0, actif=1, fichier=None):
        """Partie en cours : fiche du vidage, banque donnée, rangée par le jeu."""
        S = self.S
        c = S.en_jeu(self.j, fichier)
        c.b.w32(S.SUITE, suite or S.EN_LIGNE), c.b.poke(S.COMBAT, bytes([combat])), c.b.w32(S.ACTIVE, actif)
        if objets is not None:
            c.b.poke(self.vif, bloc())
            c.b.poke(self.table, b"".join(objets).ljust(4800, b"\0"))
            c.b.w32(N, len(objets), 777)
            c.j("bank_save_to_char_file", suite=True)
        return c

    def banque(self, c):
        """(objets de la table, nombre)."""
        t = c.b.peek(self.table, 4800)
        return [x for x in (t[k:k + 24] for k in range(0, 4800, 24)) if x[0x16:] != b"\0\0"], c.b.r32(N)

    def moities(self, c):
        """Partie 2 et bloc vivant : (nombre, objets) de chaque moitié."""
        p2, e = c.fiche()[1], c.b.peek(self.vif, EXT_T)
        return (struct.unpack_from("<I", p2, 0x244)[0], p2[0x24C:0x7EC]), (struct.unpack_from("<I", e, 0x10)[0], e[0x14:0xD34])

    def relire(self, fichier, actif=1):
        S = self.S
        k = S.Console(self.j.neuve())
        k.cles(0x1234567, 0x89ABCDE)
        k.b.w32(S.ACTIVE, actif)
        k.poser(b"\xEE" * S.P1, b"\xEE" * S.P2)
        k.b.poke(self.table, b"\xEE" * 4800)
        k.inserer(fichier)
        self.assertEqual(k.tache(7), [8, 9, 0])
        return k

    def test_sauver_recharger(self):
        """Les cinq chemins de sauvegarde en jeu, avec 0, 60, 61 et 200 objets : le fichier relu rend la même banque."""
        S = self.S
        for chemin, (suite, combat, _bon, _a) in S.CHEMINS.items():
            for n in (0, 60, 61, 200):
                c = self.console(self.pleine[:n], suite, combat)
                c.j(chemin, 0, suite=True, pas=3 * 10**7)
                qui, f = c.carte()
                self.assertEqual(qui[3], 1, (chemin, n))
                self.assertIsNone(S.ext_faute(c.format, f))
                k = self.relire(f)
                self.assertEqual(self.banque(k), (self.pleine[:n], n), (chemin, n))
                self.assertEqual(self.moities(k), self.moities(c), (chemin, n))

    def test_sauvegarde_coupee(self):
        """save_enabled == 0 : les trois chemins qui vident la banque de l'image vident aussi le bloc écrit ; la banque en
        mémoire reste entière, et la sauvegarde suivante (save_enabled revenu) l'écrit toute."""
        S = self.S
        for chemin in ("char_file_save_to_vmu", "char_file_force_save", "char_file_save_reload_check"):
            suite, combat, _b, _a = S.CHEMINS[chemin]
            c = self.console(self.pleine, suite, combat, actif=0)
            avant = self.moities(c)
            c.j(chemin, 0, suite=True, pas=3 * 10**7)
            self.fond(c)
            f = c.carte()[1]
            e = f[LU + IMAGE:]
            self.assertIsNone(S.ext_faute(c.format, f))
            self.assertEqual((struct.unpack_from("<I", e, 0x10)[0], any(e[0x14:0xD34])), (0, False), chemin)
            self.assertEqual(self.banque(self.relire(f)), ([], 0), chemin)
            self.assertEqual((self.moities(c), self.banque(c)), (avant, (self.pleine, 200)), chemin)
            c.b.w32(S.ACTIVE, 1)
            c.j(chemin, 0, suite=True, pas=3 * 10**7)
            self.fond(c)
            self.assertEqual(c.carte()[0][3], 2, chemin)
            self.assertEqual(self.banque(self.relire(c.carte()[1])), (self.pleine, 200), chemin)

    def fond(self, c):
        for _ in range(12):
            if not c.b.r32(self.S.ETAT):
                return
            c.j("vmu_file_task_update", suite=True, pas=10**7)

    def test_fiche_videe(self):
        """Fichier marqué « en cours » relu avec save_enabled == 0 : la fiche est vidée (8C17F34C), le bloc et la table aussi ;
        une quête ne peut plus rien y prendre. Même chose par l'appel direct (refus du serveur, 8C019198)."""
        S = self.S
        c = self.console(self.pleine)
        c.b.w32(S.ACTIVE, 0)                                 # phase 493 : la marque n'est posée que dans ce cas
        c.j("char_file_force_save", 0, suite=True, pas=3 * 10**7)
        k = self.relire(c.carte()[1], actif=0)
        c.j("char_file_wipe_items_and_bank", suite=True, pas=10**7)
        for x in (k, c):
            self.assertEqual(self.moities(x), ((0, bytes(0x5A0)), (0, bytes(0xD20))))
            self.assertEqual(self.banque(x), ([], 0))
            x.b.poke(S.TAMPON, self.pleine[150][:12] + bytes(8))
            self.assertEqual(x.j("bank_take_item_by_code", S.TAMPON, suite=True).r[0], 0)
            self.assertEqual(self.moities(x), ((0, bytes(0x5A0)), (0, bytes(0xD20))))

    def test_converti_et_refait(self):
        """Fichier de la Ver.2 (60 places) converti : les 60 places, rien d'autre, même si une banque de 200 était en mémoire.
        Bloc abîmé : les 60 places de l'image restent, les 140 autres sont perdues avec le bloc ; nombre juste."""
        S = self.S
        c = self.console(self.pleine[:60])
        c.j("char_file_force_save", 0, suite=True, pas=3 * 10**7)
        ancien = c.carte()[1][:LU + IMAGE].ljust(15 * 512, b"\0")
        plein = self.console(self.pleine)
        plein.j("char_file_force_save", 0, suite=True, pas=3 * 10**7)
        abime = bytearray(plein.carte()[1])
        abime[LU + IMAGE + 0x800] ^= 1
        for nom, f, conv, drapeau in (("converti", ancien, 1, CONVERTI), ("refait", bytes(abime), 0, REFAIT)):
            k = self.console(self.pleine[::-1])
            k.b.w32(built()[2]["_ext296_conv"], conv)
            k.inserer(f)
            self.assertEqual(k.tache(7), [8, 9, 0], nom)
            self.assertEqual(self.banque(k), (self.pleine[:60], 60), nom)
            e = k.b.peek(self.vif, EXT_T)
            self.assertEqual((struct.unpack_from("<I", e, 0xC)[0], any(e[0x14:0xD34])), (drapeau, False), nom)

    def test_fiche_neuve(self):
        """Nouvelle partie après un personnage à la banque pleine : table, partie 2 et bloc vides."""
        c = self.console(self.pleine)
        c.regler(faux={"load_file_alloc": self.S.TAMPON, "syFree_wrap_8C011EC0": 0})
        c.j("char_file_init_new", suite=True, pas=10**7)
        self.assertEqual((self.banque(c), self.moities(c)), (([], 0), ((0, bytes(0x5A0)), (0, bytes(0xD20)))))

    def test_liste_de_retrait(self):
        """TShopGetItemWindow : 200 lignes, valeurs 0 à 199 ; coût mémoire sous 40 Ko, tout rendu à la fermeture de la liste ;
        rouverte après un retrait, 199 lignes."""
        S = self.S
        c = self.console(self.pleine)
        o = S.OBJ
        c.b.poke(o, bytes(0x100))
        c.b.w32(o + 0x28, c.j("get_player_by_id", 0, suite=True).r[0])
        libre = lambda: (c.j("r11.libshinobi.a._syMallocStat", S.TAMPON, S.TAMPON + 4, suite=True), c.b.r32(S.TAMPON))[1]  # noqa: E731
        avant = libre()
        c.j("TShopGetItemWindow_build_list", o, suite=True, pas=10**7)
        l = c.b.r32(o + 0x2C)
        self.assertEqual((struct.unpack("<3h", c.b.peek(l + 0x82, 6)), c.b.r32(o + 0x24)), ((200, 0, 200), 1))
        lignes = struct.unpack("<200I", c.b.peek(c.b.r32(l + 0x30), 800))
        self.assertEqual([c.b.r32(a + 0x18) for a in lignes], list(range(200)))
        self.assertLess(avant - libre(), 40 * 1024)
        c.j("bank_remove_item_amount", 100, 1, suite=True)
        c.j("bank_compact", suite=True)
        c.j("TShopGetItemWindow_build_list", o, suite=True, pas=10**7)
        self.assertEqual(struct.unpack("<3h", c.b.peek(l + 0x82, 6)), (199, 0, 200))

    def test_invariants(self):
        """Toutes les règles de la banque, de la fiche, de la sauvegarde et du sac, sur l'image de la phase."""
        img, seg, _s = built()
        ids = {i for i in self.I.REGLES if i.startswith(("BANQUE-", "FICHE-", "SAUVE-", "SAC-"))}
        self.assertEqual(len(ids), 26)
        self.assertEqual(self.I.verifier(img, seg, ids=ids), {})


if __name__ == "__main__":
    unittest.main()
