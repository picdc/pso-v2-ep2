"""Objets d'origine de PSO Ver.2 : ItemPMT, textes, modèles, butin, boutiques, BattleParam (phase 158, lot A).

Les vérificateurs prennent les octets des fichiers et rendent une liste de fautes. Un objet « existe » si son code
(octets 0 à 2 d'ItemData) tombe dans les nombres d'ItemPMT : au-delà, le jeu rend l'entrée « ???? »."""
import functools
import struct
import unittest

from common import EXE, needs
from test_donnees_lecture import DISC, SOURCE, Defaut, afs, disque, mot, prs, rel

LANGUES = ("JAPANESE", "ENGLISH", "GERMAN", "FRENCH", "SPANISH")
PMT_TAMPON = 0x6800             # item_pmt_load 8C1583D4
GROUPES = 0x89                  # item_pmt_get_weapon 8C158550 : groupes 1 à 0x88 ; 0x89 = « ???? »
NOMS, DESCRIPTIONS = 3, 8       # language_text[3] : item_get_display_name 8C1C7C74 ; [8] : item_get_name 8C1C80D0
ETOILES = range(0x4E, 0x215)    # item_pmt_get_star_value 8C15892C ; les mags sont au-delà, sans description ici
INCONNU = 0x161                 # « ???? »
MODELES, TEXTURES = 0xE4, 0xEB  # item_texture_afs_create 8C194160 : nombre de fichiers des deux archives
BOUCLIER_MODELE = 0x27          # premier bouclier à modèle propre : 0x27 + 0xD9 = 0 sur 8 bits
LECTURE, PLACE = 0x3000, 0x1C00 # tampon de lecture 8C193CA0 ; une des 12 places de item_texture_afs_buffer


def u32(d, a):
    return struct.unpack_from("<I", d, a)[0]


# ---------------------------------------------------------------------------------------------
# ItemPMT
# ---------------------------------------------------------------------------------------------


class Pmt:
    """ItemPMT décompressé (ItemPMTRoot, 0x44 octets)."""

    def __init__(self, d):
        self.d = d
        racine, rl = rel(d)
        r = struct.unpack_from("<17I", d, racine)
        if any(racine + 4 * k not in rl for k in range(1, 17)):
            raise Defaut("PMT : pointeur de racine non relogé")
        self.fiches = {}                                 # (octet 0, octet 1, octet 2) -> (id, adresse)
        self.fautes = []

        def table(nom, a, n, taille, code):
            t = u32(d, a)
            if a not in rl or t + n * taille > racine or t % 4:
                self.fautes.append(f"{nom} : table hors du fichier")
                return
            for k in range(n):
                self.fiches[code(k)] = u32(d, t + taille * k), t + taille * k
        for g in range(1, GROUPES + 1):
            table(f"arme {g:#x}", r[1] + 8 * g + 4, u32(d, r[1] + 8 * g), 0x18, lambda k: (0, g, k))
        for g in (1, 2):                                 # armures, boucliers
            table(f"armure {g}", r[2] + 8 * g - 4, u32(d, r[2] + 8 * g - 8), 0x18, lambda k: (1, g, k))
        table("unités", r[3] + 4, u32(d, r[3]), 0x0C, lambda k: (1, 3, k))
        for g in range(16):                              # 15 sous-types ; 0xF = « ???? »
            table(f"outil {g}", r[4] + 8 * g + 4, u32(d, r[4] + 8 * g), 0x10, lambda k: (3, g, k))
        table("mags", r[5] + 4, u32(d, r[5]), 0x14, lambda k: (2, k, 0))
        self.genres = d[r[6]:r[6] + GROUPES]
        self.etoiles = d[r[12]:r[12] + len(ETOILES)]

    def existe(self, code):
        a, b, c = code
        if a == 2:
            c = 0                                        # le mag est désigné par son octet 1
        if (a, b) == (3, 2):                             # disque : niveau < 30 (item_get_pmt_entry 8C1C7BC0)
            return c < 30
        return (a, b, c) in self.fiches and (a, b) not in ((0, GROUPES), (3, 15))


