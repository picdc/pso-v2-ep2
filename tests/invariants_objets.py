"""Invariants des objets (phase 160, lot 3) : sac, banque, équipement, boutiques, tekker, mags, butin.

Le vidage contient un joueur vivant en ville (RAmar, niveau 1, 7 objets), ItemPMT, les tables des trois boutiques et
du tekker, et celles du butin (Normal, section 9). Les vraies fonctions tournent donc sur de vrais objets : on crée un
objet, le joueur le ramasse, s'en équipe, le jette. Les modèles Python viennent de la lecture du code ; les tables de
valeurs sont relues en mémoire, jamais recopiées. Voir docs/dc/271-invariants-objets.md."""
import functools
import random
import struct

import essais as E
from banc import ARENA, en_flottant, flottant
from invariants import TAMPON, noms, regle as regle_brute
from invariants_sauvegarde import BANQUE_M, BANQUE_N, PART2P, banque_de, origine

PMT, GENERATEUR, TABLE_OBJETS, TABLE_N = 0x8C4EB5A4, 0x8C4EB5A8, 0x8C4794F8, 0x8C4794EC
EN_QUETE, DEFI, TRICHEUR, REGLES_COMBAT = 0x8C4ED300, 0x8C527F40, 0x8C4EBD54, 0x8C42D95C
DELTAS, GROUPES_SECTION = 0x8C292F10, 0x8C3288E8      # tekker_delta_values, section_favored_group
JUGE, JUGE_DELTA = 0x8C4ECFA0, 0x8C4ECFA8
SECTION, NIVEAU, DIFFICULTE = 0x8C4ED0A0, 0x8C4ED0A4, 0x8C4ED0A8                     # paramètres des boutiques
FAUX, SORTIE, VIDE = ARENA + 0x8000, ARENA + 0x10000, 0xFFFFFFFF
SAC_MAX, PILE, MESETA_MAX = 30, 10, 999999
CLASSES = (0x25, 0x2A, 0x31, 0x45, 0x51, 0x52, 0x86, 0x89, 0x8A)                     # métier, race, sexe des 9 classes
MAG_STATS = 0x1E4                                    # TItemMag : iq, synchro, def, pow, dex, mind (s16), puis 3 octets


class Arret(Exception):
    """Une fonction n'est pas revenue : la suite de la règle n'a plus de sens."""


def regle(ident):
    """Comme invariants.regle ; une règle que le code abîmé fait dérailler s'arrête là, avec une faute."""
    def pose(f):
        @functools.wraps(f)
        def g(j):
            try:
                yield from f(j)
            except Arret:
                pass                                 # déjà dans j.fautes
            except (IndexError, KeyError, ValueError, TypeError, ZeroDivisionError, OverflowError, struct.error, StopIteration) as e:
                yield f"données illisibles : {e!r}"
        return regle_brute(ident)(g)
    return pose


def objet(*octets, ident=VIDE, data2=0):
    return bytes(octets).ljust(12, b"\0") + struct.pack("<II", ident, data2 & VIDE)


def s8(x):
    return (x & 0xFF) - 2 * (x & 0x80)


class Jeu:
    """Enchaîne des fonctions du jeu sans remettre la mémoire en place ; mêmes fautes qu'Appel."""

    def __init__(self, j):
        self.j, self.b = j, j.b
        self.joueur = self.r("get_player_by_id", 0)

    def __call__(self, nom, *args, fargs=(), pas=3 * 10**6):
        a = noms()[nom] if isinstance(nom, str) else nom
        if len(args) > 4:
            self.b.w32(E.SP, *args[4:])
        x = self.b.run(a, args[:4], fargs, pas=pas, r15=E.SP, suite=True, ecrits=False)
        if x.issue != "retour":
            self.j.fautes.append(f"{nom} : {x.issue} en {x.ou:08X}")
            raise Arret
        if E.conserve(x):
            self.j.fautes.append(f"{nom} : registres perdus {E.conserve(x)}")
        return x

    def r(self, nom, *args, **k):
        return self(nom, *args, **k).r[0]

    def depart(self):
        """Revient à l'état de départ (ce qui a été posé par poke reste)."""
        self.b.run(noms()["get_player_by_id"], (0,), r15=E.SP, ecrits=False)

    def l16(self, a, n=1, signe=True):
        v = struct.unpack(f"<{n}{'h' if signe else 'H'}", self.b.peek(a, 2 * n))
        return v if n > 1 else v[0]

    def methode(self, o, slot):
        return self.b.r32(self.b.r32(o + 0x18) + 8 + 4 * slot)

    # sac du joueur
    @property
    def sac_n(self):
        return self.l16(self.b.r32(self.joueur + 0xBC8) + 0x20)

    def image(self):
        """Fin d'image pour le sac : les entrées retirées y restent jusque-là (d'origine, voir le doc 271)."""
        self("TObject_run_tasks", self.b.r32(self.b.r32(self.joueur + 0xBC8) + 0x1AC))

    def sac(self):
        """[(état, drapeaux, ItemData)] : ce que le jeu sauve et envoie."""
        n = self.r("TPlyItem_export_inventory", self.b.r32(self.joueur + 0xBC8), SORTIE)
        d = self.b.peek(SORTIE, 0x1C * min(n, 64))
        return [(d[k], struct.unpack_from("<I", d, k + 4)[0], d[k + 8:k + 28]) for k in range(0, len(d), 0x1C)]

    def creer(self, d):
        self.b.poke(TAMPON, d)
        return self.r("item_create_from_item_data", TAMPON)

    def ramasser(self, o):
        return self.r("TObjPlayer_pick_up_item", self.joueur, o)

    def recevoir(self, d):
        """Par le réseau (sous-commande 6x2B), comme une quête ou la banque."""
        self.b.poke(TAMPON, d)
        self("player_create_inventory_item", self.joueur, TAMPON)

    def accepte(self, d):
        self.b.poke(TAMPON, d)
        return self.r("player_can_receive_item", self.joueur, TAMPON), self.r("player_get_room_for_item", self.joueur, TAMPON)

    def lire(self, o):
        """ItemData reconstruit depuis l'objet vivant (méthode 31)."""
        self(self.methode(o, 31), o, SORTIE)
        return self.b.peek(SORTIE, 20)

    def oter(self, ident, n=1):
        self("TPlyItem_consume_item_by_id", self.b.r32(self.joueur + 0xBC8), self.joueur, ident, n)
        self.image()

    def jeter(self, ident, n=1):
        self.b.poke(ARENA + 0x9000, self.b.peek(self.joueur + 0x38, 12))
        r = self.r("TPlyItem_drop_item_to_floor", self.b.r32(self.joueur + 0xBC8), self.joueur, ident, ARENA + 0x9000, n, 0)
        self.image()
        return r

    def vider(self):
        for _e, _f, d in self.sac():
            self.oter(struct.unpack_from("<I", d, 12)[0], 99)

    def nu(self):
        """Retire tout ce que le joueur porte."""
        for k in range(13):
            if o := self.b.r32(self.joueur + 0xBCC + 4 * k):
                self("player_on_item_unequipped", self.joueur, o)

    @property
    def meseta(self):
        return self.b.r32(self.b.r32(self.joueur + 0x184) + 0x20)

    @meseta.setter
    def meseta(self, v):
        self.b.w32(self.b.r32(self.joueur + 0x184) + 0x20, v)

    def classe(self, c):
        self.b.poke(self.joueur + 0x815, bytes([c]))
        self.b.w32(self.joueur + 0x818, CLASSES[c])


class Pmt:
    """ItemPMT en mémoire : nombres d'objets et fiches."""

    def __init__(self, b):
        self.b = b
        self.t = [b.r32(b.r32(PMT) + 4 * k) for k in range(17)]
        self.codes = {}
        for g in range(1, 0x89):
            self._table((0, g), self.t[1] + 8 * g, 0x18)
        for g in (1, 2):
            self._table((1, g), self.t[2] + 8 * g - 8, 0x18)
        self._table((1, 3), self.t[3], 0x0C)
        for g in range(15):
            if g != 2:
                self._table((3, g), self.t[4] + 8 * g, 0x10)
        n, a = b.r32(self.t[5]), b.r32(self.t[5] + 4)
        self.mags = [b.peek(a + 0x14 * k, 0x14) for k in range(n)]

    def _table(self, code, a, taille):
        n, t = self.b.r32(a), self.b.r32(a + 4)
        for k in range(n):
            self.codes[(*code, k)] = self.b.peek(t + taille * k, taille)

    def existe(self, d):
        if d[0] == 2:
            return d[1] < len(self.mags)
        if d[0] == 3 and d[1] == 2:
            return d[2] < 30 and d[4] < 19
        return d[0] == 4 or tuple(d[:3]) in self.codes

    def fiche(self, d):
        return self.codes[tuple(d[:3])]


@functools.lru_cache(None)
def pmt():
    """Tables du vidage d'origine : elles ne sont pas dans l'exécutable."""
    from banc import Banc
    return Pmt(Banc())


def au_hasard(rng, code):
    """Un objet possible en jeu, de ce code."""
    if code[0] == 0:
        bonus = [(rng.randrange(1, 6), rng.choice([5, 25, 60, 0xF6])) for _ in range(3)]
        return objet(*code, rng.randrange(pmt().fiche(code)[0x10] + 1), 0 if pmt().fiche(code)[0x12] else rng.randrange(41),
                     0, *[x for p in bonus for x in p])
    if code[:2] == (1, 3):
        return objet(*code, 0, 0, 0, *struct.pack("<h", rng.choice([-2, 0, 3])))
    if code[0] == 1:
        return objet(*code, 0, 0, rng.randrange(5) if code[1] == 1 else 0, rng.randrange(5), 0, rng.randrange(5))
    return objet(*code, 0, 0, rng.randrange(1, PILE + 1) if empilable(code) else 0)


def empilable(code):
    return code[0] == 4 or code[0] == 3 and code[1] < 9 and code[1] != 2


