"""Quêtes d'origine de PSO Ver.2 : scripts .bin, scripts de zone, placements .dat (phase 158, lot A).

Quete(octets) suit le script depuis ses points d'entrée, comme la machine du jeu ; fautes() rend ce qui plante, ce
qui fige et ce qui sort des tampons. etages_dat() rend les placements d'un .dat sous forme de Jeu, pour les
vérificateurs de test_donnees_placements, _portes et _positions. Tout prend des octets : une quête nouvelle aussi."""
import functools
import re
import struct
import unittest

from common import EXE, functions, needs
from test_donnees_lecture import (CARTES_NORMAL, CARTES_ULTIME, DISC, ENNEMIS, OBJETS, SOURCE, Defaut, Jeu, chaine,
                                  disque, gsl, mot, noms_cartes, table_creation)
from test_donnees_placements import capacite, jeux, salles_de, salles_par_carte, semantique, structure
from test_donnees_portes import teleporteurs, verrous
from test_donnees_positions import au_sol, hors_sol, sol

# Table 8C3235C8 : 512 paires {décodeur, traitant} ; 0xF8 x donne l'opcode 0x100 + x. Le format est celui du
# décodeur : B 8 bits, W 16, L 32, S chaîne, b et w listes précédées de leur compte (doc 36 §6).
OPCODES = 0x8C3235C8
DECODEURS = {0x8C16C6F0: "", 0x8C16C704: "B", 0x8C16C730: "BB", 0x8C16C770: "BL", 0x8C16C7C8: "L", 0x8C16C810: "LL",
             0x8C16C878: "LLS", 0x8C16C928: "LB", 0x8C16C97C: "W", 0x8C16C9C8: "BW", 0x8C16CA24: "BBW",
             0x8C16CA90: "BLW", 0x8C16CB0C: "Wb", 0x8C16CB8C: "Bw", 0x8C16CC20: "S", 0x8C16CC88: "LS",
             0x8C16CD18: "BS", 0x8C16CD90: "W", 0x8C16CDDC: "WB"}
TAMPON = {"LLS": 512}                                    # tampon de pile des chaînes ; 1024 pour S, LS et BS
LISTE_MAX = {"b": 18, "w": 17}                           # qop_getargs_WB, qop_getargs_BW_1
PILE = 16                                                # quest_call_stack : 16 retours
ABSENTE = 0xFFFFFFFF                                     # TQuestThread_ctor 8C173954 : boucle sans fin
RET, SYNC, EXIT, LETI, SET, CLEAR = 0x01, 0x02, 0x03, 0x09, 0x10, 0x11
JMP, CALL, JMP_SWITCH, CALL_SWITCH, ETAGE, TABLEAU, DESIGNE, INTERRUPTEUR, EVENEMENT = \
    0x28, 0x29, 0x40, 0x41, 0x95, 0xCB, 0xC4, 0x90, 0xB8
# Argument qui porte une étiquette de fil ou de rappel : thread, thread_stg, fins de quête, étage, tableau
FILS = {0x04: 0, 0xB1: 0, 0xA1: 0, 0xA2: 0, 0xA5: 0, 0xBA: 0, ETAGE: 1, TABLEAU: 1}
SAUTS = {0x2A: 0, 0x2B: 0, **{op: 2 for op in range(0x2C, 0x40)}}                  # sauts conditionnels
SPHERES = {0x8C, 0x8D, 0x8E, 0x8F, 0x94, 0x97}           # x, y, z, rayon, étiquette dans R[r]…R[r+4]
REUSSITE = 255                                           # R255 = 1 : quête réussie (doc 36)


@functools.lru_cache(None)
def formats():
    return {i: DECODEURS[mot(OPCODES + 8 * i)] for i in range(512) if mot(OPCODES + 8 * i)}