def fautes_pmt(p):
    r = list(p.fautes)
    if len(p.d) > PMT_TAMPON:
        r.append(f"PMT : {len(p.d)} octets > tampon")
    for nom, code in (("arme", (0, GROUPES, 0)), ("outil", (3, 15, 0))):
        if p.fiches.get(code, (0,))[0] != INCONNU:
            r.append(f"{nom} de secours : pas l'entrée « ???? »")
    vus = {}
    for code, (i, _) in sorted(p.fiches.items()):
        if code[:2] not in ((3, 2), (0, GROUPES), (3, 15)) and vus.setdefault(i, code) != code:
            r.append(f"id {i} pour {vus[i]} et {code}")
    return r


# ---------------------------------------------------------------------------------------------
# Textes
# ---------------------------------------------------------------------------------------------


def flux(graine, n):
    """n mots de PSOV2Encryption (init 8C0380D0, update_stream 8C038148)."""
    s, m, a, b = [0] * 56, 0xFFFFFFFF, graine, 1
    s[55] = graine
    for i in range(1, 55):
        k = i * 21 % 55
        s[k] = b
        a, b = b, (a - b) & m

    def tour():
        for i in range(1, 56):
            s[i] = (s[i] - s[i + 31 if i < 25 else i - 24]) & m
    for _ in range(4):
        tour()
    r = []
    while len(r) < n:
        tour()
        r += s[1:]
    return r[:n]


def prc(d):
    """.pr2/.pr3 : taille, graine, puis PRS chiffré (MallocLoadFilePrc 8C1054A0)."""
    n, graine = struct.unpack_from("<2I", d)
    c = d[8:] + b"\0" * (-len(d) % 4)
    k = len(c) // 4
    r = prs(struct.pack(f"<{k}I", *(a ^ b for a, b in zip(struct.unpack(f"<{k}I", c), flux(graine, k)))))
    if len(r) != n:
        raise Defaut(f"PRC : {len(r)} octets au lieu de {n}")
    return r


class Textes:
    """language_text : [collection][indice] -> octets (load_pr2_pr3 8C1053C0, pr3_apply_pointer_table 8C105204)."""

    def __init__(self, pr2, pr3):
        self.d, t = prc(pr2), prc(pr3)
        _, n, _, _, self.racine = struct.unpack_from("<5I", t)
        self.rl, a = set(), 0
        for e in struct.unpack_from(f"<{n}H", t, 0x20):
            a += 4 * e
            self.rl.add(a)

    def lire(self, collection, i):
        a = self.racine + 4 * collection
        if a not in self.rl:
            return None
        a = u32(self.d, a) + 4 * i
        if a not in self.rl:
            return None
        p = u32(self.d, a)
        e = self.d.find(b"\0", p)
        return None if e < 0 else self.d[p:e]


def fautes_textes(p, t):
    """Chaque objet a un nom ; chaque objet sauf les mags a une description."""
    r = []
    for code, (i, _) in sorted(p.fiches.items()):
        if not t.lire(NOMS, i):
            r.append((code, "nom"))
        if i < ETOILES.stop and not (t.lire(DESCRIPTIONS, i) or b"").strip():
            r.append((code, "description"))
    return r


# ---------------------------------------------------------------------------------------------
# Modèles
# ---------------------------------------------------------------------------------------------


def blocs(d):
    """Suite de blocs {nom, taille}."""
    r, p = [], 0
    while p + 8 <= len(d):
        n = u32(d, p + 4)
        if p + 8 + n > len(d):
            raise Defaut(f"bloc {d[p:p + 4]} plus long que le fichier")
        r.append((d[p:p + 4], d[p + 8:p + 8 + n]))
        p += 8 + n
    return r