# ---- sac -------------------------------------------------------------------------------------------------------
@regle("SAC-1")
def sac_trente(j):
    """Le sac se remplit un par un jusqu'à 30 ; le 31e est refusé partout et ne change rien."""
    g = Jeu(j)
    avant = g.sac()
    for n in range(len(avant), SAC_MAX):
        d = objet(0, 1 + n % 12, n % 3)
        if g.accepte(d) != (1, 1):
            yield f"{n} objets : place refusée"
        g.recevoir(d)
        s = g.sac()
        if len(s) != n + 1 or g.sac_n != n + 1 or s[:n] != avant or s[n][2][:12] != d[:12] or s[n][0] != 1:
            yield f"{n} objets : le sac en a {len(s)}, compteur {g.sac_n}"
            return
        avant = s
    ids = [d[12:16] for _e, _f, d in avant]
    if len(set(ids)) != SAC_MAX:
        yield "deux objets du sac ont le même identifiant"
    for d in (objet(0, 1), objet(1, 1), objet(1, 3), objet(2, 0), objet(3, 2), objet(3, 9), objet(3, 3, 0, 0, 0, 1)):
        o = g.creer(d)
        if g.accepte(d) != (0, 0) or not o or g.ramasser(o) or g.sac() != avant or g.sac_n != SAC_MAX:
            yield f"sac plein : {d[:3].hex()} accepté"
    pile = next(d for _e, _f, d in avant if d[:2] == b"\3\0")                        # une pile entamée reste ouverte
    if g.accepte(objet(*pile[:5], 1)) != (1, PILE - pile[5]) or not g.ramasser(g.creer(objet(*pile[:5], 1))) == 0 \
            or g.sac_n != SAC_MAX or sum(d[5] for _e, _f, d in g.sac() if d[:3] == pile[:3]) != pile[5] + 1:
        yield "sac plein : pile entamée refusée"
    g.depart()
    if g.accepte(objet(3, 1, 2, 0, 0, 10)) != (1, PILE) or g.accepte(objet(3, 10, 0)) != (1, 1):
        yield "place libre : outil refusé"
    for _ in range(SAC_MAX - g.sac_n):
        g.ramasser(g.creer(objet(0, 1)))
    for m in (0, MESETA_MAX - 1, MESETA_MAX):        # le meseta ne prend pas de place
        g.meseta = m
        if g.accepte(objet(4, data2=5))[0] != (m < MESETA_MAX):
            yield f"meseta porté {m} : ramassage {'refusé' if m < MESETA_MAX else 'accepté'}"
        g.ramasser(g.creer(objet(4, data2=5)))
        if g.meseta != min(MESETA_MAX, m + 5) or g.sac_n != SAC_MAX:
            yield f"meseta porté {m}, 5 ramassés : {g.meseta}"


@regle("SAC-2")
def sac_piles(j):
    """Une pile ne dépasse jamais 10 : un ajout trop grand est refusé en entier."""
    g = Jeu(j)
    outils = [c for c in pmt().codes if empilable(c)]
    for k, code in enumerate(outils):
        for a in range(1, PILE + 1):
            g.depart()                               # la mémoire des objets détruits n'est rendue qu'en fin d'image
            g.vider()
            for n in (range(1, PILE + 1) if k == 0 else (1, PILE - a, PILE + 1 - a)):
                if not n:
                    continue
                o = g.creer(objet(*code, 0, 0, a))
                g.ramasser(o)
                d = objet(*code, 0, 0, n)
                tient = a + n <= PILE
                if g.accepte(d) != (tient, PILE - a if tient else 0):
                    yield f"pile de {a}, {n} de plus : {g.accepte(d)}"
                g.ramasser(g.creer(d))
                s = g.sac()
                if len(s) != 1 or g.sac_n != 1 or s[0][2][5] != (a + n if tient else a) or s[0][2][:3] != bytes(code):
                    yield f"pile de {a}, {n} de plus : {[x[2][:6].hex() for x in s]}"
                total, ident = s[0][2][5], struct.unpack_from("<I", s[0][2], 12)[0]
                if n < total:                        # en consommer une partie, puis le reste
                    g.oter(ident, n)
                    s = g.sac()
                    if len(s) != 1 or s[0][2][5] != total - n:
                        yield f"pile de {total}, {n} consommés : {[x[2][5] for x in s]}"
                g.oter(ident, total)
                if g.sac() or g.sac_n:
                    yield f"pile de {total} consommée : le sac n'est pas vide"


def un_de_chaque(rng, n):
    codes = sorted(pmt().codes)
    return [codes[0]] + rng.sample(codes, n)


@regle("SAC-3")
def ramasser_jeter(j):
    """Ramasser puis jeter rend le même sac ; l'objet garde ses octets, et le sac les rend tels quels."""
    g, rng = Jeu(j), random.Random(21)
    avant = g.sac()
    for code in un_de_chaque(rng, 90) + [(3, 2, t) for t in (0, 14, 29)]:
        g.depart()
        if empilable(code) and code[1] < 2 and code[2] == 0:
            continue                                 # le joueur en a déjà : voir SAC-2
        d = bytearray(au_hasard(rng, code) if code[:2] != (3, 2) else objet(*code, 0, rng.randrange(19)))
        struct.pack_into("<I", d, 12, 0x00050000 + rng.randrange(1 << 16))
        d, ident = bytes(d), struct.unpack_from("<I", d, 12)[0]
        o = g.creer(d)
        if not o or not g.ramasser(o):
            yield f"{d.hex()} : pas ramassé"
            continue
        s = g.sac()
        if s[:-1] != avant or s[-1][2] != d or s[-1][0] != 1:
            yield f"{d.hex()} : dans le sac {s[-1][2].hex()}"
        n = d[5] if empilable(code) else 1
        if not g.jeter(ident, n) or g.sac() != avant or g.sac_n != len(avant):
            yield f"{d.hex()} : jeté, le sac a changé"
        if g.lire(o) != d or g.l16(o + 0xE4) != 0 or g.l16(o + 0xE6, signe=False) != 0xFFFF:
            yield f"{d.hex()} : au sol {g.lire(o).hex()}, état {g.l16(o + 0xE4)}, porteur {g.l16(o + 0xE6)}"
        if g.r("get_item_by_id", ident) != o:
            yield f"{d.hex()} : introuvable au sol"
    pile, arme = 0x10002, 0x10005                    # objets du vidage : 5 Monomate, le Handgun en main
    for n, reste in ((2, 3), (4, 1), (5, 0), (9, 0), (-1, 5)):
        g.depart()
        r, s = g.jeter(pile, n), {d[12:16]: d[5] for _e, _f, d in g.sac()}
        if r != (n >= 0) or s.get(struct.pack("<I", pile), 0) != reste or g.sac_n != len(avant) - (not reste) or len(s) != g.sac_n:
            yield f"5 Monomate, {n} jetés : rend {r}, sac {s}"
    g.depart()
    main = g.joueur + 0xBCC + 24
    if not g.b.r32(main) or not g.jeter(arme) or g.b.r32(main) or g.sac_n != len(avant) - 1 or g.jeter(0x777) or \
            g.sac_n != len(avant) - 1:
        yield "arme en main jetée : toujours en main"


@regle("SAC-4")
def sac_trie(j):
    """Trier ou échanger ne fait que changer l'ordre : mêmes objets, mêmes états."""
    g, rng = Jeu(j), random.Random(22)
    for code in un_de_chaque(rng, 21):
        o = g.creer(au_hasard(rng, code))
        if not g.ramasser(o):
            g("TItem_discard", o)
    sac = g.b.r32(g.joueur + 0xBC8)
    for _ in range(8):
        avant = g.sac()
        a, b = rng.sample(range(len(avant)), 2)
        g("TPlyItem_swap_items", sac, *[struct.unpack_from("<I", avant[k][2], 12)[0] for k in (a, b)])
        voulu = list(avant)
        voulu[a], voulu[b] = avant[b], avant[a]
        if g.sac() != voulu:
            yield f"échange des places {a} et {b} : ordre faux"

    def cle(x):
        e, _f, d = x
        return d[0], d[1] if d[0] == 1 else 0, e != 2, 0 if d[0] == 1 else d[1]
    if g.r("TPlyItem_build_sort_array", sac) != 1 or g.sac() != sorted(voulu, key=cle):
        yield "tri : objets changés, ou mal rangés"


@regle("TABOBJ-1")
def table_des_objets(j):
    """La table des objets vivants reste triée par identifiant, sans doublon ; on y retrouve chaque objet."""
    g, rng = Jeu(j), random.Random(23)
    vivants = {}
    for k in range(g.b.r32(TABLE_N)):
        o = g.b.r32(TABLE_OBJETS + 4 * k)
        vivants[g.b.r32(o + 0xE8)] = o
    for k in range(60):
        o, ident = FAUX + 0x100 * k, rng.choice([0, 5, 0x10003, 0x06010000 + k, rng.randrange(1 << 27)])
        g.b.w32(o + 0xE8, ident)
        g("item_table_insert", o)
        vivants.setdefault(ident, o)                 # un identifiant déjà pris : le second n'entre pas
        if k % 3 == 2:
            mort = rng.choice(sorted(vivants))
            g("item_table_remove", vivants.pop(mort))
            if g.r("get_item_by_id", mort):
                yield f"{mort:X} : encore trouvé après retrait"
        n = g.b.r32(TABLE_N)
        t = struct.unpack(f"<{n}I", g.b.peek(TABLE_OBJETS, 4 * n)) if n else ()
        if list(t) != [vivants[i] for i in sorted(vivants)] or g.b.r32(TABLE_OBJETS + 4 * n):
            yield f"après {k + 1} objets : table fausse"
            return
    for i, o in vivants.items():
        if g.r("get_item_by_id", i) != o or (i + 1 not in vivants and g.r("get_item_by_id", i + 1)):
            yield f"{i:X} : mal retrouvé"
    g.b.w32(FAUX + 0xE8, VIDE)
    if g.r("item_table_insert", FAUX) != VIDE or g.b.r32(TABLE_N) != len(vivants):
        yield "identifiant -1 accepté"