class Quete:
    """Script décodé en suivant les sauts. ops : {adresse: (opcode, arguments, adresse suivante)}."""

    def __init__(self, d, entrees=(0,)):
        self.d, self.defauts = d, []
        if len(d) < 0x14:
            raise Defaut("quête : en-tête coupé")
        # quest_context_init 8C16C328 : code, étiquettes, registres (0x400 octets mis à zéro après l'image)
        self.code, self.etiq, self.fin = struct.unpack_from("<3I", d, 0)
        if not 0x14 <= self.code < self.etiq <= self.fin <= len(d) or (self.fin - self.etiq) % 4:
            raise Defaut("quête : en-tête faux")
        self.langue, self.numero = struct.unpack_from("<2H", d, 0x10)
        self.etiquettes = struct.unpack_from(f"<{(self.fin - self.etiq) // 4}I", d, self.etiq)
        self.ops, self.entrees, self.appels = {}, {}, {}
        self.designations, self.interrupteurs, self.ecrits = [], set(), set()
        self.evenements = set()
        a_faire = [(n, "entrée") for n in entrees]
        while a_faire:
            n, d_ou = a_faire.pop()
            if n in self.entrees:
                continue
            pc = self.etiquettes[n] if n < len(self.etiquettes) else ABSENTE
            self.entrees[n] = None if pc == ABSENTE else pc
            if pc == ABSENTE:
                self.defauts.append(f"étiquette {n} absente ({d_ou})")
            else:
                a_faire += self.suivre(pc)

    def lire(self, pc):
        """Décode l'instruction à pc : (opcode, arguments, suivante)."""
        d, o, fin = self.d, self.code + pc, self.etiq
        if o >= fin:
            raise Defaut(f"{pc:#x} : sortie du code")
        op, p = d[o], o + 1
        if op == 0xF8:
            op, p = 0x100 + d[p], p + 1
        if op not in formats():
            raise Defaut(f"{pc:#x} : opcode {op:#x} sans traitant")
        args = []
        for c in formats()[op]:
            if c == "S":
                e = d.find(b"\0", p, fin)
                if e < 0:
                    raise Defaut(f"{pc:#x} : chaîne sans fin")
                args.append(d[p:e])
                p = e + 1
            elif c in "bw":
                n, t, p = d[p], "B" if c == "b" else "H", p + 1
                args.append(struct.unpack_from(f"<{n}{t}", d, p))
                p += n * struct.calcsize(t)
                if n > LISTE_MAX[c]:
                    raise Defaut(f"{pc:#x} : liste de {n}")
            else:
                n = {"B": 1, "W": 2, "L": 4}[c]
                args.append(int.from_bytes(d[p:p + n], "little"))
                p += n
            if p > fin:
                raise Defaut(f"{pc:#x} : instruction coupée")
        return op, args, p - self.code

    def cibles(self, op, a):
        """(étiquettes de saut, étiquettes d'appel) d'une instruction."""
        if op == JMP:
            return [a[0]], []
        if op in SAUTS:
            return [a[SAUTS[op]]], []
        if op == JMP_SWITCH:
            return list(a[1]), []
        if op == CALL:
            return [], [a[0]]
        if op == CALL_SWITCH:
            return [], list(a[1])
        return [], []

    def suivre(self, pc):
        """Décode en ligne droite depuis pc ; rend les étiquettes rencontrées, avec leur origine."""
        r, regs = [], {}
        while pc not in self.ops:
            try:
                op, a, suite = self.lire(pc)
            except Defaut as e:
                self.defauts.append(str(e))
                break
            self.ops[pc] = op, a, suite
            lieu = f"{pc:#x} {functions()[mot(OPCODES + 8 * op + 4)][0]}" if op in FILS or op in SPHERES else f"{pc:#x}"
            sauts, appels = self.cibles(op, a)
            r += [(n, lieu) for n in sauts + appels]
            if op in FILS:
                r.append((a[FILS[op]], lieu))
            if op in (LETI, SET, CLEAR):                 # constantes connues le long de la ligne droite
                regs[a[0]] = a[1] if op == LETI else int(op == SET)
                self.ecrits.add((a[0], regs[a[0]]))
            elif op in SPHERES and a[0] + 4 in regs:
                r.append((regs[a[0] + 4], lieu))
            elif op == INTERRUPTEUR:
                self.interrupteurs.add(a[0])
            elif op == EVENEMENT:
                self.evenements.add(a[0])
            elif op == DESIGNE:
                self.designations.append(tuple(regs.get(a[0] + k) for k in range(4)))
            if op in (RET, EXIT, JMP):
                break
            pc = suite
        return r

    def suivantes(self, pc):
        op, a, suite = self.ops[pc]
        s = [] if op in (RET, EXIT, JMP) else [suite]
        for n in self.cibles(op, a)[0]:
            if self.entrees.get(n) is not None:
                s.append(self.entrees[n])
        return [x for x in s if x in self.ops]

    def atteintes(self, pc):
        vu, pile = set(), [pc] if pc in self.ops else []
        while pile:
            p = pile.pop()
            if p not in vu:
                vu.add(p)
                pile += self.suivantes(p)
        return vu