def modele_de(code):
    """Fichier d'ItemModel.afs d'un objet, ou None : TItemWeapon_activate 8C0759A8 (groupe − 1), TItemMag_activate
    8C07D508 (type + 0x97, 0x39 au plus), TItemProShieldModel (variante + 0xD9 sur 8 bits, + 0xD1)."""
    if code[0] == 0 and code[1] < GROUPES:
        return code[1] - 1
    if code[0] == 2:
        return min(code[1], 0x39) + 0x97
    if code[:2] == (1, 2) and code[2] >= BOUCLIER_MODELE:
        return (code[2] + 0xD9 & 0xFF) + 0xD1
    return None


def fautes_modeles(p, modeles, textures):
    r = []
    if (len(modeles), len(textures)) != (MODELES, TEXTURES):
        r.append(f"archives : {len(modeles)} et {len(textures)} fichiers")
    for nom, l, premier in (("modèle", modeles, b"NJTL"), ("texture", textures, b"PVMH")):
        for k, d in enumerate(l):
            try:
                b = blocs(prs(d))
                if len(d) > LECTURE:
                    r.append(f"{nom} {k} : {len(d)} octets > tampon de lecture")
                if b[0][0] != premier:
                    r.append(f"{nom} {k} : {b[0][0]}")
                elif premier == b"NJTL":
                    if b"NJCM" not in [x for x, _ in b]:
                        r.append(f"{nom} {k} : pas de NJCM")
                    utile = sum(len(x) for n, x in b if n != b"POF0")
                    if utile > PLACE:
                        r.append(f"{nom} {k} : {utile} octets > place")
                elif struct.unpack_from("<H", b[0][1], 2)[0] != sum(n == b"PVRT" for n, _ in b):
                    r.append(f"{nom} {k} : nombre de PVRT faux")
            except (Defaut, IndexError, struct.error) as e:
                r.append(f"{nom} {k} : {e}")
    for code in p.fiches:
        m = modele_de(code)
        if m is not None and m >= min(len(modeles), len(textures)):
            r.append(f"{code} : modèle {m} absent")
    return r


# ---------------------------------------------------------------------------------------------
# Butin
# ---------------------------------------------------------------------------------------------

RT = range(1, 0x33)             # item_drop_generate_enemy_item 8C219B04 : types d'ennemis avec un objet rare
ZONES = range(10)               # item_drop_resolve_area : zones 0 à 9 (étages 1 à 10)
TYPES = 0x34


def fautes_rares(p, d):
    """ItemRT, une table : {probabilité, code} par type d'ennemi, puis par caisse et par zone (8C219200)."""
    racine, rl = rel(d)
    if not {racine, racine + 8, racine + 12} <= rl:
        raise Defaut("ItemRT : racine non relogée")
    e, n, z, o = struct.unpack_from("<4I", d, racine)
    r = []
    for lieu, a in [(f"ennemi {t}", e + 4 * t) for t in RT] + [(f"caisse {k}", o + 4 * k) for k in range(n)]:
        prob, *code = d[a:a + 4]
        if prob and not p.existe(tuple(code)):
            r.append(f"{lieu} : objet {code}")
    return r + [f"caisse {k} : zone {d[z + k]}" for k in range(n) if d[o + 4 * k] and not 1 <= d[z + k] <= 10]


