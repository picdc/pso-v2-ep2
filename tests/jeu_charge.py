"""Le jeu charge ses vrais fichiers dans le banc (phase 160, lot 7).

Les points d'entrée de la bibliothèque de fichiers (ADXF_*, gdFsChangeDir) deviennent des arrêts : « empile pr ; trapa ;
dépile pr ; rts ». Python sert alors les octets du disque et reprend. Tout le reste est le code du jeu : archives GSL,
PRS, BML, REL, tables de zone. Textures, son et attente d'image sont des talons qui ne font rien.
Les fichiers viennent du disque de l'utilisateur (test_donnees_lecture.disque) ; aucun n'est versionné."""
import struct

import essais as E
from banc import FPSCR, GARDE, ISSUES, REGS, Banc, lib
from invariants import noms
from invariants_sauvegarde import sdk

ARRET = struct.pack("<5H", 0x4F22, 0xC300, 0x4F26, 0x000B, 0x0009)
FICHIERS = 0x8E03F000                                # poignées de fichier : fin de l'arène, 0x20 octets chacune
MUETS = {"loading_wait_frame": 0, "njLoadTexturePvmMemory": 1, "njLoadTexture": 1, "njReleaseTexture": 1, "njReLoadTextureNum": 1, "njWaitVSync": 0,
         "gd_drive_poll_status_flag": 0, "njGarbageTexture": 0, "kmiQueryFinishDMA": 1, "kmiDMAtoTARequest": 1, "vibration_play_pattern": 0, "ADXF_GetStat": 3}
POINTS = ("ADXF_Open", "ADXF_ReadNw32", "ADXF_Seek", "ADXF_Close", "ADXF_GetFsizeSct", "ADXF_GetFsizeByte", "gdFsChangeDir")


class Plante(Exception):
    """Une fonction n'est pas revenue : (issue, adresse)."""


class Jeu:
    """disque : objet qui sait « nom in disque » et disque.lire(nom). banc : déjà réglé ; sinon un banc neuf est créé."""

    def __init__(self, disque, image=None, segments=None, faux=None, banc=None):
        self.disque, self.dir, self.ouverts, self.lus = disque, "", {}, []
        self.b = b = banc or Banc(image, segments)
        if not banc:
            b.materiel_factice()
            b.poke(0x8E000000, bytes(0x40000))
        self.points = {}
        for n in POINTS:
            b.poke(sdk(n), ARRET)
            self.points[sdk(n) + 2] = n
        self.faux = dict.fromkeys(E.BIOS, 0) | {self.adresse(n): v for n, v in (MUETS | (faux or {})).items()}
        b.stubs(self.faux)
        self.pas = 0

    @staticmethod
    def adresse(n):
        return n if isinstance(n, int) else noms().get(n) or sdk(n)

    # ---- fichiers ----
    def chercher(self, nom):
        for c in (f"{self.dir}/{nom}" if self.dir else nom, nom):
            if c in self.disque:
                return c

    def servir(self, n, r):
        if n == "gdFsChangeDir":
            d = self.texte(r[4]).upper()
            self.dir = "" if d in ("..", "PSO", "/", "\\PSO") else d
            return 0
        if n == "ADXF_Open":
            c = self.chercher(self.texte(r[4]).upper())
            self.lus.append((self.texte(r[4]), bool(c)))
            if not c:
                return 0
            h = next(a for a in range(FICHIERS, 0x8E040000, 0x20) if a not in self.ouverts)
            self.ouverts[h] = [c, 0]
            return h
        f = self.ouverts.get(r[4])
        if not f and not r[4]:
            return 0                                 # la bibliothèque accepte une poignée nulle (zone 12 d'origine)
        if not f:
            raise Plante(f"{n} sur une poignée fausse", r[4])
        d = self.disque.lire(f[0])
        if n == "ADXF_ReadNw32":
            x = d[f[1] * 0x800:(f[1] + r[5]) * 0x800]
            self.ecrire(r[6], x)
            f[1] += r[5]
            return r[5]
        if n == "ADXF_Seek":
            f[1] = r[5] + (f[1] if r[6] == 1 else len(d) + 0x7FF >> 11 if r[6] == 2 else 0)
            return f[1]
        if n == "ADXF_Close":
            del self.ouverts[r[4]]
            return 0
        return len(d) + 0x7FF >> 11 if n == "ADXF_GetFsizeSct" else len(d)

    def texte(self, a):
        return self.b.peek(a, 64).split(b"\0")[0].decode("latin1")

    def ecrire(self, a, d):
        self.b.poke(a, d)

    # ---- appels ----
    def __call__(self, fn, *args, fargs=(), pas=2 * 10**8, r15=E.SP):
        """Appelle fn sur l'état présent ; rend r0. Plante si elle ne revient pas ou perd un registre."""
        g, so, c = REGS(), lib(), self.b.c
        g[8:15] = GARDE
        for i, v in enumerate(args[:4]):
            g[4 + i] = v & 0xFFFFFFFF
        if len(args) > 4:
            self.b.w32(r15, *args[4:])
        for i, v in enumerate(fargs):
            g[20 + i] = v
        g[15], g[32] = r15, FPSCR
        pc, chained = self.adresse(fn), 0
        while True:
            so.sh4_run(c, pc, g, pas, 1)
            self.pas += g[35]
            if ISSUES[g[33]] == "trap" and g[34] in self.points:
                g[0] = self.servir(self.points[g[34]], list(g[:16])) & 0xFFFFFFFF
                pc = g[34] + 2
                continue
            break
        if g[33]:
            raise Plante(ISSUES[g[33]], g[34], [g[i] for i in range(16)])
        if [i for i in range(8, 15) if g[i] != GARDE[i - 8]] or g[15] != r15:
            raise Plante("registres perdus", pc)
        self.f0, self.suivis = g[16], g[36]          # suivis : total depuis la création (Banc.suivre)
        return g[0]

    def r32(self, a, n=1):
        v = struct.unpack(f"<{n}I", self.b.peek(a, 4 * n))
        return v if n > 1 else v[0]
