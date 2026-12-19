"""Invariants de la sauvegarde et de la progression (phase 160, lot 4).

Les vraies fonctions du jeu tournent ; seule la carte mémoire est fausse. Les pilotes buLoadFile et buSaveFile sont
remplacés par deux petites routines SH-4 qui copient un fichier en mémoire (CARTE) : le jeu enchaîne donc lui-même
lecture, contrôle, chiffrement et écriture. buIsReady, buStat et buIsExistFile rendent une valeur choisie."""
import functools
import random
import struct

import essais as E
from banc import ARENA, Banc
from invariants import DRAPEAUX, OBJ, TAMPON, Appel, noms, regle

PART1P, PART2P, GCP, IMAGEP, HEAPP = 0x8C4EC4E0, 0x8C4EC4E4, 0x8C4EC4E8, 0x8C4EC4EC, 0x8C4EC4F4
CHIFFRE, ETAT, CLE, CLE2 = 0x8C4EC4F8, 0x8C4EC5EC, 0x8C4EC5F8, 0x8C4EC5FC
VMUP, GC_VMUP, ACTIVE, GC_VALIDE = 0x8C4EC610, 0x8C4EC614, 0x8C4EC61C, 0x8C4EC620
BANQUE, BANQUE_N, BANQUE_M = 0x8C4EB680, 0x8C4EBC20, 0x8C4EBC24
CLES = 0x8C345F78                                    # signatures S1, S2, N1, N2 en +2, +4, +0x14, +0x16 ; valeurs en +0xC, +0x10, +0x18, +0x1C
SUITE, DIFF, PORTAILS, EPREUVE, COMBAT, ERREUR = 0x8C42D600, 0x8C480EC0, 0x8C4F3660, 0x8C527F40, 0x8C42D95C, 0x8C42C810
ESSAIS_REFUSES = 0x8C4EC63C                          # vmu_save_check_counter
HORS_LIGNE, EN_LIGNE = 0xF, 0x10
P1, P2, T, GC_T = 0x41C, 0x12D8, 0x16FC, 0x3314      # tailles : parties 1 et 2, fiche complète, fichier Guild Card
MAGIE = 0xA205B064                                   # char_file_init_new, part2 + 8
CARTE = ARENA + 0x10000                              # +0 disque, +4 nom, +8 blocs, +C écritures ; fichier en +0x10
FICHIER, MAXI = CARTE + 0x10, 0x8000
LU = 0x280                                           # en-tête VMS : les données suivent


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

    def __init__(self, j, prete=1, existe=0, occupee=0):
        self.j, self.b = j, j.b
        self.b.poke(sdk("buLoadFile"), LIRE)
        self.b.poke(sdk("buSaveFile"), ECRIRE)
        self.regler(prete, existe, occupee)
        self.b.w32(CARTE, 0, 0, 0, 0)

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
            if c.suite != [5, 6, 0] or qui != (0, "PSO______SYS", 15, 1):
                yield f"fiche {g} : états {c.suite}, écriture {qui}"
            if octets != fichier_origine(g, cles)[1]:
                yield f"fiche {g}, clés {cles} : fichier différent de celui de l'original"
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
            if (k.b.r32(BANQUE_N), k.b.r32(BANQUE_M)) != struct.unpack("<II", p2[0x244:0x24C]) \
                    or k.b.peek(BANQUE, 0x5A0) != p2[0x24C:0x7EC]:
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
    """Chiffre une fiche de version 1 sur place, avec les briques du jeu (inverse de char_file_decrypt_1550)."""
    import zlib
    src, dst = TAMPON, TAMPON + 0x2000
    struct.pack_into("<I", v1, 0x154C, 0xCAFE)
    struct.pack_into("<I", v1, 0, 0)
    struct.pack_into("<I", v1, 0, zlib.crc32(v1))
    j.b.poke(src, bytes(v1))
    j("PSOV2Encryption_init", CHIFFRE, 0xCAFE, suite=True)
    j("PSOV2Encryption_encrypt", CHIFFRE, src, 0x154C, suite=True)
    j("PSOV2Encryption_init", CHIFFRE, cle, suite=True)
    j("PSOV2Encryption_decrypt_subtract", CHIFFRE, src, 0x1550, suite=True)
    j("PSOV2Encryption_init", CHIFFRE, cle, suite=True)
    j("PSOV2Encryption_build_shuffle_table", CHIFFRE, suite=True)
    j("bytes_permute_blocks_256", CHIFFRE, src, dst, 0x1550, suite=True)
    v1[:] = j.b.peek(dst, 0x1550)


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
    c.inserer(fichier)
    c.tache(7)
    return c.fiche()


@regle("SAUVE-1")
def sauve_en_jeu(j):
    """Sauver pendant la partie : un seul fichier écrit, lisible par l'original ; deux sauvegardes de suite égales.
    En ligne, le fichier porte la marque « partie en cours » et 0 meseta porté (règle d'origine contre la copie)."""
    o = origine()
    for mode in (0, 1):
        c = en_jeu(j)
        x = c.j("char_file_save_to_vmu", mode, suite=True, pas=3 * 10**7)
        qui, f = c.carte()
        if x.r[0] != 6 or qui != (0, "PSO______SYS", 15, 1):
            yield f"mode {mode} : rend {x.r[0]:X}, écriture {qui}"
            continue
        p1, p2 = relire(o, f)
        q1, q2 = c.fiche()
        if p1[:3] + p1[4:] != q1[:3] + q1[4:0x36C] + bytes(4) + q1[0x370:] or p2[0x10:] != q2[0x10:] or not p2[0] & 1:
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
    """Les cinq chemins de sauvegarde : ils écrivent la fiche en mémoire, marquée « en cours », et n'écrasent jamais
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
            if qui != (0, "PSO______SYS", 15, 1) or x.r[0] != (attendu if bon is None else bon):
                yield f"{f}, {nom} : rend {x.r[0]:X}, écriture {qui}"
                continue
            p2, q2 = relire(o, apres)[1], c.fiche()[1]
            if p2 != q2 or not p2[0] & 1 or struct.unpack_from("<I", p2, 0x14)[0] != attendu:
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
        c.b.w32(OBJ + 0x20, CARTE + 0x9000, TAMPON, TAMPON + 0x100, 0, 15, 0)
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
        if pas[-1] != 9 or qui != (0, "PSO______SYS", 15, 1):
            yield f"{nom} : étapes {pas}, écriture {qui}"
            continue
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


@regle("BANQUE-1")
def banque(j):
    """Banque : mémoire vers fiche puis fiche vers mémoire, sans toucher au reste de la fiche."""
    c = Console(j.neuve())
    rng = random.Random(10)
    obj, fiche = rng.randbytes(0x5A0), fiche_hasard(3)
    c.poser(*fiche)
    c.b.poke(BANQUE, obj), c.b.w32(BANQUE_N, 60, 999999)
    c.j("bank_save_to_char_file", suite=True)
    if c.fiche()[1] != fiche[1][:0x244] + struct.pack("<II", 60, 999999) + obj + fiche[1][0x7EC:]:
        yield "fiche fausse ou débordement"
    c.b.poke(BANQUE, bytes(0x5A8))
    c.j("bank_load_from_char_file", suite=True)
    if c.b.peek(BANQUE, 0x5A8) != obj + struct.pack("<II", 60, 999999):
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
