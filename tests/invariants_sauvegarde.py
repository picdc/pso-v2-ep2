"""Invariants de la sauvegarde et de la progression (phase 160, lot 4).

Les vraies fonctions du jeu tournent ; seule la carte mémoire est fausse. Les pilotes buLoadFile et buSaveFile sont
remplacés par deux petites routines SH-4 qui copient un fichier en mémoire (CARTE) : le jeu enchaîne donc lui-même
lecture, contrôle, chiffrement et écriture. buIsReady, buStat et buIsExistFile rendent une valeur choisie."""
import collections
import functools
import random
import struct

import essais as E
from banc import ARENA, Banc, ecrits
from invariants import DRAPEAUX, OBJ, TAMPON, Appel, noms, regle

PART1P, PART2P, GCP, IMAGEP, HEAPP = 0x8C4EC4E0, 0x8C4EC4E4, 0x8C4EC4E8, 0x8C4EC4EC, 0x8C4EC4F4
CHIFFRE, ETAT, CLE, CLE2 = 0x8C4EC4F8, 0x8C4EC5EC, 0x8C4EC5F8, 0x8C4EC5FC
VMUP, GC_VMUP, ACTIVE, GC_VALIDE = 0x8C4EC610, 0x8C4EC614, 0x8C4EC61C, 0x8C4EC620
BANQUE, BANQUE_N, BANQUE_M = 0x8C4EB680, 0x8C4EBC20, 0x8C4EBC24
CLES = 0x8C345F78                                    # signatures S1, S2, N1, N2 en +2, +4, +0x14, +0x16 ; valeurs en +0xC, +0x10, +0x18, +0x1C
SUITE, DIFF, PORTAILS, EPREUVE, COMBAT, ERREUR = 0x8C42D600, 0x8C480EC0, 0x8C4F3660, 0x8C527F40, 0x8C42D95C, 0x8C42C810
ETAGE_CARTE = 0x8C45C904                             # current_floor
ESSAIS_REFUSES = 0x8C4EC63C                          # vmu_save_check_counter
HORS_LIGNE, EN_LIGNE = 0xF, 0x10
CHARGEE, OCCUPE = 0x8C4EC618, 0x8C4EC64C              # char_files_loaded_flag, vmu_lcd_busy_drive
MENU, INVITE, GC_DISQUE = 0x8C4EC634, 0x8C4EC638, 0x8C4EC5F4     # save_prompt_menu, vmu_save_check_flags, guild_card_file_drive
P1, P2, T, GC_T = 0x41C, 0x12D8, 0x16FC, 0x3314      # tailles : parties 1 et 2, fiche complète, fichier Guild Card
MAGIE = 0xA205B064                                   # char_file_init_new, part2 + 8
CARTE = ARENA + 0x10000                              # +0 disque, +4 nom, +8 blocs, +C écritures ; fichier en +0x10
FICHIER, MAXI = CARTE + 0x10, 0x8000
LU = 0x280                                           # en-tête VMS : les données suivent

# ---- format du fichier (phase 296) : lu dans l'image testée ----------------------------------------------------
NOM_SYS, BLOCS, BLOCS_MOT = 0x8C325298, 0x8C4EC608, 0x8C17E568    # vmu_name_sys ; char_file_vmu_blocks ; mov #n,r4 de char_files_init
EXT_T, EXT_MARQUE = 0xE84, b"P25S"                   # bloc d'extension de PSO_V25__SYS, après l'image


class Format(collections.namedtuple("Format", "nom blocs ext")):
    """nom du fichier, blocs réservés, bloc d'extension après l'image (PSO_V25__SYS, phase 296)."""


ANCIEN = Format("PSO______SYS", 15, False)


def format_de(j):
    """Format écrit par l'image de j (Appel ou Banc) : nom de la chaîne 8C325298, blocs posés par char_files_init."""
    b = getattr(j, "b", j)
    nom = b.peek(NOM_SYS, 12).decode("latin-1")
    blocs = b.r32(BLOCS_MOT) >> 16 & 0xFF if b.r32(BLOCS_MOT) >> 24 == 0xE4 else ANCIEN.blocs
    return Format(nom, blocs, nom == "PSO_V25__SYS")


DETOUR, BANQUE_VIDER = 0x402BD001, 0x8C15B5E4         # premier mot d'un détour ; bank_clear
Table = collections.namedtuple("Table", "a places")   # table de travail de la banque
_tables = {}


def banque_de(j):
    """Table de la banque de l'image de j : 60 places en 8C4EB680, ou 200 dans l'extension (phase 297). L'adresse est
    mesurée : où bank_deposit_item pose un objet dans une banque vide."""
    b = getattr(j, "b", j)
    if b.r32(BANQUE_VIDER) != DETOUR:
        return Table(BANQUE, 60)
    cle = b.r32(BANQUE_VIDER + 8), b.r32(b.r32(BANQUE_VIDER + 8))
    if cle not in _tables:
        k, marque = j.neuve(), 0x1297BEEF
        k.b.poke(TAMPON, struct.pack("<12sII", b"\0\1", marque, 0))
        k("bank_clear", suite=True)
        x = k("bank_deposit_item", TAMPON, 1, suite=True)
        v = ecrits(x)
        a = next(a for a in sorted(v) if a < ARENA and k.b.r32(a & ~3) == marque) & ~3
        _tables[cle] = Table(a - 12, 200)
    return _tables[cle]


def presents(octets):
    """Places prises d'un morceau de table : u16 de présence en +0x16 non nul."""
    return sum(octets[k + 0x16:k + 0x18] != b"\0\0" for k in range(0, len(octets), 0x18))


def vu(f, octets):
    """Ce qui doit être égal à l'original : tout le fichier ; pour PSO_V25__SYS, l'image chiffrée seule (l'en-tête VMU
    porte d'autres commentaires et une autre taille, le bloc d'extension suit l'image : voir ext_faute)."""
    return octets[LU:LU + T] if f.ext and isinstance(octets, (bytes, bytearray)) else octets


def ext_faute(f, octets):
    """PSO_V25__SYS : marque, version, taille et CRC du bloc d'extension écrit ; None s'il est bon (ou pas de bloc)."""
    import zlib
    if not f.ext:
        return None
    e = bytearray(octets[LU + T:LU + T + EXT_T])
    if len(e) != EXT_T or e[:4] != EXT_MARQUE or struct.unpack_from("<HH", e, 4) != (1, EXT_T):
        return f"bloc d'extension absent ou faux : {bytes(e[:8]).hex()}"
    crc, = struct.unpack_from("<I", e, 8)
    e[8:12] = bytes(4)
    return None if zlib.crc32(e) == crc else f"CRC du bloc d'extension faux ({crc:08X})"


def _hw(*a):
    return struct.pack(f"<{len(a)}H", *a)


# Copie : r1 = fichier, r6 = tampon du jeu, r7 = blocs de 512 octets (0 : tout le fichier, comme buLoadFile_wrap)
LIRE = _hw(0x2778, 0x8B01, 0xD106, 0x6712,           # tst r7,r7 ; bf +1 ; r1 = &blocs ; r7 = blocs
           0xD106, 0x4718, 0x4701,                   # r1 = fichier ; r7 = blocs x 128 mots
           0x6016, 0x2602, 0x4710, 0x8FFB, 0x7604,   # boucle : *r6 = *r1++ ; r6 += 4
           0x000B, 0xE000, 0x0009, 0x0009) + struct.pack("<II", CARTE + 8, FICHIER)
ECRIRE = _hw(0xD108, 0x2142, 0x1151, 0x1172,         # r1 = carte ; note disque, nom, blocs
             0x5013, 0x7001, 0x1103, 0x7110,         # écritures += 1 ; r1 = fichier
             0x4718, 0x4701,
             0x6066, 0x2102, 0x4710, 0x8FFB, 0x7104,
             0x000B, 0xE000, 0x0009) + struct.pack("<I", CARTE)


@functools.lru_cache(None)
def sdk(nom):
    return next(a for n, a in noms().items() if n == nom or n.endswith("._" + nom))