# ---------------------------------------------------------------------------------------------
# Placements d'une quête et étiquettes qu'ils désignent
# ---------------------------------------------------------------------------------------------

# Objets qui lancent un fil : TObjComputer (étiquette param4, toujours dans la quête ; TMotorcycle dérive aussi
# de TObjMesBase, mais son update_idle 8C080C74 est vide : jamais visable, étiquette sans effet) ; TOQuestTriggerBase et
# TOAttackableCol (étiquette param6 ; script de la quête si param5 va de 100 à 999, script de zone sinon)
PANNEAUX = {"TObjComputer"}
DECLENCHEURS = {"TOCapsuleAncient01", "TOComputerMachine01", "TOMonumentAncient01"}
FRAPPES = {"TOAttackableCol"}


def etages_dat(nom, d, cartes=None):
    """{étage: Jeu} d'un .dat : blocs {genre 1 objets, 2 ennemis, 3 événements ; taille ; étage ; taille des données},
    fin sur le genre 0 (quest_dat_load_floor_sets 8C1501D4). cartes(étage) : cartes où l'étage est joué."""
    blocs, p = {}, 0
    while True:
        if p + 16 > len(d):
            raise Defaut("dat : bloc de fin absent")
        genre, total, etage, n = struct.unpack_from("<4I", d, p)
        if genre == 0:
            break
        if genre not in (1, 2, 3) or etage >= 0x12 or n + 16 > total or p + total > len(d) or not total:
            raise Defaut(f"dat : bloc faux à {p:#x}")
        if (etage, genre) in blocs:
            raise Defaut(f"dat : bloc {genre} de l'étage {etage} en double")
        blocs[etage, genre] = d[p + 16:p + 16 + n]
        p += total
    return {e: Jeu(f"{nom} étage {e}", e, *(blocs.get((e, g), b"") for g in (1, 2, 3)), cartes(e) if cartes else ())
            for e in sorted({e for e, _ in blocs})}


def classe(table, zone, t):
    f = table_creation(table, zone).get(t)
    return functions()[f[0]][0].removesuffix("_create") if f else ""


def fils_des_placements(j):
    """(étiquettes du script de quête, étiquettes du script de zone) que désignent les PNJ et les objets.
    TObjNpcBase_update_talk 8C120DA0 : param4 de 100 à 999 = quête, au-delà = zone ; param5 = étiquette."""
    quete, zone = set(), set()
    for e in j.ennemis:
        if classe(ENNEMIS, j.zone, e.type).startswith("TObjNpc") and int(e.p[4]) > 0:
            if int(e.p[3]) >= 100:
                (quete if int(e.p[3]) < 1000 else zone).add(int(e.p[4]))
    for o in j.objets:
        c, (a, b, e) = classe(OBJETS, j.zone, o.type), o.p456
        if c in PANNEAUX and a:
            quete.add(a)
        elif (c in DECLENCHEURS and a < 0x100 or c in FRAPPES) and e > 0:      # param4 >= 0x100 : jamais actif
            (quete if 100 <= b <= 999 else zone).add(e)
    return quete, zone


