"""Invariants du réseau (phase 160, lot 5).

Aucun réseau réel. Les vraies fonctions du jeu tournent ; seule la pile TCP/IP est fausse : AT_apiCall (8C3D7474) est
remplacée par une petite routine SH-4 qui note chaque paquet envoyé (FIL) et rend la main comme une liaison parfaite.
Le jeu construit donc lui-même TLobby, TProtocol et TGameProtocol, chiffre, découpe et traite. Un Poste est une console
branchée ; l'essai porte les octets de l'une à l'autre comme le ferait le serveur."""
import functools
import random
import re
import struct

import essais as E
from banc import ARENA, ecrits, flottant
from common import exe, functions
from invariants import DRAPEAUX, TAMPON, noms
from invariants import regle as regle_nue
from invariants_sauvegarde import _hw, origine, sdk

PROTO, JEU, PAQUETS, LOCAL = 0x8C429500, 0x8C4732C4, 0x8C4732C0, 0x8C4732C8    # LOCAL : dispatching_local_subcommand
MOI, CHEF, SANS_UDP, SALON = 0x8C428D48, 0x8C428D58, 0x8C42C7E8, 0x8C42C7E4     # local_slot, leader_slot, disable_udp, lobby_state
ETAGE, SUITE, DIFF, GRAINE = 0x8C45C904, 0x8C42D600, 0x8C480EC0, 0x8C428B00
JOUEURS, SOCKETS, RACINE = 0x8C42D92C, 0x8C2EDB48, 0x8C45C980                   # player_array, tcp_socket_table, tl_su
COMMANDES, COMMANDES_F, SOUS, ZONES = 0x8C2F3358, 0x8C2F307C, 0x8C2F8E2C, 0x8C2F8E18
COMMANDES_PRETES = 0x8C43BA70                        # la table est recopiée au premier paquet
COPYRIGHT_ACCUEIL, COPYRIGHT_JEU = 0x8C2F3074, 0x8C2F3070                       # pointeurs : textes attendus par 17/91/9B et par 02
FIL, FIL_FIN = 0x8C3D2100, 0x8C3D7400                # journal des envois, posé sur la pile TCP devenue inutile
RAPPELS = range(0xB120, 0xB1D8, 4)                   # champs de TProtocol : rappels installés par TLobby
ABANDON, VIDE, PRISE, RECU = 0x2A, 0x2B, 0x28, 0x74  # champs de TSocket : abort_flag, buffer_cleared, sock_id, tampon
CHIFFRE, CONNECTE, PINGS_SEULS = 0xA5C, 0xA7C, 0xA88
MORCEAU = 0x800                                      # une réception au plus

# Fausse pile. r4 code, r5 bloc, r6 sortie. 17 : état 4, place libre ; 18, 21 : note code, taille et données, puis
# appelle la fin d'envoi ; 20 : prise UDP suivante ; le reste rend 0.
PILE = _hw(0x6043, 0xC9FF, 0xD71C, 0x8817, 0x890C, 0x8818, 0x8913, 0x8821, 0x8911, 0x8820, 0x8B0D, 0x5172,
           0xE080, 0x600C, 0x301C, 0x7101, 0x000B, 0x1712, 0xE004, 0x2601, 0xE07F, 0x4018, 0x8162, 0x000B,
           0xE000, 0x000B, 0xE000, 0x6172, 0x8556, 0x600D, 0x6343, 0x4328, 0x230B, 0x2132, 0x7104, 0x5254,
           0x7003, 0x4009, 0x2008, 0x8904, 0x6326, 0x2132, 0x4010, 0x8FFB, 0x7104, 0x2712, 0x6043, 0xC9FF,
           0x8818, 0x8BE6, 0x5151, 0x2118, 0x89E3, 0x4F22, 0x6551, 0x410B, 0xE400, 0x4F26, 0x000B, 0xE000) + struct.pack("<I", FIL)


def regle(ident):
    """Comme invariants.regle ; un jeu si abîmé que l'essai ne peut plus lire ses pointeurs est une faute, pas une panne."""
    def deco(f):
        @regle_nue(ident)
        @functools.wraps(f)
        def g(j):
            try:
                yield from f(j)
            except (ValueError, IndexError, KeyError, TypeError, struct.error) as e:
                yield f"essai impossible : {e}"
        return f
    return deco


class Poste:
    """Une console branchée. j : Appel ; moi : identifiant de client ; etage : 0 = ville, 1 = Forêt 1."""

    def __init__(self, j, moi=0, etage=1, sans_udp=1, faux=None):
        self.j, self.b, self.moi = j, j.b, moi
        b = self.b
        b.poke(noms()["AT_apiCall"], PILE)
        b.w32(FIL, FIL + 16, 0, 0, 0)
        self.talons(faux)
        x = self("TLobby_ctor", ARENA + 0x3E000, b.r32(RACINE))
        self("TGameProtocol_ctor", ARENA + 0x3E100, b.r32(RACINE))
        self.p = b.r32(PROTO)
        b.poke(self.p + PRISE, b"\0\0")
        b.w32(SOCKETS, self.p)
        b.w32(self.p + CONNECTE, 1)
        b.w32(MOI, moi), b.w32(CHEF, 0), b.w32(SANS_UDP, sans_udp), b.w32(SALON, 15)
        b.w32(ETAGE, etage), b.w32(SUITE, 0x10)
        self.ok = x.issue == "retour" and not j.fautes
        b.figer()

    def talons(self, faux=None):
        """faux : {adresse ou nom: valeur rendue}."""
        self.b.stubs(dict.fromkeys(E.BIOS, 0) | {sdk("network_link_is_up"): 1, sdk("njWaitVSync"): 0,
                     sdk("draw_network_wait_indicator"): 0, sdk("syCfgGetIndividualID"): 0}
                     | {noms()[n] if isinstance(n, str) else n: v for n, v in (faux or {}).items()})

    def __call__(self, nom, *args, pas=5000000, **k):
        """Appel sur l'état laissé par le précédent ; ecrits et journal ne portent que sur cet appel."""
        self.b.figer()
        return self.j(nom, *args, pas=pas, **k)

    def champ(self, o, n=4):
        return int.from_bytes(self.b.peek(self.p + o, n), "little")

    def envoyes(self):
        """[(code, octets)] notés depuis le dernier appel, puis vide le journal."""
        fin = self.b.r32(FIL)
        if not FIL + 16 <= fin <= FIL_FIN:
            raise ValueError("journal des envois débordé")
        d, i, out = self.b.peek(FIL + 16, fin - FIL - 16), 0, []
        self.b.w32(FIL, FIL + 16)
        while i < len(d):
            w, = struct.unpack_from("<I", d, i)
            n = w & 0xFFFF
            out.append((w >> 16, d[i + 4:i + 4 + n]))
            i += 4 + (n + 3 & ~3)
        return out

    def arrive(self, octets):
        """Une réception : la pile a rempli le tampon, appelle le rappel, puis la tâche du protocole passe."""
        self.b.poke(self.p + RECU, octets.ljust(MORCEAU, b"\0"))
        self("TTcpSocket_notify", len(octets), 0)
        return self("TProtocol_run_task", self.p)

    def recevoir(self, flux, coupes=None):
        """Porte un flux d'octets, par morceaux de MORCEAU ou selon coupes (tailles)."""
        i, coupes = 0, iter(coupes or ())
        while i < len(flux):
            n = min(next(coupes, MORCEAU), MORCEAU)
            x = self.arrive(flux[i:i + n])
            i += n
        return x


def paquet(cmd, corps=b"", drapeau=0):
    return struct.pack("<BBH", cmd, drapeau, len(corps) + 4) + corps