class Console:
    """Une console avec sa carte : branche les faux pilotes sur j."""

    def __init__(self, j, prete=1, existe=0, occupee=0, blocs=None):
        self.j, self.b = j, j.b
        self.b.poke(sdk("buLoadFile"), LIRE)
        self.b.poke(sdk("buSaveFile"), ECRIRE)
        self.regler(prete, existe, occupee)
        self.b.w32(CARTE, 0, 0, 0, 0)
        self.format = format_de(j)
        blocs = blocs or self.format.blocs
        if self.b.r32(BLOCS) != blocs:               # le vidage a le tampon de 15 blocs : celui de char_files_init
            avant = self.b.peek(self.p(VMUP), self.b.r32(BLOCS) * 512)
            self.b.w32(BLOCS, blocs)
            self.j("char_file_vmu_buffer_free", suite=True)
            self.j("char_file_vmu_buffer_alloc", suite=True)
            self.b.poke(self.p(VMUP), avant[:blocs * 512])          # même contenu de départ que l'original

    def regler(self, prete=1, existe=0, occupee=0, faux=None):
        self.b.stubs(dict.fromkeys(E.BIOS, 0) | {sdk("buIsReady"): prete, sdk("buStat"): occupee,
                     sdk("buIsExistFile"): existe, sdk("njWaitVSync"): 0} | {noms()[n]: 0 for n in (
                         "draw_network_wait_indicator", "vibration_play_pattern", "TObject_render_nodes",
                         "send_logout_if_connected")} | {noms()[n]: v for n, v in (faux or {}).items()})

    def cles(self, n1=None, n2=None, s1=None, s2=None):
        """Pose les numéros de série de la mémoire flash ; None : absent."""
        for v, nom, sig, val in ((s1, b"1S", 2, 0xC), (s2, b"2S", 4, 0x10), (n1, b"1N", 0x14, 0x18), (n2, b"2N", 0x16, 0x1C)):
            self.b.poke(CLES + sig, nom if v is not None else bytes(2))
            self.b.w32(CLES + val, v or 0)

    def p(self, a):
        return self.b.r32(a)

    def fiche(self):
        return self.b.peek(self.p(PART1P), P1), self.b.peek(self.p(PART2P), P2)

    def poser(self, p1, p2):
        self.b.poke(self.p(PART1P), p1), self.b.poke(self.p(PART2P), p2)

    def tache(self, etat):
        """vmu_file_task_update jusqu'au repos ; rend la suite des états."""
        self.b.w32(ETAT, etat)
        out = []
        for _ in range(10):
            x = self.j("vmu_file_task_update", suite=True, pas=10**7)
            out.append(self.b.r32(ETAT))
            if not out[-1] or x.issue != "retour":
                break
        return out

    def carte(self):
        """(disque, nom, blocs, écritures), contenu."""
        d, nom, blocs, n = struct.unpack("<4I", self.b.peek(CARTE, 16))
        nom = self.b.peek(nom, 12).split(b"\0")[0].decode() if nom else ""
        return (d, nom, blocs, n), self.b.peek(FICHIER, min(blocs * 512, MAXI))

    def inserer(self, fichier):
        self.b.poke(FICHIER, fichier)
        self.b.w32(CARTE, 0, 0, len(fichier) // 512, 0)


@functools.lru_cache(None)
def vraie_fiche():
    """Fiche du vidage (une vraie partie), avec une banque et des drapeaux bien remplis."""
    b = Banc()
    p1, p2 = bytearray(b.peek(b.r32(PART1P), P1)), bytearray(b.peek(b.r32(PART2P), P2))
    rng = random.Random(5)
    p2[0x44:0x244] = rng.randbytes(0x200)
    struct.pack_into("<II", p2, 0x244, 37, 123456)
    p2[0x24C:0x24C + 0x5A0] = rng.randbytes(0x5A0)
    return bytes(p1), bytes(p2)


def fiche_hasard(graine):
    rng = random.Random(graine)
    p2 = bytearray(rng.randbytes(P2))
    struct.pack_into("<I", p2, 0, 0)                 # marques de partie en cours : aucune
    struct.pack_into("<I", p2, 8, MAGIE)
    return rng.randbytes(P1), bytes(p2)


def origine():
    """Console avec l'exécutable d'origine : référence du format."""
    def neuve():
        b = E.regler(Banc())
        E.preparer(b, 0)
        return b
    return Appel(neuve(), (), neuve)


# ---- partie coupée (phase 493, doc 639) ------------------------------------------------------------------------
GARDE = 0x8C0280A8, 0x00098BE8                       # player_save_to_char_data garde tout le sac : signe de la correction dans l'image testée
SANS_PERTE = {0x8C0280AA: "090014a00900", 0x8C16BDFE: "1800", 0x8C17F1DC: "fec9", 0x8C17F2BA: "0900", 0x8C180D0A: "fec9", 0x8C180DB0: "0900",
              0x8C181BC4: "fec9", 0x8C181C92: "0900", 0x8C182BC6: "fec9", 0x8C182BF4: "0900", 0x8C1834D0: "fec9"}


VIVANTES = 0x8C0280AA, 0x8C16BDFE                   # les deux qui ne sont pas dans une fonction remplacée par l'extension


def sans_perte(j, chemin="char_file_save_to_vmu"):
    """Adresses des retouches que l'image de j doit suivre pour ce chemin ; vide : règle d'origine. char_file_save_reload_check n'est
    remplacée qu'avec la banque de la phase 297 (toujours là dans l'image du jeu)."""
    b = getattr(j, "b", j)
    if b.r32(GARDE[0]) != GARDE[1]:
        return ()
    return VIVANTES if chemin == "char_file_save_reload_check" and b.r32(noms()[chemin]) != DETOUR else tuple(SANS_PERTE)


def origine_sans_perte(adresses):
    """L'original avec des retouches relevées en jeu après le patch « No item loss » du serveur : référence de la phase 493."""
    def neuve():
        b = origine().b
        for a in adresses:
            b.poke(a, bytes.fromhex(SANS_PERTE[a]))
        return b
    return Appel(neuve(), (), neuve)


def ecrire(j, fiche, cles=(0x1234567, 0x89ABCDE)):
    """Fichier écrit par la tâche de sauvegarde du jeu, et la console."""
    c = Console(j.neuve())
    c.cles(*cles)
    c.poser(*fiche)
    c.suite = c.tache(4)
    return c


@functools.lru_cache(None)
def fichier_origine(nom, cles=(0x1234567, 0x89ABCDE)):
    return ecrire(origine(), fiche_hasard(nom) if isinstance(nom, int) else vraie_fiche(), cles).carte()


# ---- format de la fiche ----------------------------------------------------------------------------------------
@regle("FICHE-1")
def fiche_aller_retour(j):
    """Les octets écrits sont ceux de l'original, donc lisibles par lui et réciproquement."""
    for g in ("vraie", 1, 2):
        for cles in ((0x1234567, 0x89ABCDE), (0x1234567, None), (None, 0x89ABCDE)):
            f = fiche_hasard(g) if isinstance(g, int) else vraie_fiche()
            c = ecrire(j, f, cles)
            qui, octets = c.carte()
            if c.suite != [5, 6, 0] or qui != (0, c.format.nom, c.format.blocs, 1):
                yield f"fiche {g} : états {c.suite}, écriture {qui}"
            if vu(c.format, octets) != vu(c.format, fichier_origine(g, cles)[1]):
                yield f"fiche {g}, clés {cles} : fichier différent de celui de l'original"
            if faute := ext_faute(c.format, octets):
                yield f"fiche {g}, clés {cles} : {faute}"
            k = Console(j.neuve())
            k.cles(*cles)
            k.poser(b"\xEE" * P1, b"\xEE" * P2)
            k.inserer(fichier_origine(g, cles)[1])
            s = k.tache(7)
            p1, p2 = k.fiche()
            langue = k.b.peek(0x8C477C88, 1)         # part1 + 3 : langue de la console, reposée à la lecture
            if s != [8, 9, 0] or p1 != f[0][:3] + langue + f[0][4:] or p2 != f[1]:
                yield f"fiche {g}, clés {cles} : relue différente (états {s})"
            if k.b.peek(DRAPEAUX, 0x200) != p2[0x44:0x244]:
                yield f"fiche {g} : drapeaux de quête non chargés"
            t, (n, m) = banque_de(k.j), struct.unpack("<II", p2[0x244:0x24C])
            if t.places > 60:
                n = presents(p2[0x24C:0x7EC])        # phase 297 : le nombre est recompté à la lecture
            if (k.b.r32(BANQUE_N), k.b.r32(BANQUE_M)) != (n, m) or k.b.peek(t.a, 0x5A0) != p2[0x24C:0x7EC] \
                    or t.places > 60 and any(k.b.peek(t.a + 0x5A0, 140 * 0x18)):
                yield f"fiche {g} : banque non chargée"


@regle("FICHE-2")
def fiche_abimee(j):
    """Un octet abîmé : le fichier est refusé et la fiche en mémoire n'est pas touchée."""
    rng = random.Random(6)
    bon = fichier_origine("vraie")[1]
    c = Console(j.neuve())
    c.cles(0x1234567, 0x89ABCDE)
    temoin = fiche_hasard(9)
    for k in (dict(n1=0x1234567, n2=0x89ABCDE), dict(n2=0x89ABCDE)):             # contrôle positif : intact, il est lu
        c.cles(**k)
        c.poser(*temoin)
        c.inserer(bon)
        c.tache(7)
        if c.fiche()[1] != vraie_fiche()[1] or c.j("char_file_check_integrity", suite=True, pas=10**7).r[0] != 6:
            yield "fichier intact refusé"
    c.cles(0x1234567, 0x89ABCDE)
    for pos in [0, 3, T - 4, T - 1, *(rng.randrange(T) for _ in range(20))]:
        f = bytearray(bon)
        f[LU + pos] ^= 1 << rng.randrange(8)
        c.poser(*temoin)
        c.inserer(bytes(f))
        c.tache(7)
        if c.fiche() != temoin:
            yield f"octet {pos:X} abîmé : fichier accepté"
    c.cles(0x1234568, 0x89ABCDF)                     # carte d'une autre console
    c.poser(*temoin)
    c.inserer(bon)
    c.tache(7)
    if c.fiche() != temoin:
        yield "fichier d'une autre console accepté"


@regle("FICHE-3")
def fiche_neuve(j):
    """Une fiche neuve est vide, se sauve et se relit."""
    def neuve(k):
        c = Console(k.neuve())
        c.regler(faux={"load_file_alloc": TAMPON, "syFree_wrap_8C011EC0": 0})    # symbolchat.dat est sur le disque
        c.poser(b"\xEE" * P1, b"\xEE" * P2)
        return c, c.tache(2)
    c, etats = neuve(j)
    if etats != [4, 5, 6, 0]:
        yield "la tâche de création ne va pas au bout"
    if c.fiche() != neuve(origine())[0].fiche():
        yield "fiche neuve différente de celle de l'original"
    _p1, p2 = c.fiche()
    n, _date, magie = struct.unpack_from("<III", p2, 0)
    if magie != MAGIE or n or struct.unpack_from("<I", p2, 0x14)[0] != 1:
        yield "en-tête de fiche neuve faux"
    if any(p2[0x44:0x244]) or any(p2[0x244:0x24C]):
        yield "drapeaux ou banque non vides"
    c.poser(b"\xEE" * P1, b"\xEE" * P2)
    c.tache(7)
    if c.fiche()[1] != p2:
        yield "fiche neuve relue différente"


@regle("FICHE-4")
def fiche_bornee(j):
    """char_file_clamp_stats : tout revient dans les bornes, et une fiche correcte n'est pas changée."""
    rng = random.Random(7)
    for classe in range(9):
        m = struct.unpack("<7h", j.b.peek(j("class_get_level100_stats", classe).r[0], 14))
        e99 = j("class_get_exp_for_level", classe, 99).r[0]
        for essai in range(12):
            d = bytearray(P1)
            d[0x3A1] = classe
            if essai < 4:                            # correcte
                st = [rng.randrange(v + 1) for v in m] + [rng.randrange(200)]
                niv, xp, mes = rng.randrange(100), rng.randrange(e99 + 1), rng.choice([0, 999999, 5000])
                tech = [rng.randrange(-1, 15) for _ in range(0x13)]
            else:
                st = [rng.choice([-32768, -1, v + 1, 32767, rng.randrange(v + 1)]) for v in (*m, 200)]
                niv = rng.choice([-1, 100, 0x7FFFFFFF, -2**31, 50])
                xp = rng.choice([-1, e99 + 1, 9999999, 10000000, 0x7FFFFFFF, 5])
                mes = rng.choice([-1, 1000000, 0x7FFFFFFF, 12])
                tech = [rng.choice([-1, 0, 14, 15, 127]) for _ in range(0x13)]
            struct.pack_into("<8h", d, 0x34C, *st)
            struct.pack_into("<iii", d, 0x364, niv, xp, mes)
            struct.pack_into("<19b", d, 0x408, *tech)
            j.b.poke(TAMPON, bytes(d))
            j("char_file_clamp_stats", TAMPON)
            g = j.b.peek(TAMPON, P1)
            s2, (n2, x2, m2) = struct.unpack_from("<8h", g, 0x34C), struct.unpack_from("<iii", g, 0x364)
            t2 = struct.unpack_from("<19b", g, 0x408)
            marques = (8 * any(not 0 <= v <= w for v, w in zip(st, (*m, 32767))) | 2 * (not 0 <= niv <= 99)
                       | 4 * (not 0 <= xp < 10000000) | 0x20 * (not 0 <= mes <= 999999))
            if g[7] != marques:                      # triche supposée : la fiche garde la trace de ce qui a été corrigé
                yield f"classe {classe} : marques {g[7]:X}, attendu {marques:X}"
            if essai < 4 and g != d:
                yield f"classe {classe} : fiche correcte changée"
            if not (all(0 <= v <= w for v, w in zip(s2, (*m, 32767))) and 0 <= n2 <= 99 and 0 <= x2 <= e99
                    and 0 <= m2 <= 999999 and max(t2) <= 14):
                yield f"classe {classe} : {s2}, niveau {n2}, exp. {x2}, meseta {m2}"


@regle("FICHE-5")
def fiche_v1(j):
    """Une fiche de la version 1 (0x1550 octets) est convertie : nom, niveau, banque et drapeaux gardés."""
    for g in (1, 2):
        rng = random.Random(g)
        p1, p2 = vraie_fiche()
        v1 = bytearray(0x1550)
        v1[4:4 + P1] = p1
        struct.pack_into("<iii", v1, 4 + 0x364, 40 + g, 100000 * g, 7777)
        anc = rng.randbytes(0x180)                   # drapeaux : trois difficultés en version 1
        struct.pack_into("<IIIIII", v1, 0x420, 0, 0x1111 * g, MAGIE, 50, 0, 9)
        v1[0x420 + 0x44:0x420 + 0x1C4] = anc
        struct.pack_into("<II", v1, 0x5E4, 2, 4242)
        objets = struct.pack("<24B", 3, 0, 0, 0, 0, 2, *([0] * 18)) * 2             # deux piles de Monomate
        v1[0x5EC:0x5EC + 48] = objets
        c = Console(j.neuve())
        cle = 0x7654321
        coder_v1(origine(), v1, cle)
        c.cles(**{f"s{g}": cle})
        c.poser(b"\xEE" * P1, b"\xEE" * P2)
        c.inserer((bytes(LU) + bytes(v1)).ljust(15 * 512, b"\0"))
        c.tache(7)
        q1, q2 = c.fiche()
        if q1[0x370:0x380] != p1[0x370:0x380] or struct.unpack_from("<iii", q1, 0x364) != (40 + g, 100000 * g, 7777):
            yield f"version 1 (S{g}) : nom, niveau, expérience ou meseta perdus"
            continue
        if q2[0x44:0x1C4] != anc or any(q2[0x1C4:0x244]):
            yield f"version 1 (S{g}) : drapeaux perdus, ou Ultimate non vide"
        if struct.unpack_from("<II", q2, 0x244) != (2, 4242) or q2[0x24C:0x24C + 48] != objets:
            yield f"version 1 (S{g}) : banque perdue"
        if not struct.unpack_from("<I", q2, 0)[0] & 2:
            yield f"version 1 (S{g}) : marque de conversion absente"


def coder_v1(j, v1, cle):
    """Chiffre une fiche ou un fichier Guild Card de version 1 sur place, avec les briques du jeu (inverse du décodage).
    La graine est le dernier mot ; la somme porte sur les 0x1550 premiers octets."""
    import zlib
    src, dst, n = ARENA + 0x20000, ARENA + 0x24000, len(v1)
    struct.pack_into("<I", v1, n - 4, 0xCAFE)
    struct.pack_into("<I", v1, 0, 0)
    struct.pack_into("<I", v1, 0, zlib.crc32(v1[:0x1550]))
    j.b.poke(src, bytes(v1))
    j("PSOV2Encryption_init", CHIFFRE, 0xCAFE, suite=True)
    j("PSOV2Encryption_encrypt", CHIFFRE, src, n - 4, suite=True)
    j("PSOV2Encryption_init", CHIFFRE, cle, suite=True)
    j("PSOV2Encryption_decrypt_subtract", CHIFFRE, src, n, suite=True)
    j("PSOV2Encryption_init", CHIFFRE, cle, suite=True)
    j("PSOV2Encryption_build_shuffle_table", CHIFFRE, suite=True)
    j("bytes_permute_blocks_256", CHIFFRE, src, dst, n, suite=True, pas=10**7)
    v1[:] = j.b.peek(dst, n)


@regle("FICHE-6")
def guild_cards(j):
    """Fichier Guild Card : écrit comme l'original, relu identique, refusé si sa partie contrôlée est abîmée."""
    f = bytearray(random.Random(8).randbytes(GC_T))

    def ecrit(k):
        c = Console(k.neuve())
        c.cles(0x1234567, 0x89ABCDE)
        c.b.poke(c.p(GCP), bytes(f))
        c.j("guild_card_file_build_vmu_image_encrypted", suite=True, pas=10**7)
        return c, c.b.peek(c.p(GC_VMUP) + LU, GC_T)
    c, code = ecrit(j)
    if code != ecrit(origine())[1]:
        yield "fichier différent de celui de l'original"
    # champs 0 (somme) et 0x3210 (graine) changent à l'écriture ; le reste doit revenir
    if (g := c.b.peek(c.p(GCP), GC_T))[4:0x3210] + g[0x3214:] != bytes(f[4:0x3210] + f[0x3214:]):
        yield "cartes changées en mémoire par la sauvegarde"
    vide = c.b.peek(c.p(GC_VMUP) + LU, GC_T)
    for pos in (None, 0, 5, 0x800, 0x16FB):
        d = bytearray(vide)
        if pos is not None:
            d[pos] ^= 4
        c.b.poke(c.p(GC_VMUP) + LU, bytes(d))
        c.j("guild_card_file_decode_loaded_image", suite=True, pas=5 * 10**7)
        g = c.b.peek(c.p(GCP), GC_T)
        if pos is None and g[4:0x3210] != f[4:0x3210]:
            yield "relu différent"
        if pos is not None and (any(g[4:0x3204]) or any(g[0x3210:])):
            yield f"octet {pos:X} abîmé : fichier accepté"


# ---- sauvegarde pendant la partie ------------------------------------------------------------------------------
def en_jeu(j, fichier=None, **carte):
    """Partie en ligne, fichier du même personnage sur la carte."""
    c = Console(j.neuve(), **carte)
    c.cles(0x1234567, 0x89ABCDE)
    c.b.w32(SUITE, EN_LIGNE)
    c.poser(*vraie_fiche())
    c.inserer(fichier or fichier_origine("vraie")[1])
    return c


def relire(j, fichier):
    """Fiche lue dans un fichier par l'exécutable d'origine."""
    c = Console(j.neuve())
    c.cles(0x1234567, 0x89ABCDE)
    c.poser(b"\xEE" * P1, b"\xEE" * P2)
    c.inserer(fichier[:c.format.blocs * 512])          # un fichier PSO_V25__SYS : l'original n'en lit que l'image
    c.tache(7)
    return c.fiche()


@regle("SAUVE-1")
def sauve_en_jeu(j):
    """Sauver pendant la partie : un seul fichier écrit, lisible par l'original ; deux sauvegardes de suite égales.
    En ligne, le fichier d'origine porte la marque « partie en cours » et 0 meseta porté (règle contre la copie). Depuis la phase 493,
    ni l'un ni l'autre : les mésètas restent."""
    o, garde = origine(), bool(sans_perte(j))
    for mode in (0, 1):
        c = en_jeu(j)
        x = c.j("char_file_save_to_vmu", mode, suite=True, pas=3 * 10**7)
        qui, f = c.carte()
        if x.r[0] != 6 or qui != (0, c.format.nom, c.format.blocs, 1):
            yield f"mode {mode} : rend {x.r[0]:X}, écriture {qui}"
            continue
        if faute := ext_faute(c.format, f):
            yield f"mode {mode} : {faute}"
        p1, p2 = relire(o, f)
        q1, q2 = c.fiche()
        if p1[:3] + p1[4:] != q1[:3] + q1[4:0x36C] + (q1[0x36C:0x370] if garde else bytes(4)) + q1[0x370:] or p2[0x10:] != q2[0x10:] or p2[0] & 1 == garde:
            yield f"mode {mode} : le fichier n'est pas la fiche en mémoire"
        if p2[0x44:0x7EC] != vraie_fiche()[1][0x44:0x7EC]:
            yield f"mode {mode} : drapeaux ou banque changés par la sauvegarde"
        c.j("char_file_save_to_vmu", mode, suite=True, pas=3 * 10**7)
        r1, r2 = relire(o, c.carte()[1])
        if r1 != p1 or r2[0x10:] != p2[0x10:]:
            yield f"mode {mode} : deux sauvegardes de suite différentes"


@regle("SAUVE-2")
def sauve_refusee(j):
    """Cas où la sauvegarde doit être refusée sans rien écrire : le fichier de la carte reste intact."""
    bon = fichier_origine("vraie")[1]
    p1, p2 = vraie_fiche()
    autre, compteur = bytearray(p2), bytearray(p2)
    struct.pack_into("<I", autre, 4, 1)              # date de création : identifie le personnage
    struct.pack_into("<I", compteur, 0x14, struct.unpack_from("<I", p2, 0x14)[0] - 1)
    abime = bytearray(bon)
    abime[LU + 0x400:LU + 0x500] = bytes(0x100)      # le bloc qui porte date et marque
    cas = {
        None: {},                                    # contrôle positif : sans obstacle, il écrit
        "hors ligne": dict(mots={SUITE: HORS_LIGNE}),
        "carte retirée": dict(prete=0),
        "fichier absent": dict(existe=0xFFFFFFFF),
        "autre personnage": dict(fichier=ecrire(origine(), (p1, bytes(autre))).carte()[1]),
        "compteur de sauvegardes différent": dict(fichier=ecrire(origine(), (p1, bytes(compteur))).carte()[1]),
        "en-tête abîmé": dict(fichier=bytes(abime)),
        "mode combat": dict(octets={COMBAT: b"\1"}),
        "épreuve de rang 2": dict(mots={EPREUVE: OBJ, OBJ + 0x20: 2}),
        "erreur de salon": dict(mots={ERREUR: 1}),
        "tâche en cours": dict(mots={ETAT: 6}),
    }
    for nom, k in cas.items():
        c = en_jeu(j, k.get("fichier"), **{n: k[n] for n in ("prete", "existe") if n in k})
        avant = c.carte()[1]
        for a, v in k.get("mots", {}).items():
            c.b.w32(a, v)
        for a, v in k.get("octets", {}).items():
            c.b.poke(a, v)
        c.j("char_file_save_to_vmu", 0, suite=True, pas=3 * 10**7)
        if (c.carte()[0][3] > 0) != (nom is None) or nom and c.carte()[1] != avant:
            yield f"{nom or 'cas normal'} : écritures {c.carte()[0][3]}"


def rivaux():
    """Fichiers qui ne sont pas la fiche en cours : nom -> contenu."""
    o, (p1, p2) = origine(), vraie_fiche()
    n, = struct.unpack_from("<I", p2, 0x14)

    def avec(a, v):
        d = bytearray(p2)
        struct.pack_into("<I", d, a, v)
        return ecrire(o, (p1, bytes(d))).carte()[1]
    return {"autre personnage": avec(4, 1), "fichier plus récent": avec(0x14, n + 1), "fichier vide": bytes(15 * 512),
            "fichier plus ancien": avec(0x14, n - 1)}


rivaux = functools.lru_cache(None)(rivaux)

# chemin -> (suite, mode combat, valeur rendue si tout va bien, écrit par-dessus un fichier plus ancien)
CHEMINS = {"char_file_save_to_vmu": (EN_LIGNE, 0, 6, False), "char_file_force_save": (HORS_LIGNE, 0, 6, True),
           "char_file_save_reload_check": (EN_LIGNE, 0, None, True), "char_file_save_after_item_drop": (EN_LIGNE, 0, 0, False),
           "char_file_save_inventory_only": (EN_LIGNE, 1, 6, True)}


@regle("SAUVE-3")
def chemins(j):
    """Les cinq chemins de sauvegarde : ils écrivent la fiche en mémoire, marquée « en cours » (sans la marque depuis la phase 493), et n'écrasent jamais
    le fichier d'un autre personnage, un fichier plus récent ou un fichier vide."""
    o = origine()
    n, = struct.unpack_from("<I", vraie_fiche()[1], 0x14)
    for f, (suite, combat, bon, ancien) in CHEMINS.items():
        for nom, k in {"normal": {}, "carte retirée": dict(prete=0), "fichier absent": dict(existe=0xFFFFFFFF),
                       **{r: dict(fichier=x) for r, x in rivaux().items()}}.items():
            c = en_jeu(j, k.get("fichier"), **{a: v for a, v in k.items() if a != "fichier"})
            c.b.w32(SUITE, suite), c.b.poke(COMBAT, bytes([combat]))
            avant = c.carte()[1]
            x = c.j(f, 0, suite=True, pas=3 * 10**7)
            qui, apres = c.carte()
            if nom != "normal" and not (nom == "fichier plus ancien" and ancien):
                if qui[3] or apres != avant:
                    yield f"{f}, {nom} : le fichier a été écrit"
                continue
            attendu = n + 1 if f == "char_file_save_reload_check" else n
            if qui != (0, c.format.nom, c.format.blocs, 1) or x.r[0] != (attendu if bon is None else bon):
                yield f"{f}, {nom} : rend {x.r[0]:X}, écriture {qui}"
                continue
            if faute := ext_faute(c.format, apres):
                yield f"{f}, {nom} : {faute}"
            p2, q2 = relire(o, apres)[1], c.fiche()[1]
            if p2 != q2 or p2[0] & 1 == (sans_perte(j, f) == tuple(SANS_PERTE)) or struct.unpack_from("<I", p2, 0x14)[0] != attendu:
                yield f"{f}, {nom} : fiche écrite, marque ou compteur faux"


@regle("SAUVE-4")
def sauve_hors_ligne(j):
    """Sauvegarde hors ligne entière : image préparée, contrôle de la carte, fiche puis Guild Cards écrites.
    La fiche garde son meseta et n'est plus « en cours ». Un mauvais fichier demande confirmation sans rien écrire ;
    d'origine, au sixième refus de suite le jeu écrit quand même."""
    o = origine()
    cas = {"normal": (None, 0, True), **{n: (f, 0, n == "fichier plus ancien") for n, f in rivaux().items()},
           "autre personnage, 4 refus": (rivaux()["autre personnage"], 4, False),
           "autre personnage, 5 refus": (rivaux()["autre personnage"], 5, True)}
    for nom, (fichier, refus, ecrit) in cas.items():
        c = en_jeu(j, fichier)
        c.regler(faux={n: 0 for n in ("TWindowMessage_set_text", "save_prompt_open_menu", "TWindowBase_set_priority",
                                      "save_prompt_window_close", "TWindowMessage_create_fit_height")}
                 | {n: 0 for n in noms() if n.endswith(("._buGetDiskInfo", "._buGetFileInfo", "._buGetLastError"))})
        c.b.w32(SUITE, HORS_LIGNE)
        c.j("char_file_update_vmu_image", suite=True, pas=10**7)
        c.b.poke(OBJ, bytes(0x40))
        c.b.w32(OBJ + 0x20, CARTE + 0x9000, TAMPON, TAMPON + 0x100, 0, c.format.blocs, 0)
        c.b.w32(ESSAIS_REFUSES, refus)
        pas = []
        for _ in range(14):
            c.j("TAdVmuSaveCheck_run_task", OBJ, suite=True, pas=10**7)
            c.j("vmu_file_task_update", suite=True, pas=10**7)
            pas.append(c.b.r32(OBJ + 0x34))
            if pas[-1] in (9, 0x17):
                break
        qui, f = c.carte()
        if not ecrit:
            if pas[-1] != 0x17 or qui[3] or f != fichier:
                yield f"{nom} : pas de demande de confirmation, ou fichier écrit (étapes {pas})"
            continue
        if pas[-1] != 9 or qui != (0, c.format.nom, c.format.blocs, 1):
            yield f"{nom} : étapes {pas}, écriture {qui}"
            continue
        if faute := ext_faute(c.format, f):
            yield f"{nom} : {faute}"
        p1, p2 = relire(o, f)
        q1, q2 = c.fiche()
        if p1[:3] + p1[4:] != q1[:3] + q1[4:] or p2 != q2 or p2[0] & 3 or p2[0x44:0x244] != c.b.peek(DRAPEAUX, 0x200):
            yield f"{nom} : le fichier n'est pas la fiche en mémoire"
        for _ in range(6):
            c.j("TAdVmuSaveCheck_run_task", OBJ, suite=True, pas=10**7)
            if c.carte()[0][3] == 2:
                break
        (_d, n2, blocs, _n), gc = c.carte()
        if n2 != "PSO______2GC" or blocs * 512 < LU + GC_T or gc[LU:LU + GC_T] != c.b.peek(c.p(GC_VMUP) + LU, GC_T):
            yield f"{nom} : Guild Cards mal écrites ({n2}, {blocs} blocs)"


# ---- pannes et lenteurs de la carte ----------------------------------------------------------------------------
PILOTES = ("buIsReady", "buStat", "buLoadFile", "buSaveFile", "buIsExistFile")
SCENARIO = ARENA + 0x1C000                           # code et suites de réponses des pilotes
OCCUPEE = dict(buStat=(1, 1, 0), buLoadFile=(1, 1, 0), buSaveFile=(1, 0))


class Lente(Console):
    """Console dont chaque pilote répond une suite choisie (la dernière réponse se répète) ; 0 à une lecture ou à une
    écriture : elle se fait vraiment."""

    def jouer_avec(self, **suites):
        b, talons = self.b, dict(self.b._stubs)
        for k, nom in enumerate(PILOTES):
            code, cellule = SCENARIO + 0x100 * k, SCENARIO + 0x100 * k + 0x80
            rep = suites.get(nom) or ((1,) if nom == "buIsReady" else (0,))
            fin = code + 0x40                        # après une réponse 0
            b.poke(code, _hw(0xD109, 0x6212, 0x6323, 0x7301, 0x2132, 0x5311, 0x3236, 0x8B00, 0x6233,   # rang de l'appel
                             0x6023, 0x301C, 0x8408, 0x2008, 0x8B02,                                   # réponse ; 0 ?
                             0xD103, 0x412B, 0x0009, 0x000B, 0x0009, 0x0009) + struct.pack("<2I", cellule, fin))
            b.poke(fin, {"buLoadFile": LIRE, "buSaveFile": ECRIRE}.get(nom, _hw(0x000B, 0xE000)))
            b.w32(cellule, 0, len(rep) - 1)
            b.poke(cellule + 8, bytes(rep))
            b.poke(sdk(nom), _hw(0xD001, 0x402B, 0x0009, 0x0009) + struct.pack("<I", code))
            talons.pop(sdk(nom), None)
        b.stubs(talons)

    def appels(self, nom):
        return self.b.r32(SCENARIO + 0x100 * PILOTES.index(nom) + 0x80)

    def libre(self):
        """Mémoire libre du jeu (syMallocStat) : total et plus grand bloc."""
        self.j("r11.libshinobi.a._syMallocStat", TAMPON, TAMPON + 4, suite=True)
        return self.b.peek(TAMPON, 8)


def v1_de(p2, autre=False):
    """Fiche de version 1 du même personnage et du même compteur que p2."""
    p1, _ = vraie_fiche()
    v1 = bytearray(0x1550)
    v1[4:4 + P1] = p1
    v1[0x420:0x420 + 0x18] = p2[:0x18]
    if autre:
        struct.pack_into("<I", v1, 0x424, 1)
    coder_v1(origine(), v1, 0x7654321)
    return (bytes(LU) + bytes(v1)).ljust(15 * 512, b"\0")


@functools.lru_cache(None)
def cartes_anciennes():
    """Fichiers que la console doit encore reconnaître : nom -> (clés de la console, contenu)."""
    p1, p2 = vraie_fiche()
    plus = bytearray(p2)
    struct.pack_into("<I", plus, 0x14, struct.unpack_from("<I", p2, 0x14)[0] + 1)
    cle, autre = 0x1234567, 0x89ABCDE                # N1, N2
    n1 = {"même": (p1, p2), "compteur différent": (p1, bytes(plus))}
    out = {f"clé N1, {n}": (dict(n1=cle, n2=autre), ecrire(origine(), f, (cle, None)).carte()[1]) for n, f in n1.items()}
    out["console sans N2"] = dict(n1=cle), ecrire(origine(), (p1, p2), (cle, None)).carte()[1]
    for s in ("s1", "s2"):
        k = dict(n1=cle, n2=autre, s1=0x5555555, s2=0x6666666) | {s: 0x7654321}
        for n, f in (("même", v1_de(p2)), ("compteur différent", v1_de(bytes(plus))), ("autre personnage", v1_de(p2, True))):
            out[f"version 1, clé {s.upper()}, {n}"] = k, f
    return out


# chemins et leur premier argument
SAUVER = [("char_file_save_to_vmu", 0), ("char_file_save_to_vmu", 1), ("char_file_force_save", 0), ("char_file_save_reload_check", 0),
          ("char_file_save_after_item_drop", 0), ("char_file_save_inventory_only", 0)]
UN_ESSAI = "char_file_save_reload_check", "char_file_save_after_item_drop"
BRUITS = "send_logout_if_connected", "vibration_play_pattern"


def sauver(j, chemin, arg, suites=None, cles=None, fichier=None, mots=None):
    """Une sauvegarde complète, tâche de fond comprise ; rend ce que le joueur et le serveur en voient."""
    c = Lente(j.neuve())
    c.cles(**(cles or dict(n1=0x1234567, n2=0x89ABCDE)))
    suite, combat, *_ = CHEMINS[chemin]
    c.b.w32(SUITE, suite), c.b.poke(COMBAT, bytes([combat]))
    c.poser(*vraie_fiche())
    c.inserer(fichier or fichier_origine("vraie")[1])
    c.jouer_avec(**(suites or {}))
    fiche = c.p(PART1P), c.p(PART2P)
    for a, v in (mots or {}).items():
        c.b.w32(a, v)
    libre, avant = c.libre(), c.carte()[1]
    x = c.j(chemin, arg, suite=True, pas=10**7)
    controles = c.appels("buIsReady")
    if x.issue != "retour":
        return dict(issue=x.issue), controles
    bruits = [sum(y[0] == a for y in x.journal) for a in (*(noms()[n] for n in BRUITS), sdk("njWaitVSync"))]
    for _ in range(12):                              # la tâche de fond finit l'écriture
        if not c.b.r32(ETAT):
            break
        c.j("vmu_file_task_update", suite=True, pas=10**7)
    qui, apres = c.carte()
    return dict(rendu=x.r[0], bruits=bruits, ecritures=qui[3], fichier="intact" if apres == avant else apres, tache=c.b.r32(ETAT),
                memoire=c.libre() == libre, fiche=(c.b.peek(fiche[0], P1), c.b.peek(fiche[1], P2))), controles


@functools.lru_cache(None)
def sauver_origine(garde, *cas):
    return sauver(origine_sans_perte(garde) if garde else origine(), *[dict(x) if isinstance(x, tuple) else x for x in cas])


def comme_origine(j, quoi, *cas):
    """Même résultat que l'original, et toute la mémoire rendue. Phase 493 : que l'original retouché, sac et mésètas non sauvés (ACTIVE à 0) :
    seules les deux retouches vivantes comptent, le fichier reste celui d'origine."""
    garde = sans_perte(j, cas[0])
    if garde and any(isinstance(x, dict) and x.get(ACTIVE) == 0 for x in cas):
        garde = VIVANTES
    ref, _n = sauver_origine(garde, *[tuple(sorted(x.items())) if isinstance(x, dict) else x for x in cas])
    r, _n = sauver(j, *cas)
    f = format_de(j)
    faux = [k for k in ref if vu(f, r.get(k)) != vu(f, ref[k])]
    if isinstance(r.get("fichier"), bytes) and (faute := ext_faute(f, r["fichier"])):
        yield f"{quoi} : {faute}"
    if faux:
        yield f"{quoi} : différent de l'original ({', '.join(faux)})"
    if not r.get("memoire"):
        yield f"{quoi} : mémoire non rendue"


@regle("SAUVE-5")
def carte_lente(j):
    """Carte occupée puis prête : la sauvegarde attend et réussit comme si de rien n'était. Carte retirée au n-ième
    contrôle, pour chaque n : le jeu rend la main et la mémoire, et le fichier est intact ou entièrement écrit."""
    for chemin, arg in SAUVER:
        ref, controles = sauver_origine(sans_perte(j, chemin), chemin, arg, tuple(sorted(OCCUPEE.items())))
        # d'origine, deux chemins n'essaient l'écriture qu'une fois : carte occupée à ce moment, rien n'est écrit
        if ref["ecritures"] != (chemin not in UN_ESSAI):
            yield f"{chemin}({arg}) : la référence fait {ref['ecritures']} écriture"
        yield from comme_origine(j, f"{chemin}({arg}), carte occupée", chemin, arg, OCCUPEE)
        for n in range(controles):
            yield from comme_origine(j, f"{chemin}({arg}), carte retirée au contrôle {n}", chemin, arg,
                                     OCCUPEE | dict(buIsReady=(1,) * n + (0,)))


@regle("SAUVE-6")
def carte_ancienne(j):
    """Fichier du même personnage écrit avec une autre clé de la console, ou par la version 1 : reconnu par chaque chemin,
    compteur de sauvegardes contrôlé ; un autre personnage est toujours refusé."""
    for nom, (cles, fichier) in cartes_anciennes().items():
        for chemin, arg in SAUVER:
            yield from comme_origine(j, f"{chemin}({arg}), {nom}", chemin, arg, None, cles, fichier)


@regle("SAUVE-7")
def sauve_etats(j):
    """Sauvegarde coupée (personnage téléchargé), erreur de salon, zone 15, fiche absente : même réponse que l'original."""
    for nom, mots in {"inventaire non sauvé": {ACTIVE: 0}, "erreur de salon": {ERREUR: 1}, "sans partie 1": {PART1P: 0},
                      "sans partie 2": {PART2P: 0}, "sans image": {IMAGEP: 0}, "zone 15": {ETAGE_CARTE: 15}}.items():
        for chemin, arg in SAUVER:
            if nom.startswith("sans ") and chemin == "char_file_force_save":
                continue                             # d'origine, ne teste que l'absence des trois à la fois
            yield from comme_origine(j, f"{chemin}({arg}), {nom}", chemin, arg, None, None, None, mots)


# Étapes de la sauvegarde hors ligne : (étape, fonctions remplacées, étape suivante)
BON, ATTEND, PANNE = 0, 0xFFFFFFFF, 0xFFFFFF00
INFO, FICH, VIDE, EFFACE, ERR = ("r11.libshinobi.a._" + n for n in (
    "buGetDiskInfo", "buGetFileInfo", "buGetDiskFree", "buDeleteFile", "buGetLastError"))
CHERCHE, CHOIX, ECRIT = "vmu_find_drive_with_file", "TWindowMenu_get_selected_value", "vmu_save_file_8C01024C"
ETAPES = [(1, {INFO: BON}, 2), (1, {INFO: ATTEND}, 1), (1, {INFO: 0xFFFFFF01}, 20), (1, {INFO: 0xFFFFFF03}, 20),
          (2, {FICH: BON}, 4), (2, {FICH: ATTEND}, 2), (2, {FICH: 0xFFFFFF05}, 22), (2, {FICH: PANNE}, 0),
          (3, {VIDE: "n-1"}, 21), (3, {VIDE: "n"}, 6), (9, {FICH: BON}, 17), (9, {FICH: ATTEND}, 9), (9, {FICH: PANNE}, 10),
          (10, {FICH: BON}, 15), (10, {FICH: ATTEND}, 10), (10, {FICH: PANNE}, 11),
          *((11, {CHERCHE: n}, 9) for n in range(8)), (11, {CHERCHE: 0xFFFFFFFE}, 11), (11, {CHERCHE: 8}, 12), (11, {CHERCHE: ATTEND}, 12),
          *((12, {CHERCHE: n}, 10) for n in range(8)), (12, {CHERCHE: 0xFFFFFFFE}, 12), (12, {CHERCHE: 8}, 14), (12, {CHERCHE: ATTEND}, 14),
          (14, {VIDE: "n-1"}, 21), (14, {VIDE: "n"}, 17), (15, {EFFACE: BON}, 16), (15, {EFFACE: ATTEND}, 15),
          (17, {ECRIT: BON}, 18), (17, {ECRIT: ATTEND}, 17), (8, {ERR: PANNE}, 24), (8, {ERR: BON}, 9), (19, {ERR: PANNE}, 24),
          (19, {ERR: BON}, 25), *((e, {CHOIX: 0}, 0) for e in range(20, 25)), *((e, {CHOIX: 1}, 25) for e in range(20, 25)), (25, {}, 25)]


def etapes_pour(n):
    """ETAPES pour un fichier de n blocs : place libre n - 1 (manque) ou n (assez)."""
    return [(e, {k: n - 1 if v == "n-1" else n if v == "n" else v for k, v in f.items()}, s) for e, f, s in ETAPES]


# étape -> étape suivante quand la carte répond 0, 1 (occupée), -1
CARTE_DIT = {0: (1, 0, 0), 4: (5, 4, 4), 8: (9, 8, 8), 13: (17, 13, 13), 16: (17, 20, 16), 19: (25, 19, 19)}
MUETTES = ("TWindowMessage_set_text", "save_prompt_open_menu", "save_prompt_close_menu", "save_prompt_window_close", "TWindowBase_set_priority",
           "TWindowMessage_create_fit_height", "TScreenFadeOut_ctor", "vmu_lcd_set_busy_drive", ECRIT)


ARITES = {noms()[n]: k for n, k in ((MUETTES[0], 3), ("save_prompt_open_menu", 0), ("save_prompt_close_menu", 0),
                                    ("save_prompt_window_close", 0), ("vibration_play_pattern", 1), (CHOIX, 1), (ECRIT, 4),
                                    ("vmu_lcd_set_busy_drive", 1), ("TWindowBase_set_priority", 1), (INFO, 1), (VIDE, 1), (ERR, 1), (CHERCHE, 1))}


def une_etape(j, etape, faux, occupee=0, tache=0, menu=2, lecture=0, cles=None, fichier=None, blocs=None):
    """Une image de TAdVmuSaveCheck à une étape donnée : tout ce qu'elle laisse derrière elle. blocs : ceux de l'image
    testée, posés aussi pour l'original (son code lit le nombre de blocs dans l'objet et dans char_file_vmu_blocks)."""
    c = Console(j.neuve(), blocs=blocs)
    c.cles(**(cles or dict(n1=0x1234567, n2=0x89ABCDE)))
    c.poser(*vraie_fiche())
    c.inserer(fichier or fichier_origine("vraie")[1])
    c.b.poke(OBJ, bytes(0x40))
    n = c.b.r32(BLOCS)
    c.b.w32(OBJ + 0x20, c.p(VMUP), TAMPON, TAMPON + 0x100, 3, n, etape)
    c.b.poke(c.p(VMUP), c.b.peek(FICHIER, n * 512))
    c.b.poke(TAMPON + 0x200, struct.pack("<H", menu) * 0x41)
    c.b.w32(MENU, TAMPON + 0x200), c.b.w32(INVITE, 0xFF), c.b.w32(ETAT, tache), c.b.w32(ESSAIS_REFUSES, 0)
    c.regler(1, 0, occupee, dict.fromkeys(MUETTES, 0) | {"r11.libshinobi.a._buGetFileInfo": 0} | faux)
    if lecture:
        c.b.stubs(c.b._stubs | {sdk("buLoadFile"): lecture})
    libre = Lente.libre(c)
    x = c.j("TAdVmuSaveCheck_run_task", OBJ, suite=True, pas=10**7)
    # arguments du journal : r4 à r7, seuls ceux que la fonction prend comptent
    appels = [(y[0], *y[1:1 + ARITES.get(y[0], 2)]) for y in x.journal if y[0] not in E.BIOS]
    return dict(issue=x.issue, etape=c.b.r32(OBJ + 0x34), objet=c.b.peek(OBJ, 0x40), appels=appels, tache=c.b.r32(ETAT),
                invite=c.b.r32(INVITE), refus=c.b.r32(ESSAIS_REFUSES), cartes=c.b.peek(c.p(GC_VMUP), 30 * 512),
                guilde=(c.b.r32(GC_DISQUE), c.b.peek(c.p(GCP), GC_T)), memoire=Lente.libre(c) == libre)


@regle("SAUVE-8")
def etapes(j):
    """Sauvegarde hors ligne, étape par étape : à chaque réponse de la carte, la bonne étape suivante, et le même message,
    le même disque et la même image des Guild Cards que l'original."""
    n = format_de(j).blocs
    cas = [(e, f, {}, s) for e, f, s in etapes_pour(n)]
    cas += [(e, {ERR: BON}, dict(occupee=o), s) for e, l in CARTE_DIT.items() for o, s in zip((0, 1, ATTEND), l)]
    cas += [(7, {}, dict(tache=0), 8), (7, {}, dict(tache=6), 7), (18, {}, dict(tache=0), 19), (18, {}, dict(tache=12), 18),
            (2, {FICH: BON}, dict(lecture=1), 0), *((e, {CHOIX: 0}, dict(menu=1), e) for e in range(20, 25))]
    cas += [(5, {}, dict(cles=k, fichier=f), 23 if "autre" in n else 6) for n, (k, f) in cartes_anciennes().items()
            if "compteur" not in n]
    for e, faux, plus, suite in cas:
        r, ref = une_etape(j, e, faux, **plus), une_etape(origine(), e, faux, blocs=n, **plus)
        if r["etape"] != suite:
            yield f"étape {e}, {faux or plus.keys()} : va à {r['etape']} au lieu de {suite}"
        if d := [k for k in r if r[k] != ref[k]]:
            yield f"étape {e}, {faux or plus.keys()} : différent de l'original ({', '.join(d)})"
        if e == 5 and not r["memoire"]:
            yield f"étape 5, {plus['cles']} : mémoire non rendue"


@regle("FICHE-7")
def guild_cards_anciennes(j):
    """Fichier Guild Card écrit avec la clé N1 ou par la version 1 : accepté ; avec une clé inconnue : fichier neuf."""
    f = random.Random(8).randbytes(GC_T)
    o = Console(origine())
    cle = 0x7654321
    o.cles(cle, None)
    o.b.poke(o.p(GCP), f)
    o.j("guild_card_file_build_vmu_image_encrypted", suite=True, pas=10**7)
    v2 = o.b.peek(o.p(GC_VMUP) + LU, GC_T)
    v1 = bytearray(f[:0x3214])
    k = origine()
    coder_v1(k, v1, cle)
    if k.fautes:
        raise ValueError(k.fautes[0])
    v1 = bytes(v1).ljust(GC_T, b"\0")
    for quoi, fichier, cles, accepte in (
            ("clé N1", v2, dict(n1=cle, n2=5), True), ("clé N2", v2, dict(n1=5, n2=cle), True), ("clé inconnue", v2, dict(n1=5, n2=6), False),
            ("version 1, clé S1", v1, dict(n1=5, n2=6, s1=cle, s2=7), True), ("version 1, clé S2", v1, dict(n1=5, n2=6, s1=7, s2=cle), True),
            ("version 1, clé inconnue", v1, dict(n1=5, n2=6, s1=7, s2=8), False)):
        res = []
        for k in (j, origine()):
            c = Console(k.neuve())
            c.cles(**cles)
            c.b.w32(GC_VALIDE, 7)
            c.b.poke(c.p(GC_VMUP) + LU, fichier)
            libre = Lente.libre(c)
            c.j("guild_card_file_decode_loaded_image", suite=True, pas=5 * 10**7)
            res.append((c.b.peek(c.p(GCP), GC_T), c.b.r32(GC_VALIDE)))
            if Lente.libre(c) != libre:
                yield f"{quoi} : mémoire non rendue"
        if any(res[0][0][4:0x3204]) != accepte or accepte and res[0][0][4:0x3210] != f[4:0x3210]:
            yield f"{quoi} : {'refusé' if accepte else 'accepté'}"
        if res[0] != res[1]:
            yield f"{quoi} : différent de l'original"


# L'état 2 crée un personnage neuf : voir FICHE-3
TACHE = {0: (0, 0), 1: (1, 1), 3: (4, 4), 4: (5, 5), 5: (6, 5), 6: (0, 6), 7: (8, 7), 8: (9, 8), 9: (0, 0), 10: (6, 10),
         11: (0, 11), 12: (0, 12), 13: (14, 13), 14: (0, 0), 15: (15, 15)}                     # carte prête, carte occupée


@regle("SAUVE-9")
def tache_de_fond(j):
    """Tâche de fond de la carte : de chaque état, la bonne suite, carte prête ou occupée ; mêmes fiches, cartes et image
    que l'original."""
    for etat, suites in TACHE.items():
        for occupee, suite in enumerate(suites):
            res = []
            for k in (j, origine()):
                c = Console(k.neuve())
                c.cles(0x1234567, 0x89ABCDE)
                c.poser(*vraie_fiche())
                c.inserer(fichier_origine(3)[1])
                c.b.poke(c.p(VMUP), c.b.peek(FICHIER, 15 * 512))
                f = format_de(j)
                c.jouer_avec = Lente.jouer_avec.__get__(c)
                c.jouer_avec(**{n: (occupee,) for n in ("buStat", "buLoadFile", "buSaveFile")})
                c.b.w32(ETAT, etat), c.b.w32(OCCUPE, 5)
                x = c.j("vmu_file_task_update", suite=True, pas=10**7)
                res.append((c.b.r32(ETAT), c.b.r32(OCCUPE), [y[:2] for y in x.journal if y[0] == noms()["vibration_play_pattern"]], c.fiche(),
                            c.b.peek(c.p(GCP), GC_T), vu(f, c.b.peek(c.p(VMUP), 15 * 512))))
            if res[0][0] != suite:
                yield f"état {etat}, carte {'occupée' if occupee else 'prête'} : va à {res[0][0]} au lieu de {suite}"
            if d := [n for n, a, b in zip(("état", "disque occupé", "manette", "fiche", "Guild Cards", "image"), *res) if a != b]:
                yield f"état {etat}, carte {'occupée' if occupee else 'prête'} : différent de l'original ({', '.join(d)})"


@regle("SAUVE-10")
def image_hors_ligne(j):
    """Image préparée hors ligne : comme l'original en partie normale, en combat, en épreuve et sans joueur."""
    for nom, mots in {"normal": {}, "combat": {COMBAT: 1}, "épreuve de rang 2": {EPREUVE: OBJ, OBJ + 0x20: 2}, "épreuve de rang 1": {
            EPREUVE: OBJ, OBJ + 0x20: 1}, "sans partie 1": {PART1P: 0}, "sans image": {IMAGEP: 0}}.items():
        res = []
        for k in (j, origine()):
            c = en_jeu(k)
            c.b.w32(SUITE, HORS_LIGNE)
            marque = bytearray(vraie_fiche()[1])
            marque[0] |= 7
            c.poser(vraie_fiche()[0], bytes(marque))
            adr = c.p(PART1P), c.p(PART2P), c.p(IMAGEP)
            for a, v in mots.items():
                c.b.w32(a, v)
            x = c.j("char_file_update_vmu_image", suite=True, pas=10**7)
            res.append((x.r[0], *(c.b.peek(a, n) for a, n in zip(adr, (P1, P2, T))), vu(format_de(j), c.b.peek(c.p(VMUP), 15 * 512)),
                        [y[:2] for y in x.journal if y[0] == noms()["vibration_play_pattern"]]))
        if d := [n for n, a, b in zip(("retour", "partie 1", "partie 2", "fiche codée", "image", "manette"), *res) if a != b]:
            yield f"{nom} : différent de l'original ({', '.join(d)})"


@regle("FICHE-8")
def fiche_relue(j):
    """Fiche écrite avec la clé N1, ou par la version 1 avec tous ses champs remplis : la même fiche que dans l'original ;
    une clé inconnue ou une marque fausse est refusée."""
    cle = 0x7654321
    p1, p2 = fiche_hasard(4)
    v1 = bytearray(random.Random(6).randbytes(0x1550))
    v1[4:4 + P1] = vraie_fiche()[0]
    struct.pack_into("<III", v1, 0x420, 0, 77, MAGIE)
    struct.pack_into("<II", v1, 0x5E4, 12, 4242)     # banque : nombre d'objets possible
    faux = bytearray(v1)
    struct.pack_into("<I", faux, 0x428, MAGIE ^ 1)
    k = origine()
    coder_v1(k, v1, cle), coder_v1(k, faux, cle)
    n1 = ecrire(origine(), (p1, p2), (cle, None)).carte()[1]
    inconnue = dict(n1=5, n2=6, s1=7, s2=8)
    codes = {n: (bytes(LU) + bytes(v)).ljust(15 * 512, b"\0") for n, v in (("version 1", v1), ("version 1, marque fausse", faux))}
    for nom, fichier, cles in (("clé N1", n1, inconnue | dict(n1=cle)), ("clé N2", n1, inconnue | dict(n2=cle)), ("clé inconnue", n1, inconnue),
                               *((n, f, inconnue | {s: cle}) for n, f in codes.items() for s in ("s1", "s2"))):
        res = []
        for k in (j, origine()):
            c = Console(k.neuve())
            c.cles(**cles)
            c.poser(b"\xEE" * P1, b"\xEE" * P2)
            c.inserer(fichier)
            libre = Lente.libre(c)
            c.tache(7)
            res.append((c.fiche(), c.b.r32(CHARGEE), Lente.libre(c) == libre))
        if res[0] != res[1]:
            yield f"{nom} : différent de l'original"
        if not res[0][2]:
            yield f"{nom} : mémoire non rendue"
        if nom in ("clé N1", "clé N2") and res[0][0][1][0x44:0x244] != p2[0x44:0x244]:
            yield f"{nom} : fiche refusée"


@regle("BANQUE-1")
def banque(j):
    """Banque : mémoire vers fiche puis fiche vers mémoire, sans toucher au reste de la fiche."""
    c = Console(j.neuve())
    rng = random.Random(10)
    obj, fiche = rng.randbytes(0x5A0), fiche_hasard(3)
    t, n = banque_de(c.j), presents(obj)             # phase 297 : nombre recompté à la lecture
    c.poser(*fiche)
    c.b.poke(t.a, obj), c.b.w32(BANQUE_N, n, 999999)
    c.j("bank_save_to_char_file", suite=True)
    if c.fiche()[1] != fiche[1][:0x244] + struct.pack("<II", n, 999999) + obj + fiche[1][0x7EC:]:
        yield "fiche fausse ou débordement"
    c.b.poke(t.a, bytes(0x5A0)), c.b.w32(BANQUE_N, 0, 0)
    c.j("bank_load_from_char_file", suite=True)
    if c.b.peek(t.a, 0x5A0) + c.b.peek(BANQUE_N, 8) != obj + struct.pack("<II", n, 999999):
        yield "banque relue différente"
    c.b.w32(PART2P, 0)
    c.j("bank_load_from_char_file", suite=True)
    if any(c.b.peek(BANQUE_N, 8)):
        yield "sans fiche, la banque doit être vide"


# ---- drapeaux et déblocages ------------------------------------------------------------------------------------
def s32(v):
    return v - 2**32 if v & 0x80000000 else v


@regle("DRAP-1")
def drapeaux(j):
    """Les 1 024 drapeaux x 4 difficultés, un à un : poser, lire, effacer ne touchent que le bon bit."""
    for d in range(4):
        j.b.w32(DIFF, d)
        for n in range(0x400):
            for fond in (0, 0xFF):
                j.b.poke(DRAPEAUX - 4, bytes([fond]) * 0x208)
                want = bytearray([fond]) * 0x208
                o, m = 4 + d * 0x80 + n // 8, 0x80 >> n % 8
                if fond:
                    j("quest_flag_clear", n)
                    want[o] &= ~m & 0xFF
                elif n & 1:
                    j("quest_flag_set", n)
                    want[o] |= m
                else:
                    j("quest_flag_set_for_difficulty", d, n)
                    want[o] |= m
                if j.b.peek(DRAPEAUX - 4, 0x208) != want:
                    yield f"drapeau {n:X}, difficulté {d} : mauvais bit"
                j.b.poke(DRAPEAUX - 4, bytes(want))
                lus = [j("quest_flag_get", n).r[0], j("quest_flag_get_for_difficulty", d, n).r[0],
                       j("quest_flag_get_for_difficulty", (d + 1) % 4, n).r[0]]
                if lus != [int(not fond)] * 2 + [int(bool(fond))]:
                    yield f"drapeau {n:X}, difficulté {d} : lu {lus}"


@regle("DRAP-2")
def drapeaux_bornes(j):
    """Numéro ou difficulté hors bornes : rien n'est écrit, la lecture rend -1."""
    for d, n in [(d, n) for d in (-1, 4, 0x7FFFFFFF) for n in (0, 5)] + [(0, n) for n in (-1, 0x400, 0x7FFFFFFF, -2**31)]:
        j.b.w32(DIFF, d)
        for fond in (0, 0xFF):
            j.b.poke(DRAPEAUX - 0x200, bytes([fond]) * 0x600)
            for f, args in (("quest_flag_set", (n,)), ("quest_flag_clear", (n,)), ("quest_flag_set_for_difficulty", (d, n))):
                j(f, *args)
                if j.b.peek(DRAPEAUX - 0x200, 0x600) != bytes([fond]) * 0x600:
                    yield f"{f}{args}, difficulté {d} : écrit hors bornes"
        if [s32(j("quest_flag_get", n).r[0]), s32(j("quest_flag_get_for_difficulty", d, n).r[0])] != [-1, -1]:
            yield f"lecture ({d}, {n}) : pas de refus"


@regle("ZONES-1")
def zones(j):
    """Téléporteur : Forêt toujours ouverte ; un drapeau de plus n'enlève jamais une zone ; seule la difficulté en
    cours compte ; tous les drapeaux ouvrent les quatre zones."""
    rng = random.Random(11)

    def ouvre(d, f, suite):
        j.b.w32(DIFF, d), j.b.w32(SUITE, suite), j.b.w32(PORTAILS, 0), j.b.poke(DRAPEAUX, bytes(f))
        j("main_warp_unlock_from_story_flags")
        return j.b.r32(PORTAILS)
    for suite in (HORS_LIGNE, EN_LIGNE):
        for d in range(4):
            if ouvre(d, bytes(0x200), suite) != 1 or ouvre(d, b"\xFF" * 0x200, suite) != 0xA5:
                yield f"difficulté {d}, suite {suite:X} : bornes fausses"
            hors = bytearray(b"\xFF" * 0x200)
            hors[d * 0x80:d * 0x80 + 0x80] = bytes(0x80)
            if ouvre(d, hors, suite) != 1:
                yield f"difficulté {d} : ouverte par les drapeaux d'une autre"
            f, avant = bytearray(0x200), 1
            for n in rng.sample(range(0x60), 0x60):
                f[d * 0x80 + n // 8] |= 0x80 >> n % 8
                w = ouvre(d, f, suite)
                if avant & ~w:
                    yield f"difficulté {d}, suite {suite:X} : le drapeau {n:X} ferme une zone"
                avant = w


@regle("DIFF-1")
def difficultes(j):
    """Difficultés ouvertes : 0 sans victoire, une de plus par Dark Falz vaincu, 3 au plus, jamais moins."""
    faux = {n: 0 for n in ("set_next_sequence", "goto_return_sequence", "TAdBack_ctor")}
    j.faux(faux | {"THeap_heap_alloc": 0})
    for cas in range(8):
        f = bytearray(0x200)
        for k, (d, n) in enumerate(((0, 0x35), (1, 0x37), (2, 0x37))):
            if cas >> k & 1:
                f[d * 0x80 + n // 8] |= 0x80 >> n % 8
        j.b.poke(DRAPEAUX, bytes(f))
        x = j.b.run(noms()["TAdDifficultySelect_ctor"], [OBJ], pas=20000, r15=E.SP)
        if j.b.r32(OBJ + 0x178) != bin(cas).count("1"):
            yield f"victoires {cas:03b} : {j.b.r32(OBJ + 0x178)} difficultés ({x.issue})"


DEBUT = (0x65, 0x67, 0x6B)                           # trois premières quêtes faites
QUETES = {(): (0x64, 0x66, 0x6A), DEBUT: (0x6C, 0x6E, 0x70, 0x74), (*DEBUT, 0x18): (0x68, 0x76, 0x78, 0x7E, 0x84),
          (0x77, 0x79, 0x7F, 0x85): (0x7A,), (*DEBUT, 0x21): (0x86, 0x8A), (*DEBUT, 0x30): (0x92,), (0x71,): (0x72,),
          (0x7B,): (0x7C,), (0x8B, 0x7F, 0x21): (0x8C,), (0x7F, 0x30): (0x90,), (0x8D, 0x30): (0x94,)}


@regle("QUETES-1")
def quetes(j):
    """Chaque quête hors ligne demande exactement ses prérequis (8C22F250) : offerte s'ils y sont tous, jamais s'il en
    manque un. Quêtes hors ligne : un drapeau d'histoire de plus ne retire jamais une quête disponible ; l'histoire (< 0x64)
    n'est pas modifiée ; refaire le calcul ne change rien."""
    rng = random.Random(12)
    j.b.w32(SUITE, HORS_LIGNE)
    for d in range(4):
        j.b.w32(DIFF, d)
        for besoin, offertes in QUETES.items():
            for manque in (None, *besoin):
                eus = set(besoin) - {manque}
                want = {q for b, l in QUETES.items() if eus >= set(b) for q in l}
                t = bytearray(0x200)
                for n in eus:
                    t[d * 0x80 + n // 8] |= 0x80 >> n % 8
                j.b.poke(DRAPEAUX, bytes(t))
                j("offline_quest_refresh_unlocks", OBJ)
                g = j.b.peek(DRAPEAUX + d * 0x80, 0x80)
                got = {q for l in QUETES.values() for q in l if g[q // 8] & 0x80 >> q % 8}
                if got != want:
                    yield f"difficulté {d}, avec {sorted(map(hex, eus))} : quêtes {sorted(map(hex, got ^ want))} fausses"
        for _ in range(6):
            base = bytearray(a & b for a, b in zip(rng.randbytes(0x80), rng.randbytes(0x80)))
            plus = bytearray(base)
            for n in rng.sample(range(0x64), 12):
                plus[n // 8] |= 0x80 >> n % 8
            res = []
            for f in (base, plus):
                t = bytearray(0x200)
                t[d * 0x80:d * 0x80 + 0x80] = f
                j.b.poke(DRAPEAUX, bytes(t))
                j("offline_quest_refresh_unlocks", OBJ)
                g = j.b.peek(DRAPEAUX, 0x200)
                j.b.poke(DRAPEAUX, g)
                j("offline_quest_refresh_unlocks", OBJ)
                if j.b.peek(DRAPEAUX, 0x200) != g:
                    yield f"difficulté {d} : un second calcul change les quêtes"
                if g[:d * 0x80] + g[d * 0x80 + 0x80:] != bytes(0x180):
                    yield f"difficulté {d} : une autre difficulté a changé"
                g = g[d * 0x80:d * 0x80 + 0x80]
                if int.from_bytes(g[:12], "big") != int.from_bytes(f[:12], "big"):
                    yield f"difficulté {d} : histoire modifiée"
                res.append(int.from_bytes(g, "big"))
            if res[0] & ~res[1]:
                yield f"difficulté {d} : un drapeau de plus retire une quête"