# ---------------------------------------------------------------------------------------------
# Vérificateurs
# ---------------------------------------------------------------------------------------------


def boucles(q):
    """Adresses prises dans une boucle sans sync : la machine ne rend jamais la main."""
    g = {p: [s for s in q.suivantes(p) if q.ops[s][0] != SYNC] for p in q.ops if q.ops[p][0] != SYNC}
    entrants = {p: 0 for p in g}
    for s in (s for v in g.values() for s in v):
        entrants[s] += 1
    libres = [p for p, n in entrants.items() if not n]
    while libres:
        for s in g.pop(libres.pop()):
            entrants[s] -= 1
            if not entrants[s]:
                libres.append(s)
    return {p for p in g if q.ops[p][0] not in (RET, EXIT)}


def profondeur(q):
    """Plus longue chaîne d'appels depuis une entrée ; infinie si un appel revient sur lui-même."""
    memo = {}

    def suite(pc):
        if pc in memo:
            return memo[pc]
        memo[pc] = float("inf")                          # encore ouvert : récursion
        n = [1 + suite(q.entrees[e]) for p in q.atteintes(pc) for e in q.cibles(*q.ops[p][:2])[1]
             if q.entrees.get(e) is not None]
        memo[pc] = max(n, default=0)
        return memo[pc]
    return max((suite(p) for p in q.entrees.values() if p is not None), default=0)


def fautes(q):
    """Ce qui plante ou fige le jeu."""
    r = list(q.defauts)
    for pc, (op, a, _) in sorted(q.ops.items()):
        f = formats()[op]
        if "S" in f:
            s = a[f.index("S")]
            if len(s) >= TAMPON.get(f, 1024):
                r.append(f"{pc:#x} : chaîne de {len(s)} octets")
            if b">" in re.sub(rb"<[^>]{0,63}>", b"", s):
                r.append(f"{pc:#x} : « > » seul, quest_text_expand_tags 8C172F40 ne finit pas")
        if op == ETAGE and a[0] > 0x11:
            r.append(f"{pc:#x} : étage {a[0]}")          # quest_set_floor_handler 8C173924 : boucle sans fin
    b = boucles(q)
    if b:
        r.append(f"{min(b):#x} : boucle sans sync")
    if profondeur(q) > PILE:
        r.append(f"appels imbriqués : {profondeur(q)} > {PILE}")
    for d in q.designations:
        r += designation(d)
    return r


def designation(d):
    """map_designate R[r..] = étage, genre, variante, fichier ; None = valeur inconnue (quest_map_designate 8C1503D4)."""
    etage, genre, variante, fichier = d
    if None in (etage, genre, variante):
        return []
    if not 0 <= etage < 0x12 or genre not in (0, 1, 2, 3):
        return [f"désignation {d}"]
    if genre in (0, 2):
        for t in (CARTES_NORMAL, CARTES_ULTIME):
            if not 0 <= variante < len(noms_cartes(t, etage)):
                return [f"désignation {d} : pas de carte"]
    return []


def balises_ouvertes(q):
    """Textes perdus : « < » sans « > », quest_text_expand_tag 8C172D80 avale jusqu'à 64 octets."""
    r = set()
    for pc, (op, a, _) in q.ops.items():
        for s in (x for x in a if isinstance(x, bytes)):
            if re.search(rb"<[^>]*$|<[^>]{64}", s):
                r.add(pc)
    return r


def cartes_designees(q):
    """cartes(étage) d'après les map_designate du script ; variante 0 sans désignation."""
    v = {e: var for e, _, var, _ in q.designations if None not in (e, var)}
    return lambda e: tuple(sorted({n[min(v.get(e, 0), len(n) - 1)] for t in (CARTES_NORMAL, CARTES_ULTIME)
                                   if (n := noms_cartes(t, e))}))