def fautes_butin(p, d):
    """ItemPT ou ItemCT, une table de 0x15 champs (doc 33 §5.7) : tout tirage possible donne un objet qui existe."""
    racine, rl = rel(d)
    q = struct.unpack_from("<21I", d, racine)
    r, s8 = [], lambda a: struct.unpack_from("<b", d, a)[0]
    if {racine + 4 * k for k in range(21) if k != 0x12} - rl:
        raise Defaut("ItemPT : racine non relogée")
    outils = {i: c for c, (i, _) in p.fiches.items() if c[0] == 3}
    for z in ZONES:
        armes = 0
        for g in range(12):                              # item_drop_generate_weapon 8C219308
            base, pas = s8(q[1] + g), d[q[2] + g]
            if d[q[0] + g] and base + z >= 0:
                armes += 1
                v = (z + base) // pas if base < 0 else z // pas + base
                if not p.existe((0, g + 1, v)):
                    r.append(f"zone {z} : arme {g + 1:#x} variante {v}")
        if not armes:
            r.append(f"zone {z} : aucune arme")
        for k in range(5):                               # item_drop_generate_common_variances 8C21979C
            if d[q[4] + k]:
                v = max(0, q[0x12] + z + k - 3)
                r += [f"zone {z} : armure {g} n° {v}" for g in (1, 2) if not p.existe((1, g, v))]
        poids = [struct.unpack_from("<H", d, q[15] + 2 * (10 * i + z))[0] for i in range(0x1C)]
        r += [f"zone {z} : outil {i}" for i in range(0x1C) if poids[i] and i not in outils]
        if not sum(poids):
            r.append(f"zone {z} : aucun outil")
        if poids[0x19]:                                  # id 0x19 : disque de technique
            for t in range(19):
                a, b = d[q[17] + 2 * (10 * t + z)], d[q[17] + 2 * (10 * t + z) + 1]
                if d[q[16] + 10 * t + z] and not a <= b < 30:
                    r.append(f"zone {z} : disque {t}, niveaux {a} à {b}")
        if not sum(d[q[20] + 10 * k + z] for k in range(7)):
            r.append(f"zone {z} : caisses sans tirage")
    r += [f"ennemi {t} : taux {d[q[7] + t]}" for t in range(TYPES) if d[q[7] + t] > 100]
    r += [f"ennemi {t} : genre {d[q[8] + t]}" for t in range(TYPES) if d[q[8] + t] > 5 and d[q[8] + t] != 0xFF]
    for nom, a, n in (("ennemi", q[6], TYPES), ("zone", q[9], len(ZONES))):
        for k in range(n):
            bas, haut = struct.unpack_from("<2H", d, a + 4 * k)
            if bas > haut:                               # le jeu donne alors 255 meseta
                r.append(f"{nom} {k} : meseta {bas} à {haut}")
    return r


# ---------------------------------------------------------------------------------------------
# Boutiques
# ---------------------------------------------------------------------------------------------

ARMES_BOUTIQUE = 0x8C2927B0     # paires {groupe, variante} ; 0x39 et 0x3A : une paire par section, aux deux adresses
ARMES_N = (0x8C2929F0 - ARMES_BOUTIQUE) // 8              # la table s'arrête où commence la première table par section
ARMES_SECTION = {0x39: 0x8C2929F0, 0x3A: 0x8C292A40}
OUTILS_BOUTIQUE = 0x8C292AF0    # shop_fixed_tool_item_table ; 0xF = rien
DISQUES_BOUTIQUE = 0x8C292B70   # shop_tech_disks
ARTICLES = (10, 12, 12, 16, 16, 16, 16)                  # shop_item_count_for_level 8C18BCCC, par tranche
ARMURES, BOUCLIERS, UNITES = (4, 6, 7, 8, 8), (4, 5, 6, 7, 7), (0, 3, 5, 6, 6)      # 8C18FA78, 8C18FAD8, 8C18FB38
OUTILS, DISQUES = (0, 2, 2, 2, 2), (4, 5, 5, 7, 7)       # 8C190770, 8C1907D0


def tirage(d, a, n):
    """{valeur: poids} de n paires {valeur, poids} ; le sac du jeu a 100 places."""
    r = {}
    for k in range(n):
        v, p = d[a + 2 * k], d[a + 2 * k + 1]
        r[v] = r.get(v, 0) + p
    return {v: p for v, p in r.items() if p}