# ---- banque ----------------------------------------------------------------------------------------------------
class Banque:
    """Modèle : 60 places, 200 depuis la phase 297 (ItemData, quantité) ou None."""

    def __init__(self, g):
        self.g, (self.a, self.places) = g, banque_de(g.j)
        self.m = [None] * self.places
        g("bank_clear")

    def place(self, d):
        """Ce que la fenêtre de dépôt permet (8C15BCB0)."""
        if not (empilable(d) and d[0] == 3):
            return int(None in self.m)
        n = next((x[1] for x in self.m if x and x[0][:3] == d[:3]), 0)
        return PILE - n if n or None in self.m else 0

    def deposer(self, d, n):
        pile = next((k for k, x in enumerate(self.m) if x and x[0][:3] == d[:3]), None) if empilable(d) else None
        if pile is not None:
            self.m[pile] = self.m[pile][0], self.m[pile][1] + n
        elif None in self.m:
            self.m[self.m.index(None)] = d, n if empilable(d) else 1
        else:
            return 0
        return 1

    def retirer(self, k, n):
        d, q = self.m[k]
        self.m[k] = (d, q - n) if empilable(d) and q > n else None

    def octets(self):
        """Table, nombre et meseta."""
        return self.g.b.peek(self.a, 24 * self.places) + self.g.b.peek(BANQUE_N, 8)

    def reposer(self, o):
        self.g.b.poke(self.a, o[:-8]), self.g.b.poke(BANQUE_N, o[-8:])

    def egale(self):
        b = self.g.b
        vide = objet() + bytes(4)
        voulu = b"".join(x[0] + struct.pack("<HH", x[1], 1) if x else vide for x in self.m)
        return b.peek(self.a, len(voulu)) == voulu and b.r32(BANQUE_N) == sum(x is not None for x in self.m)