# ---------------------------------------------------------------------------------------------
# Disque d'origine
# ---------------------------------------------------------------------------------------------

LANGUES = "JEGFS"                                        # ordre de la table des scripts de zone 8C324710
ZONES_NORMAL, ZONES_ULTIME = 0x8C324710, 0x8C324788      # [langue * 6 + région] (quest_data_create_for_area 8C173658)
REGION = {1: 2, 2: 2, 3: 3, 4: 3, 5: 3, 6: 4, 7: 4, 13: 4, 8: 5, 9: 5, 10: 5}       # ville : 0 hors ligne, 1 en ligne

V, E, D, G = "vague jamais créée", "événement sans ennemi", "événement en double", "groupe jamais créé"
L = "événement jamais lancé"
# Mêmes genres de restes que pour les cartes (voir test_donnees_placements) ; aucun ne peut figer le jeu.
ANOMALIES = {
    (1, 1): {(G, 8, 1)}, (2, 1): {(G, 8, 3), (G, 2, 1), (G, 16, 2)}, (6, 1): {(E, 21)}, (7, 1): {(V, 5, 1)},
    (8, 1): {(V, 5, 1)}, (8, 2): {(D, 1311), (D, 131), (G, 5, 1)},
    (10, 3): {(V, 30, 1), (V, 30, 2), (V, 31, 1), (V, 31, 2), (V, 31, 3)}, (10, 4): {(E, 402), (E, 352)},
    (10, 5): {(L, 612)}, (11, 3): {(E, 311), (V, 31, 1)}, (11, 4): {(E, 401), (E, 4011), (E, 2211)},
    (12, 4): {(E, 401), (E, 4011), (E, 2112)}, (13, 4): {(E, 401), (E, 4011)},
    (13, 5): {(L, 302), (L, 602), (L, 7114), (E, 711), (E, 712), (E, 713), (E, 7114),
              (V, 70, 1), (V, 70, 2), (V, 70, 3), (V, 70, 4)},
    (14, 4): {(E, 402), (E, 352)}, (17, 3): {("enchaîne un événement absent", 331, 3311)},
    (17, 4): {(E, 402), (E, 4021)}, (23, 8): {(V, 50, 1), (V, 50, 2)}, (25, 10): {(G, 363, 1)}}
# Portes dont ni clé, ni événement, ni switch_on ne pose le drapeau : fermées, sauf passe. Les quêtes 13 et 25 ont un
# passe (masterkey_on, opcode C5), que verrous() ne suit pas. Pas vérifié en jeu.
VERROUS = {
    (5, 2): {(0x80, 79, 9)}, (11, 4): {(0xC2, 100, 14)},
    (13, 5): {(0xC2, 143, 25), (0xC2, 144, 26), (0xC2, 155, 37), (0xCE, 136, 82), (0xCE, 165, 82)},
    (25, 10): {(0x145, 46, 51), (0x145, 55, 53), (0x145, 62, 46), (0x145, 75, 40), (0x145, 76, 41), (0x145, 98, 39),
               (0x145, 135, 44), (0x145, 136, 45), (0x145, 153, 42), (0x145, 154, 43), (0x145, 193, 53),
               (0x145, 194, 52), (0x145, 195, 50), (0x145, 197, 49), (0x145, 198, 48), (0x145, 200, 55),
               (0x19, 199, 55)}}
SANS_SOL = {(21, 12): {(0xC1, 1, (8, 9, -210))}}         # De Rol Le, comme hors quête
# Quête 21 en japonais : « <color 57 » n'a pas de « > ». La fin du message ne s'affiche pas.
TEXTE_PERDU = {("QUEST21", "J"): 1}


@functools.lru_cache(None)
def numeros():
    return sorted(int(m[1]) for n in disque().noms if (m := re.fullmatch(r"QUEST/QUEST(\d\d)_E\.BIN", n)))