def fautes_boutique_armes(p, d, tranches):
    """WeaponRandom*.rel. shop_generate_equipment_list 8C18B540 tire jusqu'à remplir la liste, avec deux armes par
    groupe au plus (8C18BC50) : un sac trop pauvre la fait tourner sans fin."""
    racine, _ = rel(d)
    t, r = u32(d, racine), []
    for k in range(tranches):
        a, n = u32(d, t + 8 * k), d[t + 8 * k + 4]
        for s in range(10):
            sac, groupes = tirage(d, a + 2 * n * s, n), {}
            for v, poids in sac.items():
                if v >= ARMES_N:
                    r.append(f"tranche {k}, section {s} : arme n° {v}")
                    continue
                x = ARMES_SECTION[v] + 8 * s if v in ARMES_SECTION else ARMES_BOUTIQUE + 8 * v
                g, var = mot(x), mot(x + 4)
                if g == 0xFFFFFFFF:
                    g, var = 0, 0                        # rien pour cette section : ItemData vide
                elif not p.existe((0, g, var)):
                    r.append(f"tranche {k}, section {s} : arme {g:#x} {var}")
                groupes[g] = groupes.get(g, 0) + poids
            if sum(sac.values()) > 100 or sum(min(2, n) for n in groupes.values()) < ARTICLES[k]:
                r.append(f"tranche {k}, section {s} : le sac ne remplit pas {ARTICLES[k]} places")
    return r


def fautes_boutique_armures(p, d):
    """ArmorRandom.rel : armures, boucliers, unités ; + 3 au-delà du niveau 150 en Ultimate (8C18F490)."""
    racine, _ = rel(d)
    t, r = u32(d, racine), []
    for nom, g, o, plus, voulu in (("armure", 1, 0, 3, ARMURES), ("bouclier", 2, 8, 3, BOUCLIERS),
                                   ("unité", 3, 16, 0, UNITES)):
        a, n = u32(d, t + o), d[t + o + 4]
        for k in range(5):
            sac = tirage(d, a + 2 * n * k, n)
            r += [f"tranche {k} : {nom} {v + e}" for v in sac for e in ((0, 2, 3) if plus else (0,))
                  if not p.existe((1, g, v + e))]
            if g > 1 and len(sac) < voulu[k] or sum(sac.values()) > 100 or sum(sac.values()) < voulu[k]:
                r.append(f"tranche {k} : {nom}, le sac ne remplit pas {voulu[k]} places")
    return r


def fautes_boutique_outils(p, d):
    """ToolRandom.rel : outils fixes (8C1900FC), outils tirés (8C1901C0), disques (8C190350)."""
    racine, _ = rel(d)
    r, outil = [], lambda v: (3, mot(OUTILS_BOUTIQUE + 8 * v), mot(OUTILS_BOUTIQUE + 8 * v + 4))
    t = u32(d, racine)
    for v in d[u32(d, t):u32(d, t) + 6 * d[t + 4]]:      # 6 tranches de niveau (8C190710)
        if v != 0xF and (v > 0xF or not p.existe(outil(v))):
            r.append(f"outil fixe {v}")
    t, niveaux = u32(d, racine + 4), u32(d, racine + 8)
    for nom, o, voulu in (("outil", 0, OUTILS), ("disque", 8, DISQUES)):
        a, n = u32(d, t + o), d[t + o + 4]
        for k in range(5):
            sac = tirage(d, a + 2 * n * k, n)
            for v in sac:
                if nom == "outil" and v != 0xF and (v > 0xF or not p.existe(outil(v))):
                    r.append(f"tranche {k} : outil {v}")
                if nom == "disque":
                    if v >= 19 or mot(DISQUES_BOUTIQUE + 4 * v) >= 19:
                        r.append(f"tranche {k} : disque {v}")
                    elif d[u32(d, niveaux) + 3 * (d[niveaux + 4] * k + v)] > 2:      # 8C1904D4 : modes 0 à 2
                        r.append(f"tranche {k} : disque {v}, mode de niveau inconnu")
            if len(sac) < voulu[k] or sum(sac.values()) > 100:
                r.append(f"tranche {k} : {nom}, le sac ne remplit pas {voulu[k]} places")
    return r


# ---------------------------------------------------------------------------------------------
# BattleParam
# ---------------------------------------------------------------------------------------------