@regle("BANQUE-2")
def banque_objets(j):
    """Déposer et retirer au hasard : 60 objets au plus (200 depuis la phase 297), piles de 10, rien de perdu ; un retrait défait un dépôt."""
    g, rng = Jeu(j), random.Random(24)
    q, codes = Banque(g), sorted(pmt().codes)
    outils = [c for c in codes if empilable(c)]
    for k in range(260):
        if rng.random() < (0.85 if k < 150 else 0.4) or not any(q.m):
            d = au_hasard(rng, rng.choice(outils if rng.random() < 0.4 else codes))
            if empilable(d):
                d = d[:5] + b"\1" + d[6:]
            d = d[:12] + struct.pack("<I", k) + d[16:]
            g.b.poke(TAMPON, d)
            place = g.r("bank_get_deposit_capacity", TAMPON) if empilable(d) else g.r("bank_has_free_slot")
            if place != q.place(d):
                yield f"dépôt {d[:6].hex()} : {place} places, attendu {q.place(d)}"
            n = rng.randrange(1, place + 1) if place else 1
            if not place and empilable(d) and None in q.m:
                continue                             # pile pleine : la fenêtre ne dépose rien
            avant = q.octets()
            if (r := g.r("bank_deposit_item", TAMPON, n)) != q.deposer(d, n) or not q.egale():
                yield f"dépôt de {n} {d[:6].hex()} : rend {r}, banque fausse"
                return
            if r and k % 4 == 0:                     # retirer ce qu'on vient de poser
                i = next(i for i, x in enumerate(q.m) if x and (x[0] == d or empilable(d) and x[0][:3] == d[:3]))
                sauve = q.octets()
                g("bank_remove_item_amount", i, n)
                if q.octets() != avant:
                    yield f"dépôt puis retrait de {d[:6].hex()} : banque changée"
                q.reposer(sauve)
        else:
            i = rng.choice([i for i, x in enumerate(q.m) if x])
            n = rng.randrange(1, q.m[i][1] + 1)
            if g.r("bank_get_item_and_amount", i, SORTIE, SORTIE + 0x20) != 1 or g.b.peek(SORTIE, 20) != q.m[i][0] \
                    or g.b.r32(SORTIE + 0x20) != q.m[i][1] or g.r("bank_get_item", i, SORTIE + 0x40) != 1 \
                    or g.b.peek(SORTIE + 0x40, 20) != q.m[i][0]:
                yield f"place {i} : mal lue"
            g("bank_remove_item_amount", i, n)
            q.retirer(i, n)
            if not q.egale():
                yield f"retrait de {n} à la place {i} : banque fausse"
                return
        if k % 30 == 29:
            g("bank_compact_and_sort" if k > 200 else "bank_compact")
            pleins = [x for x in q.m if x]
            if k > 200:                              # l'ordre de deux objets de même code n'est pas fixé
                lu = [g.b.peek(q.a + 24 * i, 24) for i in range(len(pleins))]
                if sorted(lu) != sorted(x[0] + struct.pack("<HH", x[1], 1) for x in pleins) or \
                        [x[:3] for x in lu] != sorted(x[:3] for x in lu):
                    yield "tri : objets changés ou mal rangés"
                pleins = [(x[:20], x[20]) for x in lu]
            q.m = pleins + [None] * (q.places - len(pleins))
            if not q.egale():
                yield "tassement : banque fausse"
                return
    g("bank_clear")
    for k in range(q.places + 1):                    # pleine : le suivant est refusé
        g.b.poke(TAMPON, objet(0, 1 + k % 12, k // 12))
        r, n = g.r("bank_deposit_item", TAMPON, 1), g.b.r32(BANQUE_N)
        if (r, n) != ((1, k + 1) if k < q.places else (0, q.places)) or g.r("bank_has_free_slot") != (n < q.places):
            yield f"dépôt {k + 1} : rend {r}, {n} objets"
    q.m = [(objet(0, 1 + k % 12, k // 12), 1) for k in range(q.places)]
    for i in (q.places, q.places + 39, 0x7FFFFFFF):
        if g.r("bank_get_item", i, SORTIE) or g.r("bank_get_item_and_amount", i, SORTIE, SORTIE + 0x20):
            yield f"place {i} lue"
        g("bank_remove_item_amount", i, 1)
    if not q.egale():
        yield "place hors de la banque retirée"


@regle("BANQUE-3")
def banque_meseta(j):
    """Déposer ou retirer du meseta garde la somme ; la saisie est bornée pour que chaque côté reste dans 0..999 999."""
    g = Jeu(j)
    g.j.faux({"TWindowInputNumber_ctor": FAUX, "pad_states_clear": 0, "shop_message_show": 0,
              "TWindowBase_close_and_destroy": 0})
    seq, part2 = FAUX + 0x100, g.b.r32(PART2P)
    bornes = (0, 1, 2, 500000, MESETA_MAX - 1, MESETA_MAX)
    for nom, sens in (("deposit", 1), ("withdraw", -1)):
        for porte in bornes:
            g.depart()
            vus = 0                                  # le journal des fonctions remplacées s'allonge d'un appel à l'autre
            for depot in bornes:
                g.b.poke(FAUX, bytes(0x200))
                g.b.w32(seq + 0x28, g.joueur)
                g.meseta = porte
                g.b.w32(BANQUE_M, depot)
                x = g(f"TCheckRoomSequence_open_{nom}_meseta_input", seq)
                maxi = min(porte, MESETA_MAX - depot) if sens > 0 else min(depot, MESETA_MAX - porte)
                saisie = [a[3:5] for a in x.journal[vus:] if a[0] == noms()["TWindowInputNumber_ctor"]]
                vus = len(x.journal)
                if saisie != ([(1, maxi)] if maxi else []):
                    yield f"{nom}, porté {porte}, banque {depot} : saisie {saisie}, attendu 1 à {maxi}"
                for n in {1, maxi // 2, maxi} - {0} if maxi else ():
                    g.meseta = porte
                    g.b.w32(BANQUE_M, depot)
                    g.b.w32(seq + 0x30, FAUX)
                    g.b.poke(FAUX + 0x68, b"\2\0")
                    g.b.w32(FAUX + 0x74, n)
                    vus = len(g(f"TCheckRoomSequence_handle_{nom}_meseta", seq).journal)
                    m, d = g.meseta, g.b.r32(BANQUE_M)
                    if (m, d) != (porte - sens * n, depot + sens * n) or g.b.r32(part2 + 0x248) != d or g.b.r32(seq + 0x30):
                        yield f"{nom} de {n}, porté {porte}, banque {depot} : {m} et {d}"
                    for bits in (4, 0):              # annulé, ou pas encore validé : rien ne bouge
                        g.b.w32(seq + 0x30, FAUX)
                        g.b.poke(FAUX + 0x68, bytes([bits, 0]))
                        vus = len(g(f"TCheckRoomSequence_handle_{nom}_meseta", seq).journal)
                        if (g.meseta, g.b.r32(BANQUE_M)) != (m, d) or g.b.r32(seq + 0x30) != (0 if bits else FAUX):
                            yield f"{nom} {'annulé' if bits else 'en attente'} : {g.meseta} et {g.b.r32(BANQUE_M)}"


@regle("BANQUE-4")
def banque_par_code(j):
    """Une quête retire de la banque le premier objet du code demandé, sans toucher aux autres."""
    g = Jeu(j)
    for k in range(6):
        q = Banque(g)
        l = [objet(i // 3, 1 + i % 3, 0, ident=i) for i in range(6)]
        for d in l:
            g.b.poke(TAMPON, d)
            g("bank_deposit_item", TAMPON, 1)
        g.b.poke(TAMPON, l[k][:12] + bytes(8))
        r = g.r("bank_take_item_by_code", TAMPON)
        if r != 1:
            yield f"{l[k][:3].hex()} : pas trouvé"
        for i, d in enumerate(l):
            if g.b.peek(q.a + 24 * i, 20) != (objet() if i == k else d):
                yield f"{l[k][:3].hex()} retiré : place {i} fausse"
        if g.b.r32(BANQUE_N) not in ((5,) if q.places > 60 else (5, 6)):    # d'origine : 6, le compte n'est pas diminué (doc 271)
            yield f"{g.b.r32(BANQUE_N)} objets comptés"
        g.b.poke(TAMPON, objet(0, 60))
        if g.r("bank_take_item_by_code", TAMPON):
            yield "objet absent rendu"
    q = Banque(g)
    g.b.poke(q.a + 24 * (q.places - 1), objet(0, 2) + b"\0\0\1\0")                 # la dernière place compte, pas la suivante
    g.b.poke(TAMPON, objet(0, 2))
    if g.r("bank_take_item_by_code", TAMPON) != 1 or g.r("bank_take_item_by_code", TAMPON):
        yield "dernière place : objet pas trouvé, ou trouvé deux fois"


# ---- équipement ------------------------------------------------------------------------------------------------
@regle("EQUIP-1")
def conditions(j):
    """Classe, caractéristiques et niveau exigés par ItemPMT décident seuls de qui peut s'équiper."""
    g = Jeu(j)
    p, stats = g.joueur, g.b.r32(g.joueur + 0x184)
    memo = {}

    def accepte(masque, c):
        """Bits d'équipement : métier 1, 2, 4 ; humain 8, androïde 0x10, newman 0x20 ; homme 0x40, femme 0x80."""
        f = CLASSES[c]
        voulu = (1 if f & 0x20 else 2 if f & 0x40 else 4, 0x10 if f & 0x10 else 0x20 if f & 8 else 8, 0x40 if f & 1 else 0x80)
        return all(masque & v for v in voulu)
    for c in range(9):
        g.classe(c)
        for masque in range(256):
            memo[c, masque] = r = g.r("player_matches_equip_flags", p, masque)
            if r != accepte(masque, c):
                yield f"classe {c}, masque {masque:02X} : {r}"
        for force in (0, 1):                         # caractéristiques nulles, puis au-dessus de tout
            g.b.poke(stats, struct.pack("<7h", *[30000 * force] * 7))
            g.b.w32(stats + 0x18, 199 * force)
            g("player_get_display_stats", p, SORTIE)
            atp, _evp, mst, ata = g.l16(SORTIE, 4)
            for code in (*pmt().codes, *((2, k, 0) for k in range(len(pmt().mags)))):
                if code[0] == 3:
                    continue
                g.b.poke(TAMPON, objet(*code))
                x = g("player_check_item_requirements", p, TAMPON, SORTIE)
                motif = g.b.r32(SORTIE)
                f = pmt().mags[code[1]] if code[0] == 2 else pmt().fiche(code)
                h = struct.unpack(f"<{len(f) // 2}h", f)
                if code[0] == 0:
                    voulu = (not accepte(h[2], c)) | 2 * (h[5] > atp) | 4 * (h[7] > ata) | 8 * (h[6] > mst)
                elif code[:2] == (1, 3):             # PT, MST... : sans effet sur un androïde
                    voulu = int(CLASSES[c] & 0x10 and h[2] in (1, 5, 16, 18, 21))
                elif code[0] == 1:
                    voulu = (not accepte(h[5], c)) | (0x10 if f[0xC] > 199 * force else 0)
                else:
                    voulu = not accepte(h[8], c)
                if motif != voulu or x.r[0] != (not voulu):
                    yield f"classe {c}, {code}, caractéristiques {force} : motif {motif:X}, attendu {int(voulu):X}"
        for d in [objet(3, 2, n) for n in range(30)] + [objet(*code) for code in pmt().codes if code[0] == 3]:
            g.b.poke(TAMPON, d)                      # disques : jamais un androïde ; au-delà du niveau 15, une force
            x = g("player_check_item_requirements", p, TAMPON, SORTIE)
            voulu = d[1] in (2, 8) and CLASSES[c] & 0x10 or d[1] == 2 and d[2] > 14 and not CLASSES[c] & 0x80
            if g.b.r32(SORTIE) != bool(voulu) or x.r[0] != (not voulu):
                yield f"classe {c}, outil {d[:3].hex()} : motif {g.b.r32(SORTIE):X}"
    g.depart()                                       # au point près
    g.classe(0)
    g.b.poke(stats, struct.pack("<7h", *[100] * 7))
    g.b.w32(stats + 0x18, 50)
    g("player_get_display_stats", p, SORTIE)
    atp, _evp, mst, ata = g.l16(SORTIE, 4)
    arme, cadre = (g.r("item_pmt_get_weapon", 1, 0), g.r("item_pmt_get_armor_or_shield", 1, 0))
    for champ, v, bit in ((10, atp, 2), (12, mst, 8), (14, ata, 4), (0, 50, 0x10)):
        for e in (-1, 0, 1):
            if champ:
                g.b.poke(arme + 4, struct.pack("<hhhhhh", 0xFF, 0, 0, *[v + e if champ == k else 0 for k in (10, 12, 14)]))
            else:
                g.b.poke(cadre + 10, struct.pack("<hB", 0xFF, v + e))
            g.b.poke(TAMPON, objet(0, 1) if champ else objet(1, 1))
            x = g("player_check_item_requirements", p, TAMPON, SORTIE)
            if g.b.r32(SORTIE) != bit * (e > 0) or x.r[0] != (e <= 0):
                yield f"exigence +{champ} à {e:+} : motif {g.b.r32(SORTIE):X}"
    g.depart()                                       # une quête peut interdire une sorte d'objets
    g.b.w32(EN_QUETE, 1)
    g.b.w32(0x8C52A700, FAUX)                        # item_menu_ctrl ; +0x20 : sortes interdites
    g.b.poke(stats, struct.pack("<7h", *[30000] * 7))
    g.b.w32(stats + 0x18, 199)
    for verrou in range(7):
        g.b.w32(FAUX + 0x20, 1 << verrou)
        for k, code in enumerate(((0, 1), (1, 1), (1, 2), (1, 3), (2, 0), (3, 0)), 1):
            g.b.poke(TAMPON, objet(*code))
            if (x := g.r("player_check_item_requirements", p, TAMPON, SORTIE)) != (verrou != k or k == 6):
                yield f"quête, sorte {k}, interdite {verrou} : rend {x}"
    g.b.w32(0x8C52A700, 0)
    if not g.r("player_check_item_requirements", p, TAMPON, SORTIE):
        yield "quête sans interdiction : refus"


@regle("EQUIP-2")
def equiper_desequiper(j):
    """S'équiper puis se déséquiper rend les caractéristiques d'avant, et libère l'emplacement."""
    g, rng = Jeu(j), random.Random(25)
    p = g.joueur

    def etat():
        return (g.b.peek(p + 0xC00, 0x24), g.b.peek(g.b.r32(p + 0x33C), 6), g.b.peek(g.b.r32(p + 0x340), 14),
                g.b.peek(p + 0x198, 8), g.b.peek(p + 0xBCC, 52))
    codes = [c for c in pmt().codes if c[0] == 1 or c[0] == 0 == c[2]] + [(2, k, 0) for k in range(len(pmt().mags))]
    for haut in (0, 1):
        maxi = g.l16(g.r("get_player_max_stats", p), 7)
        for code in codes:
            g.depart()
            g.nu()
            g.b.poke(p + 0xC00, struct.pack("<7h", *[m * haut for m in maxi]))
            g("TObjPlayer_recalc_stats", p)
            avant = etat()
            d = au_hasard(rng, code) if code[0] < 2 else objet(*code, 0, *struct.pack("<4h", 1500, 2500, 3500, 4500), data2=0x500050)
            o = g.creer(d)
            if not o or not g.ramasser(o):
                yield f"{code} : pas ramassé"
                return
            place = 9 + rng.randrange(4) if code[:2] == (1, 3) else {0: 6, 1: 1 + code[1], 2: 1}[code[0]]
            g("player_on_item_equipped", p, o, place)
            if g.b.r32(p + 0xBCC + 4 * place) != o or g.l16(o + 0xE4) != 2 or not g.b.r32(o + 0xEC) & 8:
                yield f"{code} : pas en place {place}"
            s = g.l16(p + 0xC00, 7)
            if any(not 0 <= v <= m for v, m in zip(s, maxi)):
                yield f"{code} : {s} hors de 0..{maxi}"
            g("player_on_item_unequipped", p, o)
            if etat() != avant or g.l16(o + 0xE4) != 1 or g.b.r32(o + 0xEC) & 8:
                yield f"{code} : {g.l16(p + 0xC00, 7)}, avant {struct.unpack_from('<7h', avant[0])}"
    g.depart()
    g.nu()
    g("TObjPlayer_recalc_stats", p)
    avant = etat()
    for code in rng.sample([c for c in codes if c[0] < 2], 60):                      # remplacer = ôter puis mettre
        a, b = (g.creer(au_hasard(rng, code)) for _ in range(2))
        for o in (a, b):
            g.b.w32(o + 0x13C, p)
        place = {0: 6, 1: 1 + code[1]}[code[0]] if code[:2] != (1, 3) else 9
        g("player_on_item_equipped", p, b, place)
        seul = etat()
        g("player_on_item_unequipped", p, b)
        g("player_on_item_equipped", p, a, place)
        g("player_on_item_equipped", p, b, rng.choice([8, 9, 13]) if place == 9 else 0)
        if etat() != seul or g.l16(a + 0xE4) != 1:
            yield f"{code} remplacé : {g.l16(p + 0xC00, 7)}, seul {struct.unpack_from('<7h', seul[0])}"
        g("player_on_item_unequipped", p, b)
    armure = g.creer(objet(1, 1, 0, 0, 0, 4))        # ôter l'armure ôte ses unités
    g.ramasser(armure)
    g("player_on_item_equipped", p, armure, 2)
    for place in range(9, 13):
        o = g.creer(objet(1, 3, 2 * place))
        g.ramasser(o)
        g("player_on_item_equipped", p, o, place)
        if g.b.r32(p + 0xBCC + 4 * place) != o:
            yield f"unité pas en place {place}"
    g("player_on_item_unequipped", p, armure)
    if etat() != avant:
        yield "armure ôtée : il reste quelque chose de ses unités"


# ---- prix et boutiques -----------------------------------------------------------------------------------------
def f32(x):
    return en_flottant(flottant(x))


def prix(b, d):
    """Modèle de item_compute_price (8C1C8370), en simple précision comme le jeu."""
    racine = b.r32(PMT)
    etoiles = lambda i: b.peek(b.r32(racine + 0x30) + i - 0x4E, 1)[0] if 0x4E <= i <= 0x214 else 0
    div = lambda t, k: en_flottant(b.r32(b.r32(racine + t) + 4 * k))
    if d[0] == 0:
        if d[4] & 0x80:
            return 1                                 # non identifiée
        f, q = struct.unpack("<12h", pmt().fiche(d)), div(0x24, d[1])
        if not q:
            return 0
        base = f32(f32(f32(f[4] + d[3]) ** 2) / q)
        bonus = sum(100 + (s8(d[k + 1]) if 1 <= d[k] <= 5 else 0) for k in (6, 8, 10))
        special = etoiles(d[4] + 312) if d[4] else 0
        return max(0, int(f32(f32(f32(base * bonus) / 100) + 1000 * special ** 2)))
    if d[0] == 1 and d[1] < 3:
        f, (dfp, evp), q = struct.unpack("<12h", pmt().fiche(d)), struct.unpack_from("<2h", d, 6), div(0x28, d[1] - 1)
        return int(f32(f32(f32((f[2] + f[3] + dfp + evp) ** 2) / q) * (d[5] + 1))) if q else 0
    if d[0] == 1:
        n, (m,) = etoiles(struct.unpack_from("<I", pmt().fiche(d))[0]), struct.unpack_from("<h", d, 6)
        return int(f32(min(12, n + (m > 0) - (m < 0)) * div(0x28, 2)))
    if d[0] == 2:
        return int(f32((d[2] + 1) * div(0x28, 3)))
    if d[0] == 4:
        return struct.unpack_from("<I", d, 16)[0]
    if d[1] == 2:
        return b.r32(b.r32(b.r32(racine + 0x10) + 20) + 0x10 * d[4] + 8) * (d[2] + 1) ** 2 + 500
    return struct.unpack_from("<I", pmt().fiche(d), 8)[0]


@regle("PRIX-1")
def prix_objets(j):
    """Le prix suit la formule pour chaque objet ; jamais négatif ; une arme non identifiée vaut 1."""
    g, rng = Jeu(j), random.Random(26)
    for code in sorted(pmt().codes) + [(2, 0, n) for n in (5, 100, 200)] + [(3, 2, n) for n in range(30)]:
        for k in range(2):
            d = bytearray(au_hasard(rng, code) if code[0] < 2 else objet(*code, 0, rng.randrange(19) if code[:2] == (3, 2) else 0))
            if code[0] == 0 and k:
                d[4] = d[4] | 0x80 if rng.random() < 0.3 else d[4]
                d[6] = rng.choice([0, 6, 5])         # un genre hors de 1..5 ne compte pas
            g.b.poke(TAMPON, bytes(d))
            if (v := g.r("item_compute_price", TAMPON)) != prix(g.b, d):
                yield f"{bytes(d[:12]).hex()} : {v}, attendu {prix(g.b, d)}"


@regle("PRIX-2")
def acheter_vendre(j):
    """Acheter retire prix x nombre et donne l'objet, ou ne change rien ; vendre s'arrête à 999 999."""
    g = Jeu(j)
    for code, n, cout in (((3, 0, 1), 3, 300), ((0, 1, 0), 1, 450), ((1, 3, 2), 1, 999999), ((3, 0, 0), 5, 50)):
        for m in (0, cout * n - 1, cout * n, cout * n + 1, MESETA_MAX):
            if m > MESETA_MAX:
                continue
            g.depart()
            g.meseta, avant = m, g.sac()
            g.b.poke(TAMPON, objet(*code, 0, 0, n if empilable(code) else 0, data2=cout))
            r, s = g.r("player_buy_item", g.joueur, TAMPON), g.sac()
            assez = m >= cout * n
            pris = sum(d[5] if empilable(code) else 1 for _e, _f, d in s if d[:3] == bytes(code)) - sum(
                d[5] if empilable(code) else 1 for _e, _f, d in avant if d[:3] == bytes(code))
            if r != (0 if assez else 2) or g.meseta != m - cout * n * assez or pris != n * assez:
                yield f"{code} x {n} à {cout}, meseta {m} : rend {r}, reste {g.meseta}, {pris} reçus"
    g.depart()
    for _ in range(SAC_MAX - g.sac_n):
        g.ramasser(g.creer(objet(0, 1)))
    g.meseta = 5000
    g.b.poke(TAMPON, objet(0, 2, data2=10))
    if g.r("player_buy_item", g.joueur, TAMPON) != 1 or g.meseta != 5000 or g.sac_n != SAC_MAX:
        yield "sac plein : achat accepté"
    for m, v in ((0, 50), (MESETA_MAX - 50, 50), (MESETA_MAX - 49, 50), (MESETA_MAX, 1), (MESETA_MAX, 0)):
        g.depart()
        g.meseta = m
        r = g.r("player_sell_item", g.joueur, 0x10004, v, 1)                         # le Saber du vidage
        g.image()
        vendu = m + v <= MESETA_MAX
        if r != vendu or g.meseta != m + v * vendu or g.sac_n != 7 - vendu:
            yield f"vente à {v}, meseta {m} : rend {r}, {g.meseta}, {g.sac_n} objets"


TRANCHES = {"shop_item_count_for_level": (10, 16), "shop_level_bracket": (0, 4), "shop_weapon_level_bracket": (0, 5),
            "shop_special_level_bracket": (0, 7), "shop_attribute1_level_bracket": (0, 8), "shop_attribute2_level_bracket": (0, None),
            "shop_frame_count_for_level": (4, 8), "shop_shield_count_for_level": (4, 7), "shop_unit_count_for_level": (0, 6),
            "shop_armor_level_bracket": (0, 4), "shop_tool_level_bracket": (0, 4), "shop_fixed_tools_row_for_level": (0, 5),
            "shop_random_tool_count_for_level": (0, 2), "shop_tech_disk_count_for_level": (4, 7)}


@regle("BOUT-1")
def tranches(j):
    """Chaque niveau de 1 à 200 a sa tranche ; elle ne redescend jamais et part du début à la fin de la table."""
    g = Jeu(j)
    for nom, (bas, haut) in TRANCHES.items():
        for diff in (0, 3):
            g.b.w32(DIFFICULTE, diff)
            v = [s32(g.r(nom, n)) for n in range(1, 201)]
            fin = 6 if diff == 3 and nom == "shop_level_bracket" else haut
            if v[0] != bas or fin is not None and v[-1] != fin or any(q < p for p, q in zip(v, v[1:])):
                yield f"{nom}, difficulté {diff} : de {v[0]} à {v[-1]}"


def s32(x):
    return (x & VIDE) - 2 * (x & 0x80000000)


BOUTIQUES = (("shop_generate_equipment_list", 0x8C4EC784, 0x8C4EC8C8, 0x8C4EC8CC), ("shop_generate_armor_list", 0x8C4ECA68, 0x8C4ECA60, 0x8C4ECC0C),
             ("shop_generate_tool_list", 0x8C4ECC20, 0x8C4ECD88, 0x8C4ECD90))
NIVEAUX = (1, 3, 4, 10, 11, 17, 18, 25, 26, 35, 36, 42, 43, 60, 61, 75, 76, 99, 100, 101, 150, 151, 200)


@regle("BOUT-2")
def listes(j):
    """Les trois boutiques n'offrent que des objets qui existent, en nombre voulu, au prix d'au moins 1."""
    g = Jeu(j)
    for k, niveau in enumerate(NIVEAUX):
        section = k * 3 % 10
        g.b.w32(SECTION, section, niveau, 0)
        for qui, (nom, liste, compte, fait) in enumerate(BOUTIQUES):
            g.b.w32(fait, 0)
            g.b.w32(DIFFICULTE, 3 * (qui == 1 and k % 2))                            # Ultimate : armures + 2 ou + 3
            g(nom)
            n = g.b.r32(compte)
            l = [g.b.peek(liste + 20 * i, 20) for i in range(min(n, 32))]
            voulu = {0: lambda: [g.r("shop_item_count_for_level", niveau)] * 2,
                     1: lambda: [sum(g.r(f"shop_{x}_count_for_level", niveau) for x in ("frame", "shield", "unit"))] * 2,
                     2: lambda: [3 + g.r("shop_tech_disk_count_for_level", niveau), 18]}[qui]()
            if not voulu[0] <= n <= voulu[1]:
                yield f"{nom}, niveau {niveau} : {n} articles, attendu {voulu}"
            for d in l:
                if not pmt().existe(d) or d[:3] == bytes(3) or d[0] != (0, 1, 3)[qui]:
                    yield f"{nom}, niveau {niveau}, section {section} : {d[:12].hex()} n'existe pas"
                    continue
                g.b.poke(TAMPON, d)
                if g.r("item_compute_price", TAMPON) < 1:
                    yield f"{nom}, niveau {niveau} : {d[:12].hex()} gratuit"
                if d[0] == 0 and (d[3] > pmt().fiche(d)[0x10] or d[4] > 40 or max(d[6], d[8], d[10]) > 5
                                  or d[6] and d[6] == d[8] or any(not -50 <= s8(d[i]) <= 60 for i in (7, 9, 11))):
                    yield f"niveau {niveau} : arme {d[:12].hex()}"
            if qui == 1 and any(d[1] == 1 and d[5] > 4 for d in l):
                yield f"niveau {niveau} : emplacements d'armure"
            if len(set(l)) != len(l):
                yield f"{nom}, niveau {niveau}, section {section} : deux fois le même article"
        g.b.w32(NIVEAU, 1)
        avant = g.b.peek(BOUTIQUES[2][1], 360)
        g("shop_generate_tool_list")                 # la liste ne change pas tant qu'on reste en ville
        if g.b.peek(BOUTIQUES[2][1], 360) != avant:
            yield "liste d'outils retirée une seconde fois"


@regle("BOUT-3")
def listes_originales(j):
    """Même graine : les trois boutiques offrent les mêmes listes que l'original, et tirent autant de fois."""
    issues = []
    for jj in (j, origine()):
        g, l = Jeu(jj), []
        for k, niveau in enumerate((1, 11, 26, 43, 61, 100, 151, 200)):
            g.b.w32(SECTION, k, niveau, 3 * (k == 3))
            for nom, liste, compte, fait in BOUTIQUES:
                g.b.w32(fait, 0)
                g(nom)
                n = g.b.r32(compte)
                l.append((niveau, nom, n, g.b.peek(liste, 20 * min(n, 32)), g.r("rand")))
        issues.append(l)
    for r, voulu in zip(*issues):
        if r != voulu:
            yield f"{r[1]}, niveau {r[0]} : {r[2]} articles, original {voulu[2]}{', tirages décalés' if r[4] != voulu[4] else ''}"
            return


# ---- format V2 et code masqué ----------------------------------------------------------------------------------
def code_v2(b, d):
    """Modèle de item_encode_v2_data (8C1C9980) : un objet V2 prend le code d'un objet V1, le vrai va ailleurs."""
    d = bytearray(d)
    if d[0] == 0 and 39 <= d[1] < 0x89:
        d[5], d[1] = d[1], b.peek(b.r32(b.r32(PMT) + 0x18) + d[1], 1)[0] or 15
    elif d[0] == 1 and d[2] >= {1: 0x29, 2: 0x27, 3: 0x44}[d[1]]:
        d[3], d[2] = d[2], 0
    elif d[0] == 2 and d[1] >= 44:
        d[2], d[1] = d[1] - 43 + 200, 0
    elif d[0] == 3 and d[1] == 2 and d[2] > 14:
        d[3], d[2] = d[2] - 14, d[2] % 15
    elif d[0] == 3 and d[1] == 14:
        d[1:4] = 13, 6, d[2] + 1
    return bytes(d)


@regle("OBJET-2")
def format_v2(j):
    """Chaque objet du jeu prend sur le fil la forme de l'original, lisible en V1, et en revient ; coder deux fois = une."""
    g, rng = Jeu(j), random.Random(27)
    for d, voulu in [(objet(*c), 3) for c in ((0, 0x89), (1, 1, 53), (1, 2, 58), (1, 3, 68), (2, 57), (1, 0), (1, 4), (5,))] + [
            (objet(4, data2=999998), 0), (objet(4, data2=999999), 3)]:
        g.b.poke(TAMPON, d)                          # 3 : inconnu des deux versions
        if g.r("item_get_version_class", TAMPON) != voulu:
            yield f"{d[:3].hex()} : version {g.r('item_get_version_class', TAMPON)}"
    for code in sorted(pmt().codes) + [(2, k, n) for k in range(len(pmt().mags)) for n in (5, 200)] + [(3, 2, n) for n in range(30)]:
        d = au_hasard(rng, code) if code[0] < 2 else objet(*code, 0, rng.randrange(19) if code[:2] == (3, 2) else 0)
        g.b.poke(TAMPON, d)
        g("item_decode_v2_data", TAMPON)             # un objet non codé n'est pas touché
        if g.b.peek(TAMPON, 20) != d:
            yield f"{d[:12].hex()} : changé par le décodage"
        g.b.poke(TAMPON, d)
        v = g.r("item_get_version_class", TAMPON)
        g("item_encode_v2_data", TAMPON)
        c = g.b.peek(TAMPON, 20)
        if v != (2 if c != d and d[:2] != b"\3\2" else 0):                            # les disques V2 passent pour de la V1
            yield f"{d[:12].hex()} : version {v}"
        if c != code_v2(g.b, d):
            yield f"{d[:12].hex()} : codé {c[:12].hex()}, attendu {code_v2(g.b, d)[:12].hex()}"
        if g.r("item_get_version_class", TAMPON):
            yield f"{c[:12].hex()} : pas un objet de la version 1"
        if (g.r("item_get_encoded_v2_type", TAMPON) != 0) != (c != d):
            yield f"{c[:12].hex()} : marque V2 fausse"
        g("item_encode_v2_data", TAMPON)
        if g.b.peek(TAMPON, 20) != c:
            yield f"{d[:12].hex()} : codé deux fois, il change encore"
        g("item_decode_v2_data", TAMPON)
        retour = d[:2] + b"\0" + d[3:] if d[0] == 2 and d[1] >= 44 else d            # d'origine : niveau du mag perdu
        r = g.b.peek(TAMPON, 20)
        if (r[:2] + b"\0" + r[3:] if d[0] == 2 and d[1] >= 44 else r) != retour:
            yield f"{d[:12].hex()} devient {r[:12].hex()}"
        g.b.poke(TAMPON, d)
        g("item_convert_to_v1_compatible", TAMPON, 0)                                # vers une console V1 : la marque est ôtée
        v1 = bytearray(c)
        if c != d:
            v1[{0: 5, 1: 3, 2: 2, 3: 3}[d[0]]] = 200 if d[0] == 2 else 0
        if g.b.peek(TAMPON, 20) != v1:
            yield f"{d[:12].hex()} : pour la V1 {g.b.peek(TAMPON, 12).hex()}, attendu {v1[:12].hex()}"


@regle("OBJET-3")
def code_masque(j):
    """Le code d'un objet vivant est doublé d'une copie masquée par son adresse ; abîmé, il est signalé et n'est plus écrit."""
    g = Jeu(j)
    o = g.creer(objet(2, 5, 0, 0, *struct.pack("<h", 500)))
    g.ramasser(o)
    triche = g.joueur + 0x3B0

    def copie():
        return g.b.r32(o + 0x130) ^ (o + 0x130)
    for octet, nom in ((1, "item_set_code_byte1"), (2, "item_set_code_byte2")):
        for v in range(256):
            g.b.poke(o + 0x134, bytes((2, 0x5A, 7, 0x5A, 9)))
            g("TItem_init_code_xor", o)
            if copie() != 0x020709:
                yield f"copie masquée {copie():06X}"
            g(nom, o, v)
            c = bytearray((2, 7, 9))
            c[octet] = v
            g.b.poke(SORTIE, b"\xEE" * 4)
            g("item_get_code_check_bytes", o, SORTIE)
            if copie() != int.from_bytes(c, "big") or g.b.peek(SORTIE, 4) != bytes(c) + b"\xEE" \
                    or g.b.peek(o + 0x134, 5)[::2] != c or g.b.r32(triche) & 0x10:
                yield f"{nom}({v}) : {g.b.peek(o + 0x134, 5).hex()}, copie {copie():06X}"
        for k in range(3):                           # un des trois octets modifié sans la copie : triche
            g.b.poke(o + 0x134 + 2 * k, b"\x33")
            g.b.w32(triche, 0)
            avant = g.b.peek(o + 0x130, 12)
            g(nom, o, 1)
            if g.b.peek(o + 0x130, 12) != avant or g.b.r32(triche) != 0x10:
                yield f"{nom} : octet {k} abîmé, non signalé"
            g.b.w32(triche, 0)
            g.b.poke(o + 0x134, bytes((2, 0x5A, 7, 0x5A, 9)))
            g("TItem_init_code_xor", o)


# ---- tekker ----------------------------------------------------------------------------------------------------
@regle("TEK-1")
def tekker(j):
    """Expertise : meulage et bonus bougent d'un delta de la table (-10..+10), plafonnés ; le spécial d'un rang au plus."""
    g, rng = Jeu(j), random.Random(28)
    deltas = struct.unpack("<11b", g.b.peek(DELTAS, 11))
    if list(deltas) != sorted(deltas) or (min(deltas), max(deltas), deltas[5]) != (-10, 10, 0):
        yield f"deltas {deltas}"
    racine = g.b.r32(JUGE)
    table = [g.b.r32(racine + 4 * k) for k in range(5)]
    famille = [g.l16(g.b.r32(g.b.r32(PMT) + 0x34) + 4 * k) for k in range(41)]

    def possibles(k, section, favori):
        """Indices de delta que le sac de 100 tirages peut donner."""
        n = g.b.r32(table[k] + 4)
        t = g.b.peek(g.b.r32(table[k]) + 3 * n * section, 3 * n)
        return {t[3 * i] for i in range(n) if t[3 * i + 1 + favori]}

    def note(k, v):
        a = table[k]
        while (c := struct.unpack("<2b", g.b.peek(a, 2)))[0] != -1:
            if c[0] == v:
                return c[1]
            a += 2
        return 0
    armes = [c for c in pmt().codes if c[0] == 0]
    for k in range(400):
        section, favori = k % 10, k // 10 % 2
        groupe = g.b.r32(GROUPES_SECTION + 4 * section)
        if favori and groupe == VIDE:
            continue
        code = rng.choice([c for c in armes if (c[1] == groupe) == bool(favori)])
        maxi = pmt().fiche(code)[0x10]
        d = bytearray(objet(*code, rng.choice([0, maxi, rng.randrange(maxi + 1)]), 0x80 | rng.randrange(41), 0))
        for i in range(3):
            d[6 + 2 * i:8 + 2 * i] = rng.randrange(6), rng.choice([100, 60, 55, 5, 0, -10 & 0xFF])
        g.b.w32(SECTION, section)
        g.b.poke(TAMPON, bytes(d))
        g("tekker_judge_weapon", TAMPON)
        r = g.b.peek(TAMPON, 20)
        somme = s32(g.b.r32(JUGE_DELTA))
        sp, gr, bo = (possibles(i, section, favori) for i in range(3))
        issues = set()
        for a in sp:
            e = deltas[a] if abs(deltas[a]) == 1 else 0
            x = d[4] & 0x7F
            if 0 <= x + e <= 40 and famille[x + e] == famille[x]:
                x += e
            for b in gr:
                y = min(maxi, max(0, d[3] + deltas[b]))
                for c in bo:
                    z = [min(60, s8(d[i]) + deltas[c]) for i in (7, 9, 11)]
                    issues.add((x | 0x80, y, *z, note(3, a) + note(4, b) + note(3, c)))
        if (r[4], r[3], s8(r[7]), s8(r[9]), s8(r[11]), somme) not in issues:
            yield f"section {section}, favori {favori} : {d[:12].hex()} devient {r[:12].hex()}, note {somme}"
        if any(r[i] != d[i] for i in (0, 1, 2, 5, 6, 8, 10, *range(12, 20))):
            yield f"{d[:12].hex()} : l'arme elle-même a changé, {r[:12].hex()}"


# ---- mags ------------------------------------------------------------------------------------------------------
def niveau_mag(s):
    return sum(v // 100 for v in s[2:6])


def nourrir(s, f):
    """Modèle : f = def, pow, dex, mind, iq, synchro (un repas) ; s = iq, synchro, def, pow, dex, mind."""
    s = list(s)
    for k in (2, 3, 5, 4):                           # dans cet ordre : def, pow, mind, dex
        v, r, n = f[k - 2], s[k] % 100, niveau_mag(s)
        if v > 0 or v < 0 and -v < r:                # une perte ne fait pas perdre de niveau
            s[k] += v if n < 200 else min(v, 99 - r) if n == 200 else 0
    s[0] = min(200, max(0, s[0] + f[4]))
    s[1] = min(120, max(0, s[1] + f[5]))
    return tuple(s)


@regle("MAG-1")
def mag_stats(j):
    """Nourrir : niveau 200 au plus, QI 0..200, synchro 0..120 ; une perte ne retire jamais un niveau."""
    g, rng = Jeu(j), random.Random(29)
    noms_ = ("iq", "synchro", "def", "pow", "dex", "mind")
    for k in range(900):
        total = rng.choice([200, 200, 199, 198, 120, 5])
        c = sorted(rng.randrange(total + 1) for _ in range(3))
        n = [c[0], c[1] - c[0], c[2] - c[1], total - c[2]]
        s = (rng.choice([0, 3, 100, 198, 200]), rng.choice([0, 2, 60, 119, 120]), *[100 * x + rng.choice([0, 1, 50, 98, 99]) for x in n])
        i, v = k % 6, rng.choice([-99, -50, -2, -1, 0, 1, 2, 50, 99, 100])
        g.b.poke(FAUX, struct.pack("<6h", *s))
        g(f"mag_stats_add_{noms_[i]}", FAUX, v & VIDE)
        r = g.l16(FAUX, 6)
        f = [0] * 6
        f[{0: 4, 1: 5}.get(i, i - 2)] = v
        if r != nourrir(s, f) or niveau_mag(r) > 200 or niveau_mag(r) < niveau_mag(s):
            yield f"{noms_[i]} {v:+} sur {s} : {r}, attendu {nourrir(s, f)}"


def pair(brut):
    """D'origine : le bit 0 des quatre caractéristiques porte autre chose dans ItemData ; un point impair est perdu."""
    s = struct.unpack("<6h3B", brut)
    return struct.pack("<6h3B", *s[:2], *[v & ~1 for v in s[2:6]], *s[6:])


def mag_en_main(g, *stats, genre=0):
    """Un mag vivant, dans le sac du joueur."""
    iq, syn, *quatre = stats
    g.b.poke(FAUX, struct.pack("<6h3B", iq, syn, *quatre, 0, 0, 3))
    g.b.poke(TAMPON, objet(2, genre))
    g("mag_stats_to_item_data", TAMPON, FAUX)
    o = g.creer(g.b.peek(TAMPON, 20))
    g.ramasser(o)
    return o


def etage(b, genre):
    return b.peek(b.r32(b.r32(b.r32(0x8C47A660) + 4) + 0x14) + genre, 1)[0]


@regle("MAG-2")
def mag_vie(j):
    """Un mag nourri jusqu'au bout : chaque repas suit la table, le niveau inscrit est juste, son espèce existe et ne régresse pas."""
    g, rng = Jeu(j), random.Random(30)
    repas = sorted(c for c in pmt().codes if c[0] == 3 and pmt().fiche(c)[0xC] & 4)
    if len(repas) != 11:
        yield f"{len(repas)} sortes de repas"
    for classe in (0, 3, 6, 8):
        g.depart()
        g.classe(classe)
        o = mag_en_main(g, 0, 20, 500, 0, 0, 0)
        tables = g.b.r32(g.b.r32(PMT) + 0x2C)
        gout = rng.sample(repas, 3)
        for k in range(330):
            genre, s = g.b.peek(o + 0x136, 1)[0], g.l16(o + MAG_STATS, 6)
            c = rng.choice(gout if rng.random() < 0.8 else repas)
            if k % 10 == 9:                          # avancer : bien plus vite qu'en jeu
                s = (*s[:2], *[v + 100 * rng.randrange(4) for v in s[2:]]) if niveau_mag(s) < 186 else s
                g.b.poke(o + MAG_STATS, struct.pack("<6h", *s))
            table = struct.unpack_from("<h", pmt().mags[genre], 4)[0]
            f = struct.unpack("<6b", g.b.peek(g.b.r32(tables + 4 * table) + 8 * struct.unpack_from("<I", pmt().fiche(c))[0], 6))
            g.b.poke(TAMPON, objet(*c, 0, 0, 1))
            g(g.methode(o, 38), o, TAMPON)
            r, nouveau = g.l16(o + MAG_STATS, 6), g.b.peek(o + 0x136, 1)[0]
            if r != nourrir(s, f):
                yield f"mag {genre}, repas {c}, {s} : {r}, attendu {nourrir(s, f)}"
                break
            if g.b.peek(o + 0x138, 1)[0] != niveau_mag(r):
                yield f"niveau inscrit {g.b.peek(o + 0x138, 1)[0]}, vrai {niveau_mag(r)}"
            if nouveau >= len(pmt().mags) or etage(g.b, nouveau) < etage(g.b, genre):
                yield f"mag {genre} devient {nouveau}"
            if g.b.r32(o + 0x204) != struct.unpack_from("<h", pmt().mags[nouveau], 4)[0]:
                yield f"mag {nouveau} : table de repas {g.b.r32(o + 0x204)}"
        d = g.lire(o)                                # vivant -> ItemData -> vivant
        g.b.poke(TAMPON, d)
        g("mag_stats_from_item_data", TAMPON, FAUX)
        if g.b.peek(FAUX, 15) != pair(g.b.peek(o + MAG_STATS, 15)) or d[2] != niveau_mag(g.l16(o + MAG_STATS, 6)):
            yield f"classe {classe} : mag mal rendu, {d.hex()}"


@regle("MAG-3")
def mag_format(j):
    """Aller et retour entre ItemData et caractéristiques : exact à un point impair près ; trois photons différents au plus."""
    g, rng = Jeu(j), random.Random(31)
    for k in range(500):
        c = sorted(rng.randrange(201) for _ in range(3))
        s = [rng.randrange(201), rng.randrange(121), *[100 * n + rng.randrange(100) for n in (c[0], c[1] - c[0], c[2] - c[1], 200 - c[2])]]
        brut = struct.pack("<6h3B", *s, 0, 0, rng.randrange(16))
        g.b.poke(FAUX, brut)
        voulus = []
        for pb in rng.choices(range(8), k=rng.randrange(7)):
            g("mag_stats_add_photon_blast", FAUX, pb)
            if pb < 6 and pb not in voulus and len(voulus) < 3:
                voulus.append(pb)
            lus = [s32(g.r("mag_get_photon_blast", FAUX, i)) for i in range(3)]
            if lus != voulus + [-1] * (3 - len(voulus)):
                yield f"photons {voulus} : lus {lus}"
        brut = g.b.peek(FAUX, 15)
        g.b.poke(TAMPON, objet(2, 7, ident=k, data2=0))
        g("mag_stats_to_item_data", TAMPON, FAUX)
        d = g.b.peek(TAMPON, 20)
        if (d[0], d[1], d[2], d[12:16]) != (2, 7, 200 if niveau_mag(s) > 200 else niveau_mag(s), struct.pack("<I", k)):
            yield f"{s} : écrit {d.hex()}"
        g("mag_stats_from_item_data", TAMPON, SORTIE)
        if g.b.peek(SORTIE, 15) != pair(brut):
            yield f"{brut.hex()} : relu {g.b.peek(SORTIE, 15).hex()}"


@regle("MAG-4")
def mag_evolution(j):
    """L'évolution (classe, section, caractéristiques) donne la même espèce que l'original, qui existe, sans régresser."""
    rng = random.Random(32)
    cas = []
    for genre in (0, 1, 13, 25, 2, 14, 26, 11, 5, 29, 40):
        for classe in (0, 3, 6) if genre else range(9):
            for section in (4, 5):
                triplets = [(a, b, c) for a in (0, 1, 2) for b in (0, 1, 2) for c in (0, 1, 2)]
                for pow_, dex, mind in rng.sample(triplets, 27 if genre == 2 else 6):
                    for total in ((9, 10, 11) if genre == 0 else (34, 35, 49) if genre in (1, 13, 25) else (50, 54, 100)):
                        p = [x * (total // 7) for x in (pow_, dex, mind)]
                        cas.append((genre, classe, section, (total - sum(p), *p)))
    issues = []
    for jj in (j, origine()):
        g, l = Jeu(jj), []
        o = mag_en_main(g, 0, 20, 500, 0, 0, 0)
        depart = g.b.peek(o + 0x130, 12)
        for genre, classe, section, n in cas:
            g.classe(classe)
            g.b.poke(g.joueur + 0x814, bytes([section]))
            g.b.poke(o + 0x130, depart)
            g("item_set_code_byte1", o, genre)
            g.b.poke(o + MAG_STATS, struct.pack("<6h3B", 0, 20, *[100 * x for x in n], 0, 0, 3))
            g("mag_check_evolution", o)
            l.append(g.b.peek(o + 0x136, 1)[0])
        issues.append(l)
        if jj.fautes and jj is not j:
            yield f"original : {jj.fautes[0]}"
    b = j.b
    for (genre, classe, section, n), r, voulu in zip(cas, *issues):
        if r != voulu or r >= len(pmt().mags) or etage(b, r) < etage(b, genre) or r != genre and sum(n) < 10:
            yield f"mag {genre}, classe {classe}, section {section}, niveaux {n} : devient {r}, original {voulu}"


@regle("MAG-5")
def mag_changeur(j):
    """Les cellules de mag changent l'espèce du mag porté selon la section, sauf s'il est déjà au dernier stade."""
    g = Jeu(j)
    voulus = ((33, 29), (39, 34), (40, 40), (41, 41), (42, 42), (43, 43))
    for cellule in range(6):
        for section in range(10):
            for genre in range(0, len(pmt().mags), 1 if section < 2 else 19):
                if genre % 8 == 0:
                    g.depart()
                    g.nu()
                    o = mag_en_main(g, 0, 20, 3000, 2000, 2500, 2500, genre=0)
                    c = g.creer(objet(3, 12, cellule))
                    g.b.w32(c + 0x13C, g.joueur)
                    g("player_on_item_equipped", g.joueur, o, 1)
                g("item_set_code_byte1", o, genre)
                g.b.poke(g.joueur + 0x814, bytes([section]))
                g(g.methode(c, 42), c)
                r = g.b.peek(o + 0x136, 1)[0]
                if r != (voulus[cellule][section & 1] if etage(g.b, genre) < 4 else genre):
                    yield f"cellule {cellule}, section {section}, mag {genre} : devient {r}"


# ---- butin -----------------------------------------------------------------------------------------------------
def flux(g):
    """Les 17 générateurs du butin."""
    t = g.b.r32(g.b.r32(GENERATEUR) + 0x24)
    return [g.b.r32(t + 4 * k) for k in range(17)]


def semer(g, graine):
    for k, a in enumerate(flux(g)):
        g("PSOV2Encryption_ctor_seeded", a, graine * 17 + k)


def forcer_rares(g, chance):
    """Chaque ennemi laisse quelque chose, et chaque rare de la table chargée a cette chance. Rend leurs codes."""
    t = g.b.r32(0x8C516410)
    e, n, o = g.b.r32(t), g.b.r32(t + 4), g.b.r32(t + 12)
    g.b.poke(g.b.r32(g.b.r32(0x8C51640C) + 0x1C), b"\x64" * 51)
    codes = set()
    for a in [e + 4 * k for k in range(51)] + [o + 4 * k for k in range(n)]:
        if (r := g.b.peek(a, 4))[0]:
            g.b.poke(a, chance + r[1:])
            codes.add(r[1:])
    return codes


def butin_juste(g, d):
    """Un objet laissé doit exister, sans champ hors bornes."""
    if d[0] == 4:
        return struct.unpack_from("<I", d, 16)[0] <= MESETA_MAX
    if not pmt().existe(d):
        return False
    if d[0] == 0:
        bonus = [d[k] for k in (6, 8, 10) if d[k]]
        return d[3] <= pmt().fiche(d)[0x10] and d[4] & 0x7F <= 40 and len(set(bonus)) == len(bonus) and all(
            b <= 5 for b in bonus) and all(-10 <= s8(d[k]) <= 100 for k in (7, 9, 11))
    if d[0] == 1 and d[1] < 3:
        dfp, evp = struct.unpack_from("<2h", d, 6)
        return d[5] <= 4 and 0 <= dfp <= pmt().fiche(d)[0x12] and 0 <= evp <= pmt().fiche(d)[0x13]
    return d[0] != 3 or d[5] == empilable(d)


def tirer(g, quoi, a, zone):
    g.b.poke(TAMPON, b"\xEE" * 20)
    if quoi:
        g("item_drop_generate_box_item", g.b.r32(GENERATEUR), zone, TAMPON)
    else:
        g("item_drop_generate_enemy_item", g.b.r32(GENERATEUR), a, zone, TAMPON)
    return g.b.peek(TAMPON, 20)


CAS_BUTIN = [(k % 5 == 4, k % 52, k % 10) for k in range(260)]


@regle("BUTIN-1")
def butin_original(j):
    """Même graine : même objet et même nombre de tirages que l'original ; chaque objet laissé existe, champs bornés."""
    issues = []
    for jj in (j, origine()):
        g, l = Jeu(jj), []
        semer(g, 160)
        for quoi, a, zone in CAS_BUTIN:
            l.append((tirer(g, quoi, a, zone), b"".join(g.b.peek(x, 8) for x in flux(g))))
        for chance in (b"\xFF", b"\xE0"):            # les rares, presque sûrs puis 1 fois sur 10
            forcer_rares(g, chance)
            for quoi, a, zone in CAS_BUTIN[:104]:
                l.append((tirer(g, quoi, a, zone), b"".join(g.b.peek(x, 8) for x in flux(g))))
        issues.append((l, b"".join(g.b.peek(x, 0xE8) for x in flux(g))))
    g = Jeu(j)
    for cas, (d, e), (d0, e0) in zip(CAS_BUTIN + CAS_BUTIN[:104] * 2, issues[0][0], issues[1][0]):
        if d != d0 or e != e0:
            yield f"{cas} : {d.hex()}, original {d0.hex()}{', tirages décalés' if e != e0 else ''}"
            return
        if d != objet(ident=VIDE) and not butin_juste(g, d):
            yield f"{cas} : {d.hex()} n'existe pas"
    if issues[0][1] != issues[1][1]:
        yield "générateurs dans un autre état que ceux de l'original"


@regle("BUTIN-2")
def butin_rares(j):
    """Un objet de la table des rares n'est laissé que hors quête, hors défi et sans triche ; sinon, aucun rare."""
    g = Jeu(j)
    semer(g, 161)
    attendus = forcer_rares(g, b"\xFF")
    for drapeau in (0, EN_QUETE, DEFI, TRICHEUR):
        if drapeau:
            g.b.w32(drapeau, 1)
        vus = 0
        for k in range(120):
            d = tirer(g, k % 4 == 3, 1 + k % 50, k % 10)
            if d == objet(ident=VIDE) or d[0] == 4:
                continue
            g.b.poke(TAMPON, d)
            rare = g.r("item_is_rare", TAMPON)
            vus += rare and d[:3] in attendus
            if drapeau and rare:
                yield f"drapeau {drapeau:08X} : {d.hex()} laissé"
        if not drapeau and vus < 10:
            yield f"{vus} rares seulement, chances au maximum"
        if drapeau:
            g.b.w32(drapeau, 0)


@regle("BUTIN-3")
def butin_combat(j):
    """Les règles d'un combat, ou le défi, effacent l'objet interdit et lui seul ; un disque reste sous le niveau permis."""
    g, rng = Jeu(j), random.Random(33)
    codes = sorted(pmt().codes)
    objets = [au_hasard(rng, c) for c in rng.sample(codes, 60) + [(3, 9, 0), (1, 3, 60)]] + [
        objet(3, 2, n, 0, n % 19) for n in (0, 4, 14, 29)] + [objet(4, data2=77), objet(2, 0)]
    for nom, valeurs in (("enabled", (0,)), ("weapon_and_armor_mode", (0, 1, 2, 3)), ("mag_mode", (0, 1)), ("tool_mode", (0, 1, 2)),
                         ("tech_disk_mode", (0, 1, 2)), ("forbid_scape_dolls", (0, 1)), ("meseta_mode", (0, 1, 2))):
        for v in valeurs:
            g("battle_rules_reset", REGLES_COMBAT)
            g("battle_rules_set_enabled", REGLES_COMBAT, nom != "enabled")
            if nom != "enabled":
                g(f"battle_rules_set_{nom}", REGLES_COMBAT, v)
            if nom == "tech_disk_mode" and v == 2:
                g("battle_rules_set_max_tech_level", REGLES_COMBAT, 5)
            for d in objets:
                g.b.poke(TAMPON, d)
                rare = g.r("item_is_rare", TAMPON)
                g("item_drop_apply_mode_restrictions", g.b.r32(GENERATEUR), TAMPON)
                r, voulu = g.b.peek(TAMPON, 20), d
                interdit = {"weapon_and_armor_mode": d[0] < 2 and (v == 2 or v == 3 and rare), "mag_mode": d[0] == 2 and v == 1,
                            "tool_mode": d[0] == 3 and v == 2, "tech_disk_mode": d[:2] == b"\3\2" and v == 1,
                            "forbid_scape_dolls": d[:2] == b"\3\x09" and v == 1, "meseta_mode": d[0] == 4 and v == 1}.get(nom)
                if interdit:
                    voulu = objet(ident=VIDE)
                elif nom == "tech_disk_mode" and v == 2 and d[:2] == b"\3\2":
                    voulu = d[:2] + bytes([d[2] % g.r("battle_rules_get_max_tech_level", REGLES_COMBAT)]) + d[3:]
                if r != voulu:
                    yield f"{nom} = {v} : {d.hex()} devient {r.hex()}"
    g("battle_rules_reset", REGLES_COMBAT)
    g.b.w32(DEFI, 1)                                 # défi : ni rare, ni meseta, ni unités 33 à 38
    for d in objets + [objet(1, 3, n) for n in range(0x44)]:
        g.b.poke(TAMPON, d)
        rare = g.r("item_is_rare", TAMPON)
        g("item_drop_apply_mode_restrictions", g.b.r32(GENERATEUR), TAMPON)
        interdit = rare or d[0] == 4 or d[:2] == b"\1\3" and 0x33 <= d[2] <= 0x38
        if g.b.peek(TAMPON, 20) != (objet(ident=VIDE) if interdit else d):
            yield f"défi : {d.hex()} devient {g.b.peek(TAMPON, 20).hex()}"
    g.b.w32(DEFI, 0)


# ---- meuleuses et matériaux --------------------------------------------------------------------------------------
@regle("MEUL-1")
def meuleuses(j):
    """Chaque meuleuse ajoute 1, 2 ou 3 à l'arme en main, sans dépasser son maximum d'ItemPMT."""
    g = Jeu(j)
    armes = {}
    for c in sorted(c for c in pmt().codes if c[0] == 0):
        armes.setdefault(pmt().fiche(c)[0x10], c)
    for maxi, code in armes.items():
        for outil in range(3):
            g.depart()
            g.nu()
            arme = g.creer(objet(*code))
            g.ramasser(arme)
            g("player_on_item_equipped", g.joueur, arme, 6)
            m = g.creer(objet(3, 10, outil))
            g.ramasser(m)
            grind = 0
            for k in range(min(maxi // (outil + 1) + 2, 30)):
                if k == 5 and maxi > 30:             # sauter au bout
                    grind = maxi - 8
                    g.b.poke(arme + 0x1E4, bytes([grind]))
                grind = min(maxi, grind + outil + 1)
                g(g.methode(m, 42), m)
                if g.b.peek(arme + 0x1E4, 2) != bytes([grind, maxi]) or g.lire(arme)[3] != grind:
                    yield f"arme {code}, meuleuse {outil} : {g.b.peek(arme + 0x1E4, 2).hex()}, attendu {grind} sur {maxi}"


@regle("MAT-1")
def materiaux(j):
    """Un matériau ajoute sa dose à une caractéristique, sans dépasser le maximum de la classe ; 250 PV et PT au plus."""
    g = Jeu(j)
    p = g.joueur
    for classe in range(9):
        g.depart()
        g.nu()
        g.classe(classe)
        maxi = g.l16(g.r("get_player_max_stats", p), 7)
        androide = bool(CLASSES[classe] & 0x10)
        for m, (champ, dose) in enumerate(((0, 2), (1, 2), (2, 2), (None, 2), (None, 2), (4, 2), (5, 20), (6, 2))):
            o = g.creer(objet(3, 11, m))
            g.ramasser(o)
            for recul in (500, dose + 1, dose, dose - 1, 1, 0):
                s = [max(0, v - recul) for v in maxi]
                g.b.poke(p + 0xC00, struct.pack("<7h", *s))
                hp, tp = max(0, 250 - recul), max(0, 250 - recul)
                g.b.poke(p + 0x19C, struct.pack("<2h", hp, tp))
                g(g.methode(o, 42), o)
                if champ is not None and not (androide and m == 1):
                    s[champ] = min(maxi[champ], s[champ] + dose)
                hp += 2 * (m == 3 and hp < 250)
                tp += 2 * (m == 4 and tp < 250 and not androide)
                r = g.l16(p + 0xC00, 7)
                if list(r) != s or g.l16(p + 0x19C, 2) != (hp, tp):
                    yield f"classe {classe}, matériau {m}, recul {recul} : {r} {g.l16(p + 0x19C, 2)}, attendu {s} {hp, tp}"
                lus = [s32(g.r(f"player_get_{x}_materials", p)) for x in ("hp", "tp")]
                if lus != [min(250, hp), min(250, tp)]:
                    yield f"classe {classe} : {lus} matériaux comptés pour {hp, tp}"
            g("TItem_discard", o)