@functools.lru_cache(None)
def quete(n, langue="E"):
    """(Quete, {étage: Jeu}) d'une quête du disque ; le .dat est commun aux langues."""
    d = disque().lire(f"QUEST/QUEST{n:02}_{langue}.BIN")
    etages = etages_dat(f"quête {n}", disque().lire(f"QUEST{n:02}_J.DAT"), cartes_designees(Quete(d)))
    return Quete(d, [0] + sorted(set().union(*(fils_des_placements(j)[0] for j in etages.values())))), etages


@functools.lru_cache(None)
def scripts_de_zone():
    """{nom: versions} : le même nom existe dans plusieurs GSL, et parfois à la racine."""
    d, r = disque(), {}
    for n in d.noms:
        if re.fullmatch(r"GSL_\w+\.GSL", n):
            for k, v in gsl(d.lire(n)).items():
                if re.fullmatch(r"map_\w+\.bin", k):
                    r.setdefault(k, set()).add(v)
        elif re.fullmatch(r"MAP_\w+\.BIN", n):
            r.setdefault(n.lower(), set()).add(d.lire(n))
    return r


def lineaire(q):
    """Décode tout le code à la suite, sans suivre les sauts ; rend les débuts d'instruction."""
    r, pc = set(), 0
    while pc < q.etiq - q.code:
        r.add(pc)
        pc = q.lire(pc)[2]
    return r


@needs(EXE, SOURCE)
class Scripts(unittest.TestCase):
    def test_table_des_opcodes(self):
        """369 opcodes servis (doc 36), et ceux que ce module interprète portent bien le nom attendu."""
        self.assertEqual(len(formats()), 369)
        for op, nom in {RET: "01_ret", SYNC: "02_sync", EXIT: "03_exit", LETI: "09_leti", JMP: "28_jmp",
                        CALL: "29_call", JMP_SWITCH: "40_switch_jmp", CALL_SWITCH: "41_switch_call",
                        ETAGE: "95_set_floor_handler", TABLEAU: "CB_set_quest_board_handler", EVENEMENT: "B8_setevt",
                        DESIGNE: "C4_map_designate", INTERRUPTEUR: "90_switch_on", 0x8C: "8C_at_coords_call"}.items():
            self.assertEqual(functions()[mot(OPCODES + 8 * op + 4)][0], "qop_" + nom)

    def test_quetes(self):
        """Les quêtes du disque, en cinq langues : rien qui plante ou qui fige, et la réussite est atteignable."""
        self.assertGreater(len(numeros()), 20)
        for n in numeros():
            for i, l in enumerate(LANGUES):
                with self.subTest(f"{n} {l}"):
                    q, _ = quete(n, l)
                    self.assertEqual(fautes(q), [])
                    self.assertEqual((q.langue, q.numero), (i, n))
                    self.assertIn((REUSSITE, 1), q.ecrits)
                    self.assertGreater(len(q.ops), 200)

    def test_decodage_complet(self):
        """Tout le code se lit à la suite, et chaque étiquette tombe sur un début d'instruction."""
        for n in numeros():
            for l in LANGUES:
                q, _ = quete(n, l)
                debuts = lineaire(q)
                self.assertEqual([x for x in q.etiquettes if x != ABSENTE and x not in debuts], [], (n, l))

    def test_langues_d_accord(self):
        """Les cinq versions d'une quête désignent les mêmes cartes, portes, étages et événements."""
        for n in numeros():
            def trame(q):
                return (sorted(q.designations), q.interrupteurs, q.evenements,
                        sorted((a[0], a[1]) for op, a, _ in q.ops.values() if op == ETAGE))
            for l in LANGUES:
                self.assertEqual(trame(quete(n, l)[0]), trame(quete(n)[0]), (n, l))

    @unittest.skipIf(DISC, "exceptions du disque d'origine")
    def test_textes_complets(self):
        perdus = {(f"QUEST{n:02}", l): len(b) for n in numeros() for l in LANGUES
                  if (b := balises_ouvertes(quete(n, l)[0]))}
        self.assertEqual(perdus, TEXTE_PERDU)

    def test_scripts_de_zone(self):
        """Scripts des PNJ et des capsules, hors quête : chaque étiquette désignée par un placement existe, dans
        les cinq langues, en normal et en Ultimate ; tout le script est sain."""
        voulues = {r: set() for r in range(6)}
        for j in list(jeux().values()) + [j for n in numeros() for j in quete(n)[1].values()]:
            z = fils_des_placements(j)[1]
            if j.zone:
                self.assertTrue(not z or j.zone in REGION, j.nom)
                if z:
                    voulues[REGION[j.zone]] |= z
            else:
                voulues[1] |= z
                if j.nom not in ("city00_00_d", "city00_00_c1"):       # bataille et défi : en ligne seulement
                    voulues[0] |= z
        for k in range(30):
            for t in (ZONES_NORMAL, ZONES_ULTIME):
                nom = chaine(mot(t + 4 * k))
                self.assertIn(nom, scripts_de_zone())
                for d in scripts_de_zone()[nom]:
                    q = Quete(d, sorted(voulues[k % 6]))
                    self.assertTrue(q.entrees, nom)
                    self.assertEqual(fautes(q), [], nom)
                    tout = Quete(d, [i for i, x in enumerate(q.etiquettes) if x != ABSENTE])
                    self.assertEqual(fautes(tout), [], nom)