# battle_param_load 8C179A10 : 4 difficultés de 0x60 entrées ; statistiques, attaques, résistances, mouvements
ENTREES, TAILLES = 0x60, (0x24, 0x30, 0x20, 0x30)
BP_TAILLE = 4 * ENTREES * sum(TAILLES)                   # 0xF600, la taille que le jeu alloue


def fautes_battleparam(d):
    """Taille lue par le jeu ; un ennemi a des PV dans les quatre difficultés, et jamais moins dans la suivante."""
    if len(d) != BP_TAILLE:
        return [f"taille {len(d):#x}"]
    r, pv = [], lambda q, i: struct.unpack_from("<H", d, (ENTREES * q + i) * 0x24 + 6)[0]    # BattleParamStats +6 : hp
    for i in range(ENTREES):
        v = [pv(q, i) for q in range(4)]
        if any(v) and (not all(v) or v != sorted(v)):
            r.append((i, tuple(v)))
    return r


# ---------------------------------------------------------------------------------------------
# Disque d'origine
# ---------------------------------------------------------------------------------------------

# OROTIAGITO est deux fois dans la table : groupe 0xF variante 4, et groupe 0x10 variante 0, mêmes octets.
PMT_CONNU = ["id 181 pour (0, 15, 4) et (0, 16, 0)"]
# Deux objets de quête sans description, dans les cinq langues (lettre de remerciement, album d'autographes) ;
# « ???? » n'en a pas en anglais ni en espagnol.
SANS_TEXTE = {((3, 14, 15), "description"), ((3, 14, 16), "description")}
SANS_TEXTE_INCONNU = {((0, GROUPES, 0), "description"), ((3, 15, 0), "description")}
# Bulclaw (type 40) en Difficile : bornes inversées ; item_drop_generate_enemy_item donne alors 255 meseta.
BULCLAW = {k: [f"ennemi 40 : meseta 950 à {155 if k == 18 else 145}"] for k in range(10, 20)}
# Section 5 en Ultimate, zone 7, technique 13 : niveau 17 à 72 au lieu d'un maximum sous 30 (les neuf autres
# sections ont 26). Au-delà de 29, le jeu efface l'objet : le butin est perdu.
DISQUE_72 = {35: ["zone 7 : disque 13, niveaux 17 à 72"]}
# Entrée 0x38 (TBoss4Type3, Dark Falz) : moins de PV en Difficile qu'en Normal. Entrée 0x48 : vide en Normal.
PV_CONNUS = {"": [(0x38, (6000, 4000, 9000, 20000)), (0x48, (0, 150, 150, 150))],
             "_ON": [(0x38, (9000, 8000, 13000, 30000))]}


@functools.lru_cache(None)
def pmt():
    return Pmt(prs(disque().lire("ITEMPMT.PRS")))


@functools.lru_cache(None)
def archive(nom):
    return afs(disque().lire(nom + ".AFS"))


@needs(EXE, SOURCE)
class Objets(unittest.TestCase):
    def test_pmt(self):
        self.assertGreater(len(pmt().fiches), 500)
        self.assertEqual([x for x in fautes_pmt(pmt()) if not DISC or x not in PMT_CONNU], [] if DISC else PMT_CONNU)

    @unittest.skipIf(DISC, "exceptions du disque d'origine")
    def test_textes(self):
        """Un nom dans chaque langue pour chaque objet, et une description."""
        for l in LANGUES:
            t = Textes(disque().lire(f"TEXT{l}.PR2"), disque().lire(f"TEXT{l}.PR3"))
            connu = SANS_TEXTE | (SANS_TEXTE_INCONNU if l in ("ENGLISH", "SPANISH") else set())
            self.assertEqual(set(fautes_textes(pmt(), t)), connu, l)

    def test_modeles(self):
        """Les deux archives : nombre de fichiers du code, modèles et textures lisibles, qui tiennent en mémoire."""
        self.assertEqual(fautes_modeles(pmt(), archive("ITEMMODEL"), archive("ITEMTEXTURE")), [])

    def test_etoiles(self):
        """12 étoiles au plus ; un objet rare (plus de 8, item_is_rare 8C1C8564) existe dans chaque genre."""
        self.assertLessEqual(max(pmt().etoiles), 12)
        rares = {c[0] for c, (i, _) in pmt().fiches.items() if i in ETOILES and pmt().etoiles[i - 0x4E] > 8}
        self.assertEqual(rares, {0, 1})