def sous(num, *corps, mots=None, client=0):
    """Sous-commande : numéro, taille en mots, identifiant, puis le corps en octets."""
    c = b"".join(corps)
    c += bytes(-len(c) % 4)
    return struct.pack("<BBH", num, mots if mots is not None else 1 + len(c) // 4, client) + c


# ---- tables ------------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def table_commandes():
    """[(numéro, traitant)] de l'original ; 61 entrées puis 0."""
    out, k = [], 0
    while (c := struct.unpack_from("<I", exe(), COMMANDES + 16 * k - 0x8C010000)[0]):
        out.append((c, struct.unpack_from("<iiI", exe(), COMMANDES_F + 12 * k - 0x8C010000)))
        k += 1
    return [(c, f) for c, (_d, _v, f) in out]


@functools.lru_cache(None)
def table_sous():
    """{numéro: (rang, drapeaux, traitant)} de l'original ; 146 entrées puis 0."""
    out, k = {}, 0
    while (e := struct.unpack_from("<HHI", exe(), SOUS + 8 * k - 0x8C010000))[0]:
        out[e[0]] = (k, e[1], e[2])
        k += 1
    return out


@functools.lru_cache(None)
def zones():
    """Bit de classe de chaque zone : 2 ville, 4 terrain, 1 salon."""
    return exe()[ZONES - 0x8C010000:ZONES - 0x8C010000 + 18]


def traitant(j, num):
    """Traitant de num dans l'image : celui d'origine, ou du code ajouté et déclaré."""
    k, _d, f = table_sous()[num]
    g = j.b.r32(SOUS + 8 * k + 4)
    return g if g == f or any(p <= g < q for p, q in j.neuf) else f


@regle("RES-1")
def commandes(j):
    """Les 256 numéros de commande, un par un : le bon traitant reçoit (protocole, paquet) ; inconnu : connexion coupée."""
    t = table_commandes()
    rang = {c: k for k, (c, _f) in reversed(list(enumerate(t)))}
    if len(t) != 61 or len(rang) != 61:
        yield f"{len(t)} commandes, {len(rang)} numéros"
    p = Poste(j)
    vrais = {}
    for c, f in t:
        g = j.b.r32(COMMANDES_F + 12 * rang[c] + 8)
        vrais[c] = g if g == f or any(a <= g < b for a, b in j.neuf) else f
    j.b.stubs(dict.fromkeys(vrais.values(), 0))      # 57 traitants : pas de place pour les talons habituels (64 au plus)
    for c in range(256):
        j.b.poke(TAMPON, paquet(c, bytes(12)))
        x = j("TProtocol_handle_command", p.p, TAMPON)
        vu = [(a, q, r) for a, q, r, *_ in x.journal if a in vrais.values()]
        if vu != ([(vrais[c], p.p, TAMPON)] if c in vrais else []):
            yield f"commande {c:02X} : {[f'{a:08X}' for a, *_ in vu]}"
        if p.champ(ABANDON, 1) != (c not in vrais):
            yield f"commande {c:02X} : {'connue, mais connexion coupée' if c in vrais else 'inconnue, mais acceptée'}"


REPARTITEURS = ("dispatch_received_subcommands", "dispatch_queued_subcommands", "dispatch_subcommand")


def repartir(j, nom, octets):
    """Fait passer des sous-commandes dans un des trois répartiteurs ; rend le résultat et l'adresse du premier bloc."""
    if nom == "dispatch_queued_subcommands":         # file d'un TPacket : taille +2C, position +2E, données +74
        j.b.poke(OBJ_P + 0x2C, struct.pack("<hh", len(octets), 0))
        j.b.poke(OBJ_P + RECU, octets)
        return j(nom, OBJ_P, pas=3000000), OBJ_P + RECU
    j.b.poke(TAMPON, octets)
    return j(nom, TAMPON, *([len(octets)] if "received" in nom else []), pas=3000000), TAMPON


OBJ_P = ARENA + 0x20000


@regle("RES-2")
def sous_commandes(j):
    """Les 256 numéros dans les 18 zones et les trois répartiteurs : bon traitant, zone permise ; sinon rien n'est écrit."""
    t = table_sous()
    if len(t) != 146:
        yield f"{len(t)} sous-commandes"
    vrais = {n: traitant(j, n) for n in t}
    tous = sorted(range(256), key=lambda n: (n in t, n))
    for lot in [tous[i:i + 37] for i in range(0, 256, 37)]:      # 64 talons au plus par lancement
        faux = {vrais[n]: 0 for n in lot if n in t}
        blocs = b"".join(sous(n) for n in lot)
        for zone in range(18):
            j.b.stubs(dict.fromkeys(E.BIOS, 0) | faux | {noms()["get_current_map_area"]: zone})
            want = [(vrais[n], 4 * i) for i, n in enumerate(lot) if n in t and t[n][1] & zones()[zone]]
            for nom in REPARTITEURS[:2]:
                x, base = repartir(j, nom, blocs)
                vu = [(a, q - base) for a, q, *_ in x.journal if a in faux]
                if vu != want:
                    yield f"{nom}, zone {zone} : {next((c for c in zip(vu, want) if c[0] != c[1]), (len(vu), len(want)))}"
                if set(ecrits(x)) - {OBJ_P + 0x2E, OBJ_P + 0x2F}:
                    yield f"{nom}, zone {zone} : mémoire écrite sans traitant"
            if zone in (0, 1, 15):
                for n in lot:
                    x, base = repartir(j, "dispatch_subcommand", sous(n))
                    if [a for a, *_ in x.journal if a in faux] != [vrais[n] for _ in [0] if n in t and t[n][1] & zones()[zone]] \
                            or x.n_ecrits:
                        yield f"6x{n:02X} en local, zone {zone} : mauvais traitant"


@regle("RES-3")
def decoupage(j):
    """Un paquet de plusieurs sous-commandes : chacune est livrée une fois, à sa place, forme longue comprise."""
    t = table_sous()
    rng = random.Random(20)
    connus = [n for n in t if t[n][1] & 4]
    for essai in range(60):
        choix = rng.sample(connus, 40)
        faux = {traitant(j, n): 0 for n in choix}
        j.b.stubs(dict.fromkeys(E.BIOS, 0) | faux | {noms()["get_current_map_area"]: 1})
        for nom, place in ((REPARTITEURS[0], 0x1400), (REPARTITEURS[1], MORCEAU)):
            d, want = b"", []
            while len(d) < place - 8:
                reste = (place - len(d)) // 4
                n = rng.choice(choix + [0x51, 0x9E, 0xFF, 0x43 if 0x43 in choix else 0x01])
                m = min(reste, rng.choice([1, 2, 3, 10, 63, 127, 128, 255, rng.randrange(1, 256)]))
                if m >= 2 and rng.random() < 0.3:    # forme longue : taille 0, longueur en octets dans le mot suivant
                    m = min(reste, rng.choice([2, 3, 300, 0x400]))
                    b = struct.pack("<BBHI", n, 0, 0, 4 * m) + bytes(4 * m - 8)
                else:
                    b = struct.pack("<BBH", n, m, 0) + bytes(4 * m - 4)
                if n in choix:
                    want.append((traitant(j, n), len(d)))
                d += b
                if len(want) > 200 or rng.random() < 0.02:
                    break
            x, base = repartir(j, nom, d)
            vu = [(a, q - base) for a, q, *_ in x.journal if a in faux]
            if vu != want:
                yield f"{nom} : {len(vu)} blocs livrés sur {len(want)}"
            if "queued" in nom and struct.unpack("<h", j.b.peek(OBJ_P + 0x2E, 2))[0] != len(d):
                yield f"{nom} : position finale fausse"


# ---- flux chiffré ------------------------------------------------------------------------------------------------
def poignee(p, cmd, cle_serveur, cle_client, texte=None):
    """Premier paquet du serveur, en clair : texte de copyright et les deux clés."""
    ptr = COPYRIGHT_JEU if cmd == 2 else COPYRIGHT_ACCUEIL
    if texte is None:
        texte = p.b.peek(p.b.r32(ptr), 0x40).split(b"\0")[0]
    p.envoyes()
    p.recevoir(paquet(cmd, texte.ljust(0x40, b"\0") + struct.pack("<II", cle_serveur, cle_client)))
    return p.envoyes()


@functools.lru_cache(None)
def suite_cle(cle, n=0x2000):
    """Flux de clés de l'original."""
    j = origine()
    j("PSOV2Encryption_init", TAMPON, cle)
    j.b.poke(TAMPON + 0x1000, bytes(n))
    j("PSOV2Encryption_encrypt", TAMPON, TAMPON + 0x1000, n, suite=True, pas=10**6)
    return j.b.peek(TAMPON + 0x1000, n)


def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


REPONSES = {0x17: (0x9A, 0xE0), 0x9B: (0x9A, 0xE0), 0x91: (0x90, 0x28), 0x02: (0x9D, 0xCC)}


@regle("RES-4")
def ouverture(j):
    """Premier paquet du serveur : clés posées, réponse chiffrée du bon numéro et de la bonne taille ; faux texte : rien."""
    for cmd, (rep, taille) in REPONSES.items():
        p = Poste(j.neuve())
        garnir(p)
        e = poignee(p, cmd, 0x11223344, 0x55667788 + cmd)
        if len(e) != 1 or e[0][0] != 0x4118 or len(e[0][1]) != taille:
            yield f"{cmd:02X} : envoi {[(hex(c), len(d)) for c, d in e]}"
            continue
        clair = xor(e[0][1], suite_cle(0x55667788 + cmd))
        if struct.unpack_from("<BxH", clair) != (rep, taille) or p.champ(CHIFFRE) != 1:
            yield f"{cmd:02X} : réponse {clair[:4].hex()}, chiffrement {p.champ(CHIFFRE)}"
        o = Poste(origine())
        garnir(o)
        if xor(poignee(o, cmd, 0x11223344, 0x55667788 + cmd)[0][1], suite_cle(0x55667788 + cmd)) != clair:
            yield f"{cmd:02X} : réponse différente de celle de l'original"
        p = Poste(j.neuve())
        if poignee(p, cmd, 1, 2, b"DreamCast Port Map. Copyright XXXX") or p.champ(PRISE, 2) != 0xFFFF:
            yield f"{cmd:02X} : faux serveur accepté"


@regle("RES-5")
def flux(j):
    """Flux chiffré de plusieurs paquets, coupé n'importe où par multiples de 4 : chaque paquet arrive entier, une fois."""
    rng = random.Random(21)
    for essai in range(6):
        p = Poste(j.neuve(), faux={"dispatch_received_subcommands": 0, "simple_mail_store_received": 0})
        s, c = rng.getrandbits(32), rng.getrandbits(32)
        poignee(p, 0x17, s, c)
        clair, want = b"", []
        while len(clair) < 0x1C00:
            n = 4 * rng.choice([1, 2, 5, 60, 0x100, rng.randrange(1, 0x180)])
            cmd = rng.choice([0x60, 0x62, 0x6C, 0x6D, 0x1D])
            clair += paquet(cmd, rng.randbytes(n if cmd != 0x1D else 0), rng.randrange(256))
            want.append((cmd, n))
        coupes = [] if essai == 0 else [4] * 2000 if essai == 1 else [4 * rng.randrange(1, 0x200) for _ in range(2000)]
        code, i, vus, pings, fin, tailles = xor(clair, suite_cle(s)), 0, 0, 0, 0, iter(coupes)
        bornes = []                                  # (fin, commande, corps) de chaque paquet
        for cmd, n in want:
            k, = struct.unpack_from("<H", clair, fin + 2)
            bornes.append((fin + k, cmd, clair[fin + 4:fin + k]))
            fin += k
        while i < len(code):
            n = min(next(tailles, MORCEAU), MORCEAU)
            x = p.arrive(code[i:i + n]).journal
            i += n
            attendus = [b for b in bornes[vus:] if b[0] <= i]
            vus += len(attendus)
            subs = [b for b in attendus if b[1] != 0x1D]
            livres = [(q, r) for a, q, r, *_ in x if a == noms()["dispatch_received_subcommands"]]
            if livres != [(p.p + 0x3124, len(b[2])) for b in subs]:
                yield f"essai {essai}, octet {i:X} : {len(livres)} paquets livrés sur {len(subs)}"
                return
            if subs and i == subs[-1][0] and p.b.peek(p.p + 0x3124, len(subs[-1][2])) != subs[-1][2]:
                yield f"essai {essai}, octet {i:X} : contenu faux"
            pings += len(attendus) - len(subs)
        e = p.envoyes()
        if xor(b"".join(d for _c, d in e), suite_cle(c)[0xE0:]) != b"\x1D\0\4\0" * pings:
            yield f"essai {essai} : réponses aux pings fausses"
    livreur = noms()["dispatch_received_subcommands"]
    for nom, d, seuls, coupe, livre, pong in (
            ("taille 8000", paquet(0x60, bytes(8)), 0, 0, 1, 0), ("taille 8004", struct.pack("<BBH", 0x60, 0, 0x8004) + bytes(8), 0, 1, 0, 0),
            ("fermeture par le serveur", b"", 0, 1, 0, 0), ("pings seuls", paquet(0x60, bytes(8)) + paquet(0x1D), 1, 0, 0, 1)):
        p = Poste(j.neuve(), faux={"dispatch_received_subcommands": 0})
        p.b.w32(p.p + PINGS_SEULS, seuls)
        if nom == "taille 8000":                     # la plus grande taille permise
            gros = paquet(0x60, bytes(0x7FFC))
            for i in range(0, len(gros), MORCEAU):
                x = p.arrive(gros[i:i + MORCEAU])
        else:
            x = p.arrive(d)
        n = sum(q[0] == livreur for q in x.journal)
        if (p.champ(ABANDON, 1), n, len(p.envoyes())) != (coupe, livre, pong):
            yield f"{nom} : coupé {p.champ(ABANDON, 1)}, {n} paquet livré"
        if d and (p.champ(VIDE, 1) != 1 or any(p.b.peek(p.p + RECU, MORCEAU))):
            yield f"{nom} : la réception suivante n'est pas prête"


# ---- paquets envoyés -----------------------------------------------------------------------------------------------
TEXTES, BLOC = TAMPON + 0x1000, TAMPON + 0x2000      # 8 textes de 0x40 ; bloc de données au hasard
T1, T2 = TEXTES, TEXTES + 0x40
ENVOIS = [                                           # (fonction, arguments après this, mots de pile)
    ("send_regist", (), ()), ("send_login2", (0,), ()), ("send_login2", (1,), ()), ("send_logout", (), ()),
    ("send_chat", (T1, 5, 6), (5, 6)), ("send_chat", (T2, BLOC, 0), (5, 6)), ("send_chat", (TEXTES + 0x80, BLOC, 0), (5, 6)),
    *[("send_action", (BLOC + 0x20 * k, T1, T2), ()) for k in range(4)],
    *[("send_action_flags", (BLOC + 0x20 * k, 9, T1), (T2,)) for k in range(4)],
    ("send_info", (BLOC,), ()), ("send_game_list", (), ()), ("send_text_list", (), ()),
    ("send_chara_data_v2", (BLOC + 0x400, BLOC + 0x900, BLOC + 0xA00), ()),
    ("send_update_chara_data_v2", (BLOC + 0x400, BLOC + 0x900, BLOC + 0xA00), ()),
    ("send_pso_data", (BLOC, 4), ()), ("send_pso_data", (BLOC, 0x3FC), ()), ("send_pso_data2", (3, BLOC, 0x40), ()),
    ("send_pso_data_long2", (2, BLOC, 8), ()), ("send_pso_data_long2", (2, BLOC, 0x5B0), ()),
    ("send_pso_data_long2", (1, BLOC, 0x1200), ()), ("send_room_change", (3,), ()), ("send_find_user", (0x1234, 1, 2), (1, 2)),
    ("send_find_user", (0x1234, BLOC, 0), (BLOC,)), ("send_create_game", (T1, T2, 2), (1, 0, 1)), ("send_pso_regist", (), ()),
    ("send_chat_message", (BLOC,), ()), ("send_ship_list", (), ()), ("send_block_list", (), ()),
    ("send_request_quest_menu", (), ()), ("send_save_count_check", (7, 8), ()), ("send_quest_end", (), ()),
    ("send_burst_end", (), ()), ("send_pso_dir_list", (), ()), ("get_server_time", (), ()), ("get_choice_list", (), ()),
    ("put_choice_list", (BLOC,), ()), ("send_choice_seq", (BLOC,), ()), ("send_lobby_arrow", (4,), ()),
    ("send_request_lobby_name", (), ()), ("send_pso_login_v2", (T1, 1), ())]
NUMEROS = dict(send_regist=3, send_login2=4, send_logout=5, send_chat=6, send_action=0x10, send_action_flags=0x10,
               send_info=9, send_game_list=8, send_text_list=0x1F, send_chara_data_v2=0x61, send_update_chara_data_v2=0x98,
               send_pso_data=0x60, send_pso_data2=0x62, send_pso_data_long2=0x6D, send_room_change=0x84, send_find_user=0x40,
               send_create_game=0xC1, send_pso_regist=0x9C, send_chat_message=0x81, send_ship_list=0xA0, send_block_list=0xA1,
               send_request_quest_menu=0xA2, send_save_count_check=0x96, send_quest_end=0xA9, send_burst_end=0x6F,
               send_pso_dir_list=0x99, get_server_time=0xB1, get_choice_list=0xC0, put_choice_list=0xC2, send_choice_seq=0xC3,
               send_lobby_arrow=0x89, send_request_lobby_name=0x8A, send_pso_login_v2=0x9D)


def garnir(p):
    """Données au hasard, toujours les mêmes, et identifiants de compte inventés."""
    rng = random.Random(22)
    d = bytearray(rng.randbytes(0x1400))
    for k in range(4):
        d[0x20 * k + 0x1B] = k                       # drapeaux du choix de menu
    d[0x400] = 5                                     # personnage : 5 objets
    p.b.poke(BLOC, bytes(d))
    p.b.poke(TEXTES, b"".join(t.ljust(0x40, b"\0") for t in (b"Nom", b"Mot de passe", b"Un texte plus long, 33 caracteres")))
    p.b.poke(p.p + 0xA64, bytes(range(1, 0x11)))     # identifiant matériel, étiquette de carte
    for o, t in ((0x3024, b"11111111"), (0x3035, b"22222222"), (0x3046, b"serie"), (0x3076, b"cle"), (0x30A6, b"secret"),
                 (0x30E6, b"Joueur"), (0x30F6, b"33333333"), (0x3107, b"44444444")):
        p.b.poke(p.p + o, t + b"\0")
    p.b.poke(p.p + 0x1D14, bytes(range(0xC0)))       # liste des salons


def envoi(p, nom, args, pile, connecte=1):
    p.b.w32(p.p + CONNECTE, connecte)
    p.b.poke(E.SP, struct.pack(f"<{len(pile)}I", *pile).ljust(64, b"\0"))
    p("TProtocol_" + nom, p.p, *args)
    return p.envoyes()


@functools.lru_cache(None)
def envois_origine(connecte):
    p = Poste(origine())
    garnir(p)
    return [envoi(p, *e, connecte) for e in ENVOIS]


@regle("RES-6")
def envois(j):
    """Les 34 fonctions d'envoi : numéro, taille de l'en-tête = octets partis = multiple de 4, octets de l'original."""
    p = Poste(j)
    garnir(p)
    for connecte in (1, 0):
        for e, bon in zip(ENVOIS, envois_origine(connecte)):
            vu = envoi(p, *e, connecte)
            if vu != bon:
                yield f"{e[0]} (connecté : {connecte}) : {[d[:8].hex() for _c, d in vu]} au lieu de {[d[:8].hex() for _c, d in bon]}"
            d = b"".join(x for _c, x in vu)
            if connecte and not d:
                yield f"{e[0]} : rien d'envoyé"
            if d and (d[0] != NUMEROS[e[0]] or struct.unpack_from("<H", d, 2)[0] != len(d) or len(d) % 4
                      or any(len(x) % 4 or len(x) > 0x5B4 for _c, x in vu)):
                yield f"{e[0]} : en-tête {d[:4].hex()}, {[len(x) for _c, x in vu]} octets partis"


# ---- effet des commandes reçues --------------------------------------------------------------------------------------
BOUCHONS = 0x8C3D7500                                # 46 fausses fonctions, une par rappel
COPIES = {0x07: 0x40, 0xA0: 0x40, 0xA1: 0x40, 0x08: 0x40, 0x1F: 0x40, 0x83: 0x10, 0xA4: 0x1E}   # places des tableaux

ARGUMENTS = {0x05: 0, 0x95: 0, 0x80: 0, 0x06: 2, 0x07: 3, 0xA0: 3, 0xA1: 3, 0x08: 3, 0x1F: 3, 0x0E: 2, 0x67: 4, 0x65: 3, 0x66: 3,
             0x68: 2, 0x69: 2, 0xA4: 2, 0xC5: 2, 0x60: 2, 0x62: 2, 0x6C: 2, 0x6D: 2}      # arguments du rappel ; 1 sinon


def effet(p, cmd, graine):
    """Reçoit une commande au corps tiré au hasard ; rend appels, octets écrits, envois."""
    rng = random.Random(f"{cmd} {graine}")
    drapeau = rng.randrange(min(COPIES.get(cmd, 255), 255) + 1) if graine else 0
    if graine == 2 and cmd in COPIES:
        drapeau = COPIES[cmd]
    d = bytearray(rng.randbytes(0x1400))
    if cmd == 0xB2:                                  # code reçu : taille 0, somme demandée sur une zone lisible
        struct.pack_into("<III", d, 0, 0, TAMPON, 0x100)
    if cmd == 0x0E:                                  # l'étiquette locale doit être dans la liste, sinon boucle sans fin
        drapeau = 4
        d[0x40:0x48] = p.b.peek(p.p + 0xA6C, 8)
    p.b.poke(p.p + 0x3120, paquet(cmd, bytes(d), drapeau))
    x = p.j("TProtocol_handle_command", p.p, p.p + 0x3120, pas=300000)
    n = ARGUMENTS.get(cmd, 1)
    return (x.issue, [a[:1 + n] for a in x.journal], {a: v for a, v in ecrits(x).items() if not COMMANDES <= a < COMMANDES + 0x3E0
            and a & ~3 != COMMANDES_PRETES}, p.envoyes())


def poste_effets(j):
    p = Poste(j)
    p.talons({BOUCHONS + 4 * k: 0 for k in range(len(RAPPELS))} | {"dispatch_received_subcommands": 0})
    garnir(p)
    for k, o in enumerate(RAPPELS):
        p.b.w32(p.p + o, BOUCHONS + 4 * k)
    p.b.figer()
    return p


@functools.lru_cache(None)
def effets_origine(cmd, graine):
    return effet(modele_effets(), cmd, graine)


@functools.lru_cache(None)
def modele_effets():
    return poste_effets(origine())


@regle("RES-7")
def effets(j):
    """Chacune des 61 commandes, paquet au hasard : même rappel, mêmes champs écrits, même réponse que l'original."""
    p = poste_effets(j)
    for cmd, _f in table_commandes():
        for graine in range(3):
            vu, bon = effet(p, cmd, graine), effets_origine(cmd, graine)
            for quoi, a, c in zip(("issue", "appels", "octets écrits", "envois"), vu, bon):
                if a != c:
                    yield f"commande {cmd:02X}, paquet {graine} : {quoi} différents de l'original"


# ---- envoi des sous-commandes, rejeu local ---------------------------------------------------------------------------
NOTE = TAMPON + 0x1800                               # +0 nombre d'appels, +4 dernier bloc, +8 dispatching_local_subcommand pendant l'appel
TEMOIN_LOCAL = _hw(0xD104, 0x6112, 0xD204, 0x6022, 0x7001, 0x2202, 0x1241, 0x000B, 0x1212, 0x0009) + struct.pack("<II", LOCAL, NOTE)


@regle("RES-8")
def rejeu_local(j):
    """Chaque primitive d'envoi : bons octets vers le bon client, rejeu local une seule fois, sous la garde, ou pas du tout."""
    for moi in (0, 1):
        for relie in (1, 0):
            for sequence in (0x10, 0xF):
                p = Poste(j.neuve(), moi)
                p.b.poke(noms()["dispatch_subcommand"], TEMOIN_LOCAL)
                p.b.w32(SUITE, sequence), p.b.w32(CHEF, 1)
                if not relie:
                    p.b.w32(PROTO, 0)
                court = sous(0x75, b"abcdefgh")
                long = struct.pack("<BBHI", 0x6B, 0, 0, 0x700) + bytes(range(256)) * 7
                tout = [("send_subcommand", (), court, paquet(0x60, court), 1),
                        ("send_or_dispatch_subcommand", (), court, paquet(0x60, court), 1),
                        ("send_subcommand_immediate", (), court, paquet(0x60, court), 0),
                        ("send_to_leader_or_dispatch_offline", (), court,
                         paquet(0x62, court, 1) if sequence != 0xF else b"", sequence == 0xF)]
                for client in range(4):
                    ici = client == moi
                    tout += [("send_pso_data_to_client_short", (client,), court, b"" if ici else paquet(0x62, court, client), ici),
                             ("send_pso_data_to_client", (client,), long[:0x700], b"" if ici else paquet(0x6D, long[:0x700], client), ici)]
                for nom, args, bloc, fil, local in tout:
                    p.b.poke(TAMPON, bloc)
                    p.b.w32(NOTE, 0, 0, 0), p.b.w32(LOCAL, 0)
                    p(nom, TAMPON, *args)
                    n, ou, garde = struct.unpack("<III", p.b.peek(NOTE, 12))
                    if (n, ou, garde) != ((1, TAMPON, 1) if local else (0, 0, 0)) or p.b.r32(LOCAL):
                        yield f"{nom}{args}, client {moi} : {n} rejeu, garde {garde}, puis {p.b.r32(LOCAL)}"
                    if b"".join(d for _c, d in p.envoyes()) != (fil if relie else b""):
                        yield f"{nom}{args}, client {moi}, relié {relie} : octets partis faux"


def ouvrir_udp(p, clients):
    """Un TPacket par autre joueur, ouvert par le jeu ; rend {client: objet}."""
    for c in clients:
        p("TPacket_open_for_client", c)
    out, o = {}, p.b.r32(p.b.r32(PAQUETS) + 0x14)    # enfants de game_protocol_aux : premier +14, suivant +0C, numéro +06
    while o:
        out[int.from_bytes(p.b.peek(o + 6, 2), "little")] = o
        o = p.b.r32(o + 0xC)
    return out


def arrive_udp(p, o, octets):
    """Un datagramme pour le TPacket o : la pile demande un tampon, le remplit, puis prévient."""
    prise, info = p.b.peek(o + PRISE, 2), TAMPON + 0x1700
    p.b.poke(info, prise + bytes(0x16))
    p("TUdpSocket_on_recv", 0, info)
    tampon = p.b.r32(info + 0x14)
    p.b.poke(tampon, octets)
    p.b.poke(info + 8, struct.pack("<H", len(octets)))
    p("TUdpSocket_on_recv", 1, info)
    return tampon


@regle("RES-9")
def entre_pairs(j):
    """Voie UDP : chaque pair reçoit une fois tout ce qui a été mis en file, dans l'ordre ; la file pleine refuse un bloc entier."""
    rng = random.Random(23)
    for essai in range(4):
        a = Poste(j.neuve(), 0, sans_udp=0, faux={"dispatch_subcommand": 0})
        pairs = ouvrir_udp(a, (1, 2, 3))
        if sorted(pairs) != [1, 2, 3]:
            yield f"pairs ouverts : {sorted(pairs)}"
            return
        file, blocs = b"", []
        for k in range([3, 0, 40, 90][essai]):
            d = sous(rng.choice([0x40, 0x42, 0x0A, 0x75]), rng.randbytes(4 * rng.randrange(1, 12)))
            a.b.poke(TAMPON, d)
            a("send_or_dispatch_subcommand", TAMPON)
            if len(file) + len(d) <= 0x5B4:
                blocs.append((d[0], len(file)))
                file += d
        partis = []
        for _ in range(4):
            a("TGameProtocol_run_task", a.b.r32(JEU))
            partis += a.envoyes()
        if partis != ([(0x4121, file)] * 3 if file else []):
            yield f"essai {essai} : {[len(d) for _c, d in partis]} octets partis, attendu 3 fois {len(file)}"
        a("TGameProtocol_run_task", a.b.r32(JEU))
        if a.envoyes():
            yield f"essai {essai} : file envoyée deux fois"
        if not file:
            continue
        vrais = {n: traitant(j, n) for n in (0x40, 0x42, 0x0A, 0x75)}
        b = Poste(j.neuve(), 1, sans_udp=0, faux=dict.fromkeys(vrais.values(), 0))
        ou = arrive_udp(b, ouvrir_udp(b, (0,))[0], file)
        for tour in range(2):
            x = b("TGameProtocol_run_task", b.b.r32(JEU))
            vu = [(q[0], q[1] - ou) for q in x.journal if q[0] in vrais.values()]
            if vu != ([(vrais[n], o) for n, o in blocs] if not tour else []):
                yield f"essai {essai}, tour {tour} : {len(vu)} blocs livrés sur {len(blocs)}"


# ---- parties à plusieurs consoles --------------------------------------------------------------------------------------
P1P, OBJETS_N, OBJETS_T, VAGUES, COMPTEURS = 0x8C4EC4E0, 0x8C4ECDC8, 0x8C4ECDC4, 0x8C4ECDD4, 0x8C4ECE48
ENNEMIS, COFFRES, ENNEMIS_N, COFFRES_N, INTERRUPTEURS = 0x8C47F810, 0x8C47F80C, 0x8C47F818, 0x8C47F814, 0x8C473540
MONSTRE = ARENA + 0x3A000


def joueur(p, qui=None):
    return p.b.r32(JOUEURS + 4 * (p.moi if qui is None else qui))


def entrer(j, moi, faux=None, **k):
    """Poste dont le joueur local porte l'identifiant moi, dans la Forêt 1 ; la graine du jeu est commune."""
    p = Poste(j, moi, faux=faux, **k)
    p.b.w32(GRAINE, 0x31415926)
    if moi:                                          # le vidage a un joueur 0 : le jeu le détruit et en crée un autre
        o = p.b.r32(JOUEURS)
        p.b.figer()
        x = p.b.run(p.b.r32(p.b.r32(o + 0x18) + 8), (o, 1), pas=5000000, r15=E.SP)
        if x.issue != "retour":
            j.fautes.append(f"destruction du joueur : {x.issue}")
        p("TObjPlayer_create", moi, 0, p.b.r32(P1P))
    p.b.w32(joueur(p) + 0x37C, p.b.r32(ETAGE))
    p.b.figer()
    return p


def relayer(postes, coupes=None):
    """Le serveur : 60 à tous les autres, 62 et 6D au client visé. Recommence tant qu'une console répond."""
    n = 0
    for tour in range(20):
        file = [(a, d) for a in postes for _c, d in [(0, b"".join(x for _c, x in a.envoyes()))] if d]
        if not file:
            return n
        for a, d in file:
            while d:
                k, = struct.unpack_from("<H", d, 2)
                q, d = d[:k], d[k:]
                for b in postes:
                    if b is not a and (q[0] == 0x60 or q[0] in (0x62, 0x6D) and q[1] == b.moi):
                        b.recevoir(q, coupes)
                        n += 1
    a.j.fautes.append("les consoles se répondent sans fin")
    return n


def partie(j, n=2):
    """n consoles en partie, chacune avec tous les joueurs (créés par les 6x70 des autres)."""
    postes = [entrer(j.neuve() if k else j, k) for k in range(n)]
    for a in postes:
        for b in postes:
            if a is not b:
                a("send_player_data_6x70", b.moi)
                relayer(postes)
    return postes


def monde(p, joueurs):
    """Tout ce que les consoles d'une partie doivent avoir en commun."""
    b, r = p.b, p.b.r32
    n = struct.unpack("<18I", b.peek(r(OBJETS_N), 72))
    tables = struct.unpack("<18I", b.peek(r(OBJETS_T), 72))
    d = {"objets au sol": [b.peek(t, 0x24 * min(k, 0x60)).hex() for t, k in zip(tables, n)], "ordre des objets": b.peek(r(VAGUES), 36),
         "numéros d'objets": struct.unpack("<12I", b.peek(r(COMPTEURS), 48)), "états des ennemis": b.peek(r(ENNEMIS), 0xC * r(ENNEMIS_N)),
         "états des objets de carte": b.peek(r(COFFRES), 4 * r(COFFRES_N)), "drapeaux de quête": b.peek(DRAPEAUX, 0x200),
         "interrupteurs": b.peek(INTERRUPTEURS, 0x240)}
    for k in range(2):
        m = MONSTRE + 0x400 * k
        d[f"ennemi {k}, PV"] = struct.unpack("<h", b.peek(m + 0x330, 2))[0], r(m + 0x34)
        d[f"ennemi {k}, hasard"] = b.peek(m + 0x1D4, 0xE8)
    for q in joueurs:
        if not joueur(p, q):
            d[f"joueur {q}"] = None
            continue
        p("player_data_6x70_fill", joueur(p, q), TAMPON)
        f = bytearray(b.peek(TAMPON, 0x488))
        f[0xB0:0xB4] = bytes(4)                      # drapeaux propres à chaque console : joueur local ou non
        for k in range(min(f[0x13C], 30)):
            f[0x144 + 28 * k] &= 0xBF                # 40 : objet caché avec son porteur, refait à chaque image
        d[f"joueur {q}"] = bytes(f)
    return d


def ecarts(mondes):
    """Noms des états qui ne sont pas les mêmes partout."""
    return [k for k in mondes[0] if any(m[k] != mondes[0][k] for m in mondes[1:])]


def naissance(p):
    """Deux ennemis simples (TObjEnemy), créés par le jeu et inscrits dans sa liste, 500 PV."""
    b = p.b
    for k in range(2):
        m = MONSTRE + 0x400 * k
        p("TObjEnemy_ctor", m, b.r32(RACINE + 0x14))
        b.poke(TAMPON, struct.pack("<hhhHhhhh3f3I5fhh", 0x20 + k, 0, 0, 0x1020 + k, 3, 0, 0, 0, 10, 0, 20 * k, 0, 0, 0, *[0.0] * 5, 0, 0))
        p("TObjEnemy_init_from_enemy_entry", m, TAMPON)
        b.poke(m + 0x198, struct.pack("<h", 500)), b.poke(m + 0x330, struct.pack("<h", 500))
        p("entity_list_insert", m)
    b.figer()


def objet(p, d, ident=0xFFFFFFFF, meseta=0):
    """ItemData posé en mémoire ; rend son adresse."""
    p.b.poke(TAMPON + 0x800, bytes(d).ljust(12, b"\0") + struct.pack("<II", ident, meseta))
    return TAMPON + 0x800


def position(p, x, z):
    p.b.poke(TAMPON + 0x840, struct.pack("<3f", x, 0, z))
    return TAMPON + 0x840


def sac(p, q, code):
    """Identifiant du premier objet du joueur q dont les deux premiers octets sont code."""
    p("player_data_6x70_fill", joueur(p, q), TAMPON)
    f = p.b.peek(TAMPON, 0x488)
    for k in range(min(f[0x13C], 30)):
        o = f[0x140 + 28 * k:0x15C + 28 * k]
        if o[8:10] == bytes(code):
            return struct.unpack_from("<I", o, 20)[0]
    return 0


# ---- copie reçue de sa propre action ---------------------------------------------------------------------------------
GARDEES = bytes.fromhex("3E404243444546474B4C4D4852535556584E3F5E1B1C25262728292A2B2C2D2E2F30377A7B8182839B")   # 41 ; 6x49 à part
ETAT_AVANT = {0x1C: 0x1B, 0x2D: 0x2C, 0x7B: 0x7A, 0x82: 0x81}   # sous-commande qui annule l'effet d'une autre


def essais_garde(n):
    """Corps de sous-commandes plausibles pour n : petits nombres, flottants ronds, un identifiant d'objet de chaque joueur."""
    rng = random.Random(n)
    for k in range(4):
        c = b"".join(rng.choice([bytes(2), struct.pack("<H", rng.randrange(6)), struct.pack("<H", rng.randrange(1, 4))]) for _ in range(40))
        if k % 2 and n in b"\x25\x26\x27\x28\x29\x2A\x2B":
            c = struct.pack("<II", 0x10000 + 0x200000 * (k == 3) + rng.randrange(7), 1) + c
        if n in (0x2B, 0x5E) and k:                  # objet : un outil, une arme, des meseta
            c = bytes([[0, 3, 0, 4][k], [0, 0, 1, 0][k], 0, 0, 0, 1]).ljust(12, b"\0") + struct.pack("<II", 0x500000 + k, 50) + c
        yield sous(n, c if k else bytes(80), mots=[2, 3, 4, 20][k] if n not in (0x2B, 0x5E) else 7)


def effets_garde(postes):
    """{(numéro, essai, client, garde): (issue, octets écrits)} sur la console 1 d'une partie à deux."""
    p, out = postes[1], {}
    for client in (0, 1):
        p.b.poke(joueur(p, client) + 0x404, b"\2" * 0x13)        # des techniques à faire monter
    p.b.figer()
    j = p.j
    for n in GARDEES:
        for client in (0, 1):                        # ecrits se compare à l'état figé : l'état d'avant en fait partie
            p.b.poke(TAMPON, sous(ETAT_AVANT.get(n, 0x51), bytes(80), client=client))
            p.b.w32(LOCAL, 1)
            if n in ETAT_AVANT:
                j.b.run(traitant(j, ETAT_AVANT[n]), (TAMPON,), pas=400000, r15=E.SP)
                p.b.figer()
        for k, d in enumerate(essais_garde(n)):
            for client, garde in ((1, 0), (1, 1), (0, 0)):
                p.b.poke(TAMPON, d[:2] + struct.pack("<H", client) + d[4:])
                p.b.w32(LOCAL, garde)
                x = j.b.run(traitant(j, n), (TAMPON,), pas=400000, r15=E.SP)
                out[n, k, client, garde] = x.issue, ecrits(x)
    return out


@functools.lru_cache(None)
def gardes_origine():
    return effets_garde(partie(origine()))


@regle("RES-10")
def copie_recue(j):
    """40 sous-commandes ignorent la copie reçue de sa propre action, et agissent comme l'original en rejeu local ou venant d'un autre."""
    vus = effets_garde(partie(j))
    for (n, k, client, garde), vu in vus.items():
        if client == 1 and not garde and n != 0x37 and (vu[1] or vu[0] != "retour"):      # 37 pose son bit (8) même alors
            yield f"6x{n:02X}, essai {k} : la copie de sa propre action agit ({len(vu[1])} octets)"
        if vu != gardes_origine()[n, k, client, garde]:
            yield f"6x{n:02X}, essai {k}, client {client}, garde {garde} : effet différent de l'original"


# ---- sous-commandes envoyées par le jeu ------------------------------------------------------------------------------
@functools.lru_cache(None)
def expediteurs():
    """Fonctions dont le nom porte le numéro de la sous-commande envoyée : {adresse: nom}."""
    return {a: n for a, (n, _t) in sorted(functions().items()) if re.search("_6x[0-9A-F]{2}", n)
            and re.search("send|create|place_trap|drop_(enemy|box)|revive|teleport|_out_of_area|quest_npc", n)
            and not re.search("recv|from_6x70", n)}


def depart(p, nom, a, variantes):
    """{variante: octets partis} pour une fonction d'envoi, sur des arguments tirés par essais.py."""
    out, types = {}, E.signatures().get(a, ("", []))[1] or [""]
    for v in variantes:
        E.preparer(p.b, v)
        e = E.arguments(a, v)
        E.poser(p.b, e, v)
        args = list(e[0])
        if types[0].startswith("TObjPlayer") and v % 2 == 0:
            args[0] = joueur(p)
        x = p.b.run(a, args, e[1], pas=60000, r15=E.SP, ecrits=False)
        d = b"".join(d for _c, d in p.envoyes())
        out[v] = (x.issue, d)
    return out


def poste_departs(j):
    p = Poste(j, faux={"dispatch_subcommand": 0})
    p.b.figer()
    return p


@functools.lru_cache(None)
def departs_origine():
    """Essais où l'original envoie quelque chose, quatre par fonction au plus : {adresse: {variante: (issue, octets)}}."""
    p, out = poste_departs(origine()), {}
    for a, n in expediteurs().items():
        vus = {}
        for v in range(24):
            r = depart(p, n, a, [v])[v]
            if r[0] == "retour" and r[1]:
                vus[v] = r
            if len(vus) == 4:
                break
        if vus:
            out[a] = vus
    return out


def blocs_envoyes(d):
    """[(commande, sous-commande, taille du bloc, taille du paquet)] ; None si un en-tête est faux."""
    out = []
    while d:
        c, _f, n = struct.unpack_from("<BBH", d)
        if n < 8 or n % 4 or n > len(d):
            return None
        s, m = d[4], 4 * d[5] or struct.unpack_from("<I", d, 8)[0]
        if m != n - 4:
            return None
        out.append((c, s, m, n))
        d = d[n:]
    return out


@regle("RES-11")
def sous_commandes_envoyees(j):
    """Les fonctions 6xNN qui envoient : numéro de leur nom, taille du bloc = taille du paquet - 4, octets de l'original."""
    p = poste_departs(j)
    for a, bons in departs_origine().items():
        n = expediteurs()[a]
        num = {int(x, 16) for x in re.findall("6x([0-9A-F]{2})", n)}
        tous = set()
        for v, vu in depart(p, n, a, bons).items():
            b = blocs_envoyes(vu[1])
            if not b:
                yield f"{n} : paquet mal formé {vu[1][:12].hex()}"
                continue
            tous |= {s for _c, s, _m, _n in b}
            if vu != bons[v]:
                yield f"{n}, essai {v} : {vu[1][:16].hex()} au lieu de {bons[v][1][:16].hex()}"
        if not tous & num and num & {s for _i, d in bons.values() for _c, s, _m, _n in blocs_envoyes(d)}:
            yield f"{n} envoie {[f'6x{s:02X}' for s in sorted(tous)]}"


# ---- une partie à trois ------------------------------------------------------------------------------------------------
def brut(p, d):
    """Sous-commande envoyée telle quelle par le jeu : jouée ici, puis partie vers les autres."""
    p.b.poke(TAMPON + 0x900, d)
    return p("send_subcommand", TAMPON + 0x900)


def demande(p, d):
    """Sous-commande adressée au seul chef."""
    p.b.poke(TAMPON + 0x900, d)
    return p("send_to_leader_or_dispatch_offline", TAMPON + 0x900)


def frappe(p, k, degats):
    p("entity_subtract_hp", MONSTRE + 0x400 * k, degats)
    return p("TObjEnemy_send_state_update", MONSTRE + 0x400 * k, 0)


def au_sol(p, k=0, etage=1):
    """Identifiant du k-ième objet au sol."""
    t = p.b.r32(p.b.r32(OBJETS_T) + 4 * etage)
    return p.b.r32(t + 0x24 * k + 0x1C)


def butin(ennemi, espece=1):
    return struct.pack("<BBhffhh", 1, espece, ennemi, 9.0, 8.0, 3, 0)


SOL, ENN, CAI, NUM, VAG = "objets au sol", "états des ennemis", "états des objets de carte", "numéros d'objets", "ordre des objets"
XY = (flottant(5.0), flottant(6.0))
ACTIONS = [                                          # (console, action, ce qui doit changer chez tous)
    (0, "le chef frappe", lambda p: frappe(p, 0, 50), {ENN, "ennemi 0, PV"}),
    (1, "un autre frappe", lambda p: frappe(p, 0, 30), {ENN, "ennemi 0, PV"}),
    (2, "second ennemi", lambda p: frappe(p, 1, 500), {ENN, "ennemi 1, PV"}),
    (1, "drapeau de quête", lambda p: p("quest_flag_set_or_send", 0x55), {"drapeaux de quête"}),
    (2, "interrupteur", lambda p: p("evt_send_switch_set_6x05", 0x21), {"interrupteurs"}),
    (0, "interrupteur éteint", lambda p: p("evt_send_switch_clear_6x05", 0x21), {"interrupteurs"}),
    (0, "butin tiré par le chef", lambda p: p("drop_enemy_item_6x5F", 1, 0x20, 1, 3, fargs=XY), {SOL, VAG, ENN}),
    (1, "butin demandé au chef", lambda p: demande(p, sous(0x60, butin(0x30, 5))), {SOL, VAG, ENN}),
    (2, "butin demandé au chef", lambda p: demande(p, sous(0x60, butin(0x31, 5))), {SOL, VAG, ENN}),
    (2, "butin redemandé", lambda p: demande(p, sous(0x60, butin(0x31, 5))), set()),
    (1, "meseta posés", lambda p: p("item_drop_with_new_id", objet(p, [4], meseta=77), 1, position(p, 1, 2)), {SOL, VAG, NUM}),
    (2, "ramassage", lambda p: demande(p, sous(0x5A, struct.pack("<Ihh", au_sol(p), 1, 0), client=2)), {SOL, "joueur 2"}),
    (1, "ramassage d'un autre butin", lambda p: demande(p, sous(0x5A, struct.pack("<Ihh", au_sol(p), 1, 0), client=1)), {SOL, "joueur 1"}),
    (1, "ramassage d'un objet absent", lambda p: demande(p, sous(0x5A, struct.pack("<Ihh", 0x123456, 1, 0), client=1)), set()),
    (2, "achat", lambda p: p("item_buy_with_new_id", objet(p, [3, 0, 0, 0, 0, 2]), 2), {NUM, "joueur 2"}),
    (1, "blessure", lambda p: brut(p, sous(0x2F, struct.pack("<ihH", 0, 5, 1), client=1)), {"joueur 1"}),
    (1, "objet utilisé", lambda p: p("player_send_use_item_6x27", joueur(p), sac(p, 1, [3, 0])), {"joueur 1"}),
    (1, "objet lâché", lambda p: p("player_send_drop_item_6x2A", joueur(p), sac(p, 1, [1, 1]), position(p, 3, 4), 0),
     {SOL, VAG, "joueur 1"}),
    (2, "objet retiré", lambda p: p("player_send_unequip_item", joueur(p), sac(p, 2, [0, 6]), 0), {"joueur 2"}),
    (2, "objet équipé", lambda p: p("player_send_equip_item", joueur(p), sac(p, 2, [0, 6]), 0), {"joueur 2"}),
    (2, "objet jeté", lambda p: p("player_send_delete_item_6x29", joueur(p), sac(p, 2, [3, 0]), 1), {"joueur 2"}),
    (0, "niveau gagné", lambda p: brut(p, sous(0x30, struct.pack("<8H", 40, 41, 42, 43, 44, 45, 9, 0), client=0)), {"joueur 0"}),
    (0, "changement d'étage", lambda p: brut(p, sous(0x1F, struct.pack("<I", 2), client=0)), {"joueur 0"}),
]


def jouer(postes, qui, action):
    """Une action sur une console ; le serveur porte ce qui en sort."""
    a = postes[qui]
    for p in postes:
        p.b.w32(E.SP, 1)                             # cinquième argument : zone du butin
    x = action(a)
    relayer(postes)
    return x


def derouler(j):
    """[(nom, état commun)] après chaque action, puis les écarts entre consoles."""
    postes = partie(j, 3)
    for p in postes:
        naissance(p)
    out, bruits = [], []
    for nom, action in [("départ", None)] + [(n, (q, f)) for q, n, f, _c in ACTIONS]:
        if action:
            x = jouer(postes, *action)
            if x.issue != "retour":
                bruits.append(f"{nom} : {x.issue}")
        m = [monde(p, range(3)) for p in postes]
        if ecarts(m):
            bruits.append(f"{nom} : les consoles diffèrent ({', '.join(ecarts(m))})")
        out.append((nom, m[0]))
    return out, bruits


@functools.lru_cache(None)
def deroule_origine():
    return derouler(origine())


@regle("RES-12")
def partie_a_trois(j):
    """Trois consoles jouent ensemble : après chaque action tout le monde voit le même monde, celui de l'original."""
    etapes, bruits = derouler(j)
    yield from bruits
    for (_n, avant), (nom, apres), (*_r, want), (_m, bon) in zip(etapes, etapes[1:], ACTIONS, deroule_origine()[0][1:]):
        change = set(ecarts([avant, apres]))
        if change != want:
            yield f"{nom} : change {sorted(change)}, attendu {sorted(want)}"
        if ecarts([apres, bon]):
            yield f"{nom} : {', '.join(ecarts([apres, bon]))} : pas comme l'original"


def suite_du_monde(graine, n=60):
    """Sous-commandes valables tirées au hasard, qui touchent tout ce que les consoles partagent."""
    rng, out, idents = random.Random(graine), [], []
    for _ in range(n):
        k, e = rng.choice([0x0A, 0x05, 0x75, 0x5F, 0x5D, 0x59, 0x63, 0x2F, 0x5E]), rng.randrange(2)
        if k == 0x0A:
            d = sous(k, struct.pack("<HhI", 0x20 + e, rng.randrange(520), rng.choice([0, 0x800, 0x7C5])), client=0x1020 + e)
        elif k == 0x05:
            d = sous(k, struct.pack("<IHBB", 0, rng.randrange(0x100), rng.randrange(18), rng.choice([0, 1, 1])), client=0xFFFF)
        elif k == 0x75:
            d = sous(k, struct.pack("<HH", rng.randrange(0x400), rng.randrange(2)))
        elif k == 0x5F:
            idents.append(0x6010000 + len(out))
            d = sous(k, struct.pack("<BBHffHH", rng.randrange(1, 3), rng.randrange(1, 3), rng.randrange(0x100),
                                    rng.uniform(-99, 99), 7.0, 3, 0)
                     + bytes([rng.choice([0, 1]), 1, rng.randrange(1, 3), *bytes(9)]) + struct.pack("<III", idents[-1], 0, 2))
        elif k == 0x5D:
            idents.append(0x6010000 + len(out))
            d = sous(k, struct.pack("<IffI", 1, 4.0, rng.uniform(-99, 99), 0) + bytes([3, rng.randrange(3), *bytes(3), 1]).ljust(12, b"\0")
                     + struct.pack("<III", idents[-1], 0, 0), client=0)
        elif k in (0x59, 0x63):
            i = rng.choice(idents or [1])
            d = sous(k, struct.pack("<HhI", e, 1, i) if k == 0x59 else struct.pack("<Ihh", i, 1, 0), client=e)
        elif k == 0x2F:
            d = sous(k, struct.pack("<ihH", rng.randrange(2), rng.randrange(1, 29), e), client=e)
        else:
            d = sous(k, bytes([3, 0, 0, 0, 0, 1]).ljust(12, b"\0") + struct.pack("<II", 0x210100 + len(out), 0), client=e)
        if k in (0x5F, 0x5D) and rng.random() < 0.3:  # forme courte de la version 1 : un mot de moins
            d = bytes([k, d[1] - 1]) + d[2:-4]
        out.append(d)
    return out


def recevoir_suites(j):
    """(monde après chaque suite, fautes) ; la deuxième suite est jouée en Ultime."""
    mondes, bruits = [], []
    postes = [entrer(j.neuve(), k) for k in (2, 3)]
    tiers = entrer(j.neuve(), 0), entrer(j.neuve(), 1)
    for a in tiers:
        for b in postes:
            a("send_player_data_6x70", b.moi)
            relayer([a, b])
    for p in postes:
        naissance(p)
        for k in (2, 3):
            p.b.w32(JOUEURS + 4 * k, 0)              # les deux témoins ne se voient pas : seul le monde commun compte
        p.b.figer()
    avant = monde(postes[0], (0, 1))
    for graine in range(3):
        rng, blocs = random.Random(graine), suite_du_monde(graine)
        for p in postes:
            p.b.w32(DIFF, 3 if graine == 1 else 0)
        for d in blocs:
            postes[0].recevoir(paquet(0x60, d))
        flux, i = b"", 0
        while i < len(blocs):
            k = rng.randrange(1, 9)
            flux += paquet(rng.choice([0x60, 0x62, 0x6C, 0x6D]), b"".join(blocs[i:i + k]))
            i += k
        postes[1].recevoir(flux, (4 * rng.randrange(1, 60) for _ in range(5000)))
        m = [monde(p, (0, 1)) for p in postes]
        for x in m:
            x[NUM] = x[NUM][:2]                      # chaque console tient aussi les numéros de son propre joueur
        if ecarts(m):
            bruits.append(f"suite {graine} : {', '.join(ecarts(m))} différents")
        inchanges = {k for k in m[0] if k not in ecarts([avant, m[0]])} - {NUM, "joueur 1", "ennemi 0, hasard", "ennemi 1, hasard"}
        if inchanges:
            bruits.append(f"suite {graine} : sans effet sur {', '.join(sorted(inchanges))}")
        avant = m[0]
        mondes.append(m[0])
    return mondes, bruits


@functools.lru_cache(None)
def suites_origine():
    return recevoir_suites(origine())[0]


@regle("RES-13")
def meme_suite(j):
    """Deux consoles qui reçoivent la même suite, paquet par paquet ou groupée et coupée n'importe où, ont le même monde : celui de l'original."""
    mondes, bruits = recevoir_suites(j)
    yield from bruits
    for k, (vu, bon) in enumerate(zip(mondes, suites_origine())):
        if ecarts([vu, bon]):
            yield f"suite {k} : {', '.join(ecarts([vu, bon]))} : pas comme l'original"


@regle("RES-14")
def arrivee(j):
    """Un joueur qui arrive reçoit du chef le monde entier : ennemis, objets de carte, objets au sol, drapeaux ; il a alors le même."""
    a = entrer(j, 0)
    naissance(a)
    for d in suite_du_monde(5, 80):
        a.recevoir(paquet(0x60, d))
    a("item_drop_with_new_id", objet(a, [4], meseta=77), 1, position(a, 1, 2))
    a.b.w32(ENNEMIS_N, 0x80), a.b.w32(COFFRES_N, 0x200)                # une petite carte : la compression est longue
    a.envoyes()
    b = entrer(j.neuve(), 1)
    for nom, num in (("send_enemy_states_6x6B", 0x6B), ("send_object_states_6x6C", 0x6C), ("send_item_states_6x6D", 0x6D),
                     ("send_set_flags_6x6E", 0x6E), ("send_quest_flags_6x6F", 0x6F)):
        a(nom, 1, pas=20000000)
        d = b"".join(d for _c, d in a.envoyes())
        if not d or d[0] not in (0x6D, 0x62) or d[1] != 1 or d[4] != num or struct.unpack_from("<H", d, 2)[0] != len(d) or len(d) % 4:
            yield f"{nom} : en-tête {d[:8].hex()}"
            continue
        b.recevoir(d)
    m = [monde(p, ()) for p in (a, b)]
    for x in m:                                      # défaut d'origine : 8C01ACFC oublie son en-tête, les 8 derniers octets ne partent pas
        x["interrupteurs"] = x["interrupteurs"][:0x238]
    for k in (SOL, VAG, NUM, ENN, CAI, "drapeaux de quête", "interrupteurs"):
        if m[0][k] != m[1][k]:
            yield f"{k} : différents chez celui qui arrive"


# ---- défauts d'origine, nommés ---------------------------------------------------------------------------------------
DEFAUTS = {                                          # nom : paquets aux bornes et juste au-delà
    "sub6x02/03 (8C0370F8, 8C037164) : identifiant de client non borné":
        [sous(n, bytes(range(1, 21)), client=c) for n in (2, 3) for c in (4, 12, 255)],
    "sub6x0A (8C012EFC) : lit avant de borner, test signé":
        [sous(0x0A, struct.pack("<HhI", i, 1, 0)) for i in (0xB4F, 0xB50, 0x7FFF, 0xFFFF)],
    "sub6x5F (8C1953B0) : lit avant de borner, test signé":
        [sous(0x5F, struct.pack("<BBHffHH", 1, s, i, 0, 0, 0, 0) + bytes(12) + struct.pack("<III", 1, 0, 2))
         for s, m in ((1, 0xB4F), (2, 0xB9F)) for i in (m, m + 1, 0x7FFF, 0xFFFF)],
}


def hors_bornes(j):
    """{(défaut, cas): octets écrits} pour des valeurs juste à côté des bornes, et dans les bornes pour 6x02 et 6x03."""
    out, p = {}, entrer(j, 0)
    p.b.figer()
    permis = {"6x02/03": [sous(n, bytes(range(1, 21)), client=c) for n in (2, 3) for c in range(4)]}
    for nom, cas in (DEFAUTS | permis).items():
        for k, d in enumerate(cas):
            p.b.poke(TAMPON, d)
            x = p.b.run(traitant(j, d[0]), (TAMPON,), pas=400000, r15=E.SP)
            out[nom, k] = ecrits(x)
    p = poste_effets(j)
    for cmd, places in COPIES.items():
        p.b.poke(p.p + 0x3120, paquet(cmd, b"\1" * 0x13FC, places + 1))
        x = p.j("TProtocol_handle_command", p.p, p.p + 0x3120, pas=300000)
        out[f"cmd_{cmd:02X} : nombre d'entrées non borné ({places} places)", 0] = {
            a: v for a, v in ecrits(x).items() if not COMMANDES <= a < COMMANDES + 0x3E0}
    return out


@functools.lru_cache(None)
def hors_bornes_origine():
    return hors_bornes(origine())


@regle("RES-15")
def defauts_connus(j):
    """Les défauts de bornes d'origine, nommés un par un, ne s'aggravent pas : rien d'écrit de plus que l'original."""
    for (nom, k), vu in hors_bornes(j).items():
        bon = hors_bornes_origine()[nom, k]
        de_plus = vu.keys() - bon.keys()
        if de_plus:
            yield f"{nom}, cas {k} : {len(de_plus)} octets de plus, dont {min(de_plus):08X}"
        if nom == "6x02/03" and vu != bon:
            yield f"6x{2 + k // 4:02X}, client {k % 4} : effet différent de l'original"