@needs(EXE, SOURCE)
class PlacementsDeQuete(unittest.TestCase):
    def test_structure(self):
        for n in numeros():
            q, etages = quete(n)
            for j in etages.values():
                with self.subTest(j.nom):
                    self.assertEqual(structure(j, salles_par_carte(j)), [])
                    self.assertEqual(teleporteurs(j, [sol(c) for c in j.cartes]), [])
            self.assertEqual(capacite([[j] for j in etages.values()]), [], n)
            self.assertIn(0, etages)                     # la ville
            for e, genre, _, _ in q.designations:        # genre 0 : l'étage vient du .dat
                self.assertTrue(genre or e in etages, (n, e))

    @unittest.skipIf(DISC, "exceptions du disque d'origine")
    def test_semantique(self):
        sem, ver, pos = {}, {}, {}
        for n in numeros():
            q, etages = quete(n)
            for e, j in etages.items():
                for r, v in ((sem, semantique(j, q.evenements)), (ver, verrous(j, q.interrupteurs)),
                             (pos, {x for c in j.cartes for x in hors_sol(au_sol(j), salles_de(c), sol(c))})):
                    if v:
                        r[n, e] = v
        self.assertEqual(sem, ANOMALIES)
        self.assertEqual(ver, VERROUS)
        self.assertEqual(pos, SANS_SOL)


def image(code, etiquettes, entrees=(0,)):
    """Quête minimale : code et étiquettes donnés."""
    code = code + b"\0" * (-len(code) % 4)
    t = 0x1D4 + len(code)
    d = struct.pack("<4I2H", 0x1D4, t, t + 4 * len(etiquettes), ABSENTE, 1, 1).ljust(0x1D4, b"\0")
    return Quete(d + code + struct.pack(f"<{len(etiquettes)}I", *etiquettes), entrees)