@needs(EXE, SOURCE)
class Butin(unittest.TestCase):
    def test_rares(self):
        """40 tables : 10 sections, 4 difficultés (item_drop_rare_table_load 8C219E60)."""
        self.assertEqual(len(archive("ITEMRT")), 40)
        self.assertEqual({k: f for k, d in enumerate(archive("ITEMRT")) if (f := fautes_rares(pmt(), d))}, {})

    @unittest.skipIf(DISC, "exceptions du disque d'origine")
    def test_communs(self):
        self.assertEqual({k: f for k, d in enumerate(archive("ITEMPT")) if (f := fautes_butin(pmt(), d))},
                         BULCLAW | DISQUE_72)

    def test_defi(self):
        """Le mode défi ne lit que les tables 0, 10, 20 et 30 (item_drop_item_pt_load 8C219DE0)."""
        for k in (0, 10, 20, 30):
            self.assertEqual(fautes_butin(pmt(), archive("ITEMCT")[k]), [], k)

    def test_boutiques(self):
        d, p = disque(), pmt()
        # shop_level_bracket 8C18BD1C : 5 tranches de niveau, 7 en Ultimate
        for nom, tranches in (("NORMAL", 5), ("HARD", 5), ("VERYHARD", 5), ("ULTIMATE", 7)):
            self.assertEqual(fautes_boutique_armes(p, d.lire(f"WEAPONRANDOM{nom}.REL"), tranches), [], nom)
        self.assertEqual(fautes_boutique_armures(p, d.lire("ARMORRANDOM.REL")), [])
        self.assertEqual(fautes_boutique_outils(p, d.lire("TOOLRANDOM.REL")), [])

    @unittest.skipIf(DISC, "exceptions du disque d'origine")
    def test_battleparam(self):
        for s, connu in PV_CONNUS.items():
            self.assertEqual(fautes_battleparam(disque().lire(f"BATTLEPARAMENTRY{s}.DAT")), connu)