@needs(EXE, SOURCE)
class Mutations(unittest.TestCase):
    def vue(self, q, motif):
        f = fautes(q)
        self.assertTrue(any(motif in x for x in f), f)

    def test_scripts_faux(self):
        """Chaque piège du moteur, dans un script de quelques octets."""
        self.assertEqual(fautes(image(b"\x10\xff\x01", [0])), [])
        self.vue(image(b"\x05\x01", [0]), "opcode 0x5 sans traitant")
        self.vue(image(b"\x28\x01\x00", [0, ABSENTE]), "étiquette 1 absente")
        self.vue(image(b"\x28\x07\x00", [0]), "étiquette 7 absente")
        self.vue(image(b"\x10\x01\x10\x02", [0]), "sortie du code")
        self.vue(image(b"\x5aa > b\0\x01", [0]), "« > » seul")
        self.assertEqual(fautes(image(b"\x5aa <hero name> b\0\x01", [0])), [])
        self.vue(image(b"\x5a" + b"a" * 1024 + b"\0\x01", [0]), "chaîne de 1024")
        self.vue(image(b"\x28\x00\x00", [0]), "boucle sans sync")
        self.assertEqual(fautes(image(b"\x02\x28\x00\x00", [0])), [])
        self.vue(image(b"\x29\x00\x00\x01", [0]), "appels imbriqués")
        self.vue(image(b"\x95" + struct.pack("<2I", 18, 0) + b"\x01", [0]), "étage 18")
        pose = b"".join(struct.pack("<BBI", LETI, 60 + k, v) for k, v in enumerate((3, 0, 9, 0)))
        self.vue(image(pose + b"\xc4\x3c\x01", [0]), "pas de carte")
        rappel = struct.pack("<BBI", LETI, 64, 5) + b"\x8c\x3c\x01"
        self.vue(image(rappel, [0]), "étiquette 5 absente")
        liste = b"\x40\x00\x12" + b"\0\0" * 18
        self.vue(image(liste + b"\x01", [0]), "liste de 18")

    def test_quete_abimee(self):
        """Étiquette effacée ou décalée, chaîne sans fin, réussite ôtée : sur une copie d'une vraie quête."""
        d = disque().lire("QUEST/QUEST01_E.BIN")
        code, etiq = struct.unpack_from("<2I", d, 0)
        q, etages = quete(1)
        entrees = sorted(q.entrees)
        for n in (150, 250, 310):                        # étage 0, réussite, un PNJ
            x = bytearray(d)
            struct.pack_into("<I", x, etiq + 4 * n, ABSENTE)
            self.vue(Quete(bytes(x), entrees), f"étiquette {n} absente")
            struct.pack_into("<I", x, etiq + 4 * n, q.etiquettes[n] + 1)
            with self.assertRaises((Defaut, AssertionError)):
                y = Quete(bytes(x), entrees)
                debuts = lineaire(y)
                self.assertTrue(all(e in debuts for e in y.etiquettes if e != ABSENTE))
        pc = next(p for p, (op, a, _) in q.ops.items() if (op, a) == (SET, [REUSSITE]))
        x = bytearray(d)
        x[code + pc + 1] = 250
        self.assertNotIn((REUSSITE, 1), Quete(bytes(x), entrees).ecrits)
        dernier = max(p for p, (op, _, _) in q.ops.items() if "S" in formats()[op])
        x = bytearray(d)
        for k in range(code + dernier + 1, etiq):
            x[k] = x[k] or 0x20
        self.vue(Quete(bytes(x), entrees), "chaîne sans fin")

    def test_dat_abime(self):
        d = disque().lire("QUEST01_J.DAT")
        for o, v in ((0, 7), (4, 8), (8, 0x12), (12, 0x7FFFFFFF)):
            x = bytearray(d)
            struct.pack_into("<I", x, o, v)
            with self.assertRaises(Defaut, msg=(o, v)):
                etages_dat("x", bytes(x))
        with self.assertRaises(Defaut):
            etages_dat("x", d[:-16])
        with self.assertRaises(Defaut):
            etages_dat("x", d[:struct.unpack_from("<I", d, 4)[0]] + d)      # premier bloc en double

    def test_pnj_muet(self):
        """Un PNJ qui désigne une étiquette absente est vu."""
        j = etages_dat("x", disque().lire("QUEST01_J.DAT"))[0]
        e = next(e for e in j.ennemis if classe(ENNEMIS, 0, e.type).startswith("TObjNpc") and 100 <= e.p[3] < 1000)
        e.p = e.p[:4] + (999.0,) + e.p[5:]
        self.vue(Quete(disque().lire("QUEST/QUEST01_E.BIN"), [0] + sorted(fils_des_placements(j)[0])), "étiquette 999")