@needs(EXE, SOURCE)
class Mutations(unittest.TestCase):
    """Contre-épreuve : chaque vérificateur voit une casse faite dans une copie en mémoire."""

    def test_pmt(self):
        d = bytearray(pmt().d)
        racine, _ = rel(bytes(d))
        armes = u32(d, racine + 4)
        struct.pack_into("<I", d, armes + 8 * 5, 2000)   # groupe 5 : nombre trop grand
        self.assertTrue(any("arme 0x5" in x for x in fautes_pmt(Pmt(bytes(d)))))
        struct.pack_into("<I", d, armes + 8 * 5, 1)      # groupe 5 réduit : les tables de butin le disent
        p = Pmt(bytes(d))
        self.assertTrue(any(f and "0x5" in f[0] for f in (fautes_butin(p, x) for x in archive("ITEMPT"))))
        d = bytearray(pmt().d)
        struct.pack_into("<I", d, pmt().fiches[0, 1, 1][1], 0x4E)                           # deux fois le même id
        self.assertEqual(len(fautes_pmt(Pmt(bytes(d)))), len(PMT_CONNU) + 1)

    def test_textes(self):
        d, t = disque(), bytearray(prc(disque().lire("TEXTENGLISH.PR2")))
        x = Textes(d.lire("TEXTENGLISH.PR2"), d.lire("TEXTENGLISH.PR3"))
        avant = set(fautes_textes(pmt(), x))
        p = u32(t, u32(t, x.racine + 4 * NOMS) + 4 * pmt().fiches[0, 1, 0][0])
        t[p] = 0                                         # nom du Saber vidé
        x.d = bytes(t)
        self.assertEqual(set(fautes_textes(pmt(), x)) - avant, {((0, 1, 0), "nom")})
        with self.assertRaises(Defaut):                  # mauvaise graine
            y = bytearray(d.lire("TEXTENGLISH.PR2"))
            y[4] ^= 1
            prc(bytes(y))

    def test_modeles(self):
        m, t = archive("ITEMMODEL"), archive("ITEMTEXTURE")
        self.assertIn("archives", fautes_modeles(pmt(), m[:-1], t)[0])
        self.assertTrue(any("modèle 227 absent" in x for x in fautes_modeles(pmt(), m[:-1], t)))
        self.assertTrue(fautes_modeles(pmt(), [m[0][:50]] + m[1:], t))
        self.assertTrue(fautes_modeles(pmt(), [t[0]] + m[1:], t))

    def test_rares(self):
        d = bytearray(archive("ITEMRT")[0])
        racine, _ = rel(bytes(d))
        e, _, z, o = struct.unpack_from("<4I", d, racine)
        k = next(t for t in RT if d[e + 4 * t])
        d[e + 4 * k + 1:e + 4 * k + 4] = bytes((0, 1, 200))
        self.assertEqual(fautes_rares(pmt(), bytes(d)), [f"ennemi {k} : objet [0, 1, 200]"])
        k = next(k for k in range(30) if d[o + 4 * k])
        d[z + k] = 11
        self.assertIn(f"caisse {k} : zone 11", fautes_rares(pmt(), bytes(d)))

    def test_communs(self):
        source = archive("ITEMPT")[0]
        racine, _ = rel(source)
        q = struct.unpack_from("<21I", source, racine)
        for a, v, motif in ((q[1], 100, "variante"), (q[7] + 5, 101, "taux"), (q[8] + 5, 9, "genre"),
                            (q[0x12], None, "armure"), (q[17] + 1, 60, "disque 0")):
            d = bytearray(source)
            if v is None:
                struct.pack_into("<I", d, racine + 4 * 0x12, 90)
            else:
                d[a] = v
            f = fautes_butin(pmt(), bytes(d))
            self.assertTrue(any(motif in x for x in f), (motif, f))

    def test_boutiques(self):
        d = bytearray(disque().lire("WEAPONRANDOMNORMAL.REL"))
        a = u32(d, u32(d, rel(bytes(d))[0]))
        d[a] = 0x50
        self.assertIn("tranche 0, section 0 : arme n° 80", fautes_boutique_armes(pmt(), bytes(d), 5))
        d = bytearray(disque().lire("WEAPONRANDOMNORMAL.REL"))
        n = d[u32(d, rel(bytes(d))[0]) + 4]
        for k in range(1, n):
            d[a + 2 * k + 1] = 0                         # une seule arme dans le sac : boutique sans fin
        self.assertTrue(any("ne remplit pas" in x for x in fautes_boutique_armes(pmt(), bytes(d), 5)))
        d = bytearray(disque().lire("ARMORRANDOM.REL"))
        d[u32(d, u32(d, rel(bytes(d))[0]))] = 60
        self.assertTrue(fautes_boutique_armures(pmt(), bytes(d)))
        d = bytearray(disque().lire("TOOLRANDOM.REL"))
        d[u32(d, u32(d, rel(bytes(d))[0] + 4) + 8)] = 25
        self.assertIn("tranche 0 : disque 25", fautes_boutique_outils(pmt(), bytes(d)))

    def test_battleparam(self):
        d = disque().lire("BATTLEPARAMENTRY.DAT")
        self.assertTrue(fautes_battleparam(d[:-4]))
        x = bytearray(d)
        struct.pack_into("<H", x, (2 * ENTREES + 2) * 0x24 + 6, 1)              # loup, Très difficile : 1 PV
        self.assertEqual(len(fautes_battleparam(bytes(x))), len(fautes_battleparam(d)) + 1)
