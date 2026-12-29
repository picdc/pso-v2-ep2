#!/usr/bin/env python3
"""Phases 460, 462 et 481 (docs/dc/600, 602, 627) : rares rangés par classe selon la Section ID, plusieurs par monstre.

  --butin-sections classe  défaut : trois sections HU, trois RA, trois FO (une table par classe), une mixte qui a tout
  --butin-sections gc      tables du GC, un rare par monstre et par section, à l'octet

Par difficulté et par monstre, la table d'une classe réunit les objets des dix sections du GC qui lui servent : ses armes et les objets
neutres, chacun au taux de sa meilleure section du GC. Whitill a tous les rares, qui se partagent la chance moyenne du GC. Règles, facteurs
et plafond : ext/rares462/taux.json. Même chose pour les caisses, zone par zone. Un monstre sans rien pour la classe garde une arme d'une autre. Seule ITEMRT.AFS change ; les rares en plus vont dans la liste des caisses (zone 0x80 + monstre),
lue par ext/items176/loot462.cpp et par newserv.
Répartition (phase 481) : un rare s'ajoute à d'autres monstres de la même zone, à un taux plus faible ; réglages dans taux.json, monstres de
chaque zone dans ext/rares462/monstres.json.

Taux global (phase 481) : « multiplicateur des rares » de taux.json, appliqué en dernier à toutes les listes, monstres et caisses. Pour un serveur
seul, sans refaire l'image, la même fonction sur le fichier du serveur (tables construites à 1) :
  python3 -I tools/dc/sections460.py FACTEUR ItemRT-dc-v25.afs SORTIE.afs

tools/dc/zone216.py appelle configure() : option retirée de la ligne de commande, choix écrit dans WORK/sections.json."""
import collections
import importlib.util
import json
import pathlib
import struct
import sys

OPTION, CHOIX, DEFAUT = "--butin-sections", ("classe", "gc"), "classe"
RAW = DEFAUT
SECTIONS = ("Viridia", "Greennill", "Skyly", "Bluefull", "Purplenum", "Pinkal", "Redria", "Oran", "Yellowboze", "Whitill")
CLASSES = "RRHHRFFHFM"                                  # M : mixte (Whitill)
MONSTRES, EN_PLUS = 0x65, 0x80
TAILLE = 0x1000                                         # une entrée : le jeu cherche le pied à une taille fixe (ext/rares462)
EXT = pathlib.Path(__file__).resolve().parents[2] / "ext" / "rares462" / "core.json"
TAUX = EXT.with_name("taux.json")                       # règle, facteur et plafond des taux
MONSTRES_ZONES = EXT.with_name("monstres.json")          # nombre de monstres par zone (répartition)
BITS = {"H": 1, "R": 2, "F": 4}
# type d'arme -> classe, pour les armes que plusieurs classes peuvent porter (règle de l'épisode 1, dépôt solo)
TYPES = {1: "sabre", 6: "pistolet", **{t: "H" for t in (2, 3, 4, 5, 0x0D, 0x0E, 0x0F, 0x10, 0x11)},
         **{t: "R" for t in (7, 8, 9)}, **{t: "F" for t in (0x0A, 0x0B, 0x0C)},
         **{t: "H" for t in (0x20, 0x27, 0x29, 0x2F, 0x36, 0x3A, 0x3B, 0x3F, 0x40, 0x50, 0x5E, 0x69)},
         **{t: "R" for t in (0x12, 0x13, 0x14, 0x15, 0x1E, 0x26, 0x42, 0x44, 0x45, 0x46, 0x49, 0x4C, 0x4E, 0x65, 0x6A, 0x6B, 0x6C)},
         **{t: "F" for t in (0x1D, 0x25, 0x2C, 0x51, 0x56, 0x5B, 0x5C)}}


def fail(msg):
    raise SystemExit(f"sections460 : {msg}")


def set_choice(value):
    global RAW
    if value not in CHOIX:
        raise SystemExit(f"{OPTION} {value!r} : {' ou '.join(CHOIX)} attendu")
    RAW = value


def take(argv):
    """Retire l'option de argv ; rend sa valeur, None si absente."""
    out, found, i = [], [], 0
    while i < len(argv):
        a = argv[i]
        if a == OPTION:
            if i + 1 >= len(argv):
                raise SystemExit(f"{OPTION} : valeur manquante")
            found.append(argv[i + 1])
            i += 1
        elif a.startswith(OPTION + "="):
            found.append(a.partition("=")[2])
        else:
            out.append(a)
        i += 1
    if len(found) > 1:
        raise SystemExit(f"{OPTION} donnée {len(found)} fois : {found}")
    argv[:] = out
    return found[0] if found else None


def configure(work, zone154, argv=None):
    v = take(sys.argv if argv is None else argv)
    set_choice(DEFAUT if v is None else v)
    d = {"option": RAW, "sections": dict(zip(SECTIONS, CLASSES)) if RAW == "classe" else None}
    (pathlib.Path(work) / "sections.json").write_text(json.dumps(d, ensure_ascii=False) + "\n", encoding="utf-8")
    if RAW == "classe" and EXT not in zone154.INCLUDES:
        zone154.INCLUDES.append(EXT)
    print(f"phases 460 et 462 : rares par section : {RAW}")
    return d


# --- tables -------------------------------------------------------------------------------------------------------------
def _racine(f):
    return struct.unpack_from("<I", f, len(f) - 16)[0]


def lire_rt(f):
    """({monstre: 4 octets (taux, code)}, [(zone ou 0x80 + monstre, 4 octets)]) d'une entrée ItemRT au format V2."""
    m, n, a, b = struct.unpack_from("<4I", f, _racine(f))
    cases = {k: f[m + 4 * k:m + 4 * k + 4] for k in range(MONSTRES) if f[m + 4 * k]}
    return cases, [(f[a + k], f[b + 4 * k:b + 4 * k + 4]) for k in range(n) if f[b + 4 * k]]


def taux_monstres(f):
    """Taux de lâcher par monstre (0x64 octets) d'une entrée ItemPT."""
    o = struct.unpack_from("<I", f, _racine(f) + 7 * 4)[0]
    return f[o:o + 0x64]


# --- choix --------------------------------------------------------------------------------------------------------------
class Armes:
    """Classe d'un objet, d'après l'ItemPMT de l'image."""

    def __init__(self, P, pmt):
        self.idx, self.memo = P._code_index(P.parse(pmt, False)), {}

    def permises(self, c):
        u = self.idx[tuple(c)]["usability"]
        return "".join(k for k, b in BITS.items() if u & b)

    def classe(self, c):
        """H, R, F ; sabre ou pistolet ; N : ni arme ni classe."""
        c = bytes(c)
        if c not in self.memo:
            if c[0]:
                self.memo[c] = "N"
            else:
                p = self.permises(c)
                self.memo[c] = p if len(p) == 1 else TYPES.get(c[1], p[:1]) or fail(f"arme {c.hex()} : aucune classe")
        return self.memo[c]

    def cout(self, c, s):
        """0 : arme de la classe s ; plus haut : moins utile."""
        k = self.classe(c)
        if k == s:
            return 0
        if k == "N":
            return 200
        if k in ("sabre", "pistolet"):
            return 100 if (k, s) in (("sabre", "H"), ("pistolet", "R")) and s in self.permises(c) else 300
        return 600 if s in self.permises(c) else 1000

    def convient(self, c, s):
        """Arme de la classe, sabre ou pistolet pour elle, ou objet neutre."""
        return self.cout(c, s) <= 200


# --- listes (phase 462) -------------------------------------------------------------------------------------------------------
def chance(code):
    """Octet de taux -> chance sur 2^32 (item_drop_create_rare_item, 8C219200)."""
    return (2 << max(0, (code >> 3) - 4)) * ((code & 7) + 7) if code else 0


CODES = sorted({chance(c): c for c in range(0xFF, 0x20, -1)}.items())            # du plus rare au plus sûr, sans doublon


def coder(voulues):
    """Octets de taux dont chacun est voisin de la chance voulue et dont la somme est la plus proche de la somme voulue."""
    total, rangs = sum(voulues), []
    for v in voulues:
        rangs.append(min(range(len(CODES)), key=lambda i: (abs(CODES[i][0] - v), i)))
    depart = list(rangs)
    while True:
        ecart = sum(CODES[r][0] for r in rangs) - total
        essais = [(abs(ecart + CODES[r + d][0] - CODES[r][0]), i, r + d) for i, r in enumerate(rangs) for d in (-1, 1)
                  if 0 <= r + d < len(CODES) and abs(r + d - depart[i]) <= 1]
        if not essais or min(essais)[0] >= abs(ecart):
            return [CODES[r][1] for r in rangs]
        _e, i, r = min(essais)
        rangs[i] = r


def lire_taux(chemin=None):
    """{classe: (base, facteur)}, plafond (part de 1) d'après taux.json."""
    d = json.loads(pathlib.Path(chemin or TAUX).read_text(encoding="utf-8"))
    out = {k: (d[n]["base"], float(d[n]["facteur"])) for n, ks in (("sections de classe", "HRF"), ("Whitill", "M")) for k in ks}
    if any(b not in ("meilleur", "partage") or f <= 0 for b, f in out.values()) or not 0 < d["plafond"] <= 0.875:
        fail(f"{chemin or TAUX} : base « meilleur » ou « partage », facteur positif, plafond de 0,875 au plus")
    return out, float(d["plafond"])


def liste(armes, sections, k, taux):
    """Cases (4 octets) d'un monstre ou d'une zone dans chaque section du GC -> liste de la classe k, le plus probable d'abord.
    « meilleur » : chaque rare a le taux de sa meilleure section ; « partage » : la somme est la moyenne des dix sections, chaque rare
    y pèse sa fréquence. Le tout fois le facteur, et plafonné : au-delà, les parts gardent leurs proportions."""
    regles, plafond = taux
    base, facteur = regles[k]
    par_section = []
    for cases in sections:
        x = collections.Counter()
        for c in cases:
            x[c[1:]] += chance(c[0])
        par_section.append(x)
    somme = collections.Counter()
    for x in par_section:
        somme.update(x)
    if not somme:
        return []
    pris = [c for c in somme if k == "M" or armes.convient(c, k)]
    if not pris:                                         # rien pour la classe : l'arme d'une autre classe la moins inutile
        pris = [min(somme, key=lambda c: (armes.cout(c, k), -somme[c], c))]
    if base == "meilleur":
        voulu = {c: max(x[c] for x in par_section) * facteur for c in pris}
    else:
        voulu = {c: somme[c] / 10 * facteur * sum(somme.values()) / sum(somme[q] for q in pris) for c in pris}
    haut = plafond * 2 ** 32
    pris.sort(key=lambda c: (-voulu[c], c))
    total = sum(voulu.values())
    if base == "meilleur" and total <= haut:             # jamais moins que voulu ; exact quand le taux est celui d'une case du GC
        codes = [next(o for v, o in CODES if v >= voulu[c]) for c in pris]
        if sum(map(chance, codes)) <= haut:
            return [bytes([o]) + c for o, c in zip(codes, pris)]
    part = min(1, haut / total)
    codes = coder([voulu[c] * part for c in pris])
    while sum(map(chance, codes)) > haut:                # l'arrondi ne passe pas le plafond : un cran de moins au plus probable
        i = max(range(len(codes)), key=lambda i: (chance(codes[i]), -i))
        codes[i] -= 1
    return [bytes([o]) + c for o, c in zip(codes, pris)]


def table(armes, dix, k, taux):
    """Table (cases, lignes) de la classe k pour une difficulté ; lignes : caisses, puis rares en plus des monstres."""
    cases, plus = {}, []
    for m in range(MONSTRES):
        rares = liste(armes, [[d[0][m]] if m in d[0] else [] for d in dix], k, taux)
        if rares:
            cases[m] = rares[0]
            plus += [(EN_PLUS + m, c) for c in rares[1:]]
    caisses = [(z, c) for z in sorted({z for d in dix for z, _c in d[1]})
               for c in liste(armes, [[c for y, c in d[1] if y == z] for d in dix], k, taux)]
    return cases, caisses + plus


def ecrire_rt(cases, lignes, taille=TAILLE):
    """Entrée ItemRT au format V2 (même disposition que celles du jeu), de taille fixe, pied à la fin."""
    out = bytearray(b"".join(cases.get(k, bytes(4)) for k in range(MONSTRES)))
    a = len(out)
    out += bytes(z for z, _c in lignes)
    b = len(out)
    out += b"".join(c for _z, c in lignes)
    out += bytes(-len(out) % 4)
    racine = len(out)
    out += struct.pack("<4I", 0, len(lignes), a, b)
    out += bytes(-len(out) % 32)
    r = len(out)
    out += struct.pack("<3H", racine >> 2, 2, 1)         # trois pointeurs : racine + 0, + 8, + 12
    out += bytes(-len(out) % 32)
    if len(out) > taille - 32:
        fail(f"entrée de {len(out) + 32} octets, {taille} au plus")
    out += bytes(taille - 32 - len(out))
    return bytes(out + struct.pack("<8I", r, 3, 1, 0, racine, 0, 0, 0))


# --- taux global (phase 481) --------------------------------------------------------------------------------------------------
def lire_multiplicateur(chemin=None):
    m = json.loads(pathlib.Path(chemin or TAUX).read_text(encoding="utf-8"))["multiplicateur des rares"]
    return verifier_multiplicateur(m)


def verifier_multiplicateur(m):
    if isinstance(m, bool) or not isinstance(m, (int, float)) or not 0 < m <= 1000:
        fail(f"multiplicateur des rares {m!r} : nombre plus grand que 0, 1000 au plus")
    return m


def multiplier_liste(codes, m, plafond):
    """Octets de taux d'une liste -> (octets multipliés par m, vrai si le plafond a limité). Au plafond, les parts gardent leurs proportions.
    Avec m > 1, aucun rare ne baisse ; avec m < 1, aucun ne disparaît."""
    if m == 1 or not codes:
        return list(codes), False
    haut, avant = plafond * 2 ** 32, [chance(c) for c in codes]
    limite = sum(avant) * m > haut
    part = min(m, haut / sum(avant))
    if m > 1 and part <= 1:
        return list(codes), True
    voulu = [v * part for v in avant]
    out = coder(voulu) if limite else [min(CODES, key=lambda x: abs(x[0] - v))[1] for v in voulu]
    if m > 1:
        out = [max(a, b, key=chance) for a, b in zip(codes, out)]
    while sum(map(chance, out)) > haut:                  # l'arrondi ne passe pas le plafond : un cran de moins au plus probable
        i = max((i for i in range(len(out)) if m < 1 or chance(out[i]) > avant[i]), key=lambda i: (chance(out[i]), -i))
        out[i] = max((x for x in CODES if x[0] < chance(out[i])))[1]
    return out, limite


class Bilan:
    """Ce que le multiplicateur a donné : listes, listes au plafond, taux au minimum, plus grand écart d'arrondi hors plafond."""

    def __init__(self, m):
        self.m, self.listes, self.plafond, self.minimum, self.ecart = m, 0, 0, 0, 0.0

    def __str__(self):
        return (f"rares x{self.m:g} : {self.listes} listes, {self.plafond} au plafond (hausse limitée), {self.minimum} taux au minimum, "
                f"arrondi {100 * self.ecart:.1f} % au plus")


def multiplier(cases, lignes, m, plafond, bilan):
    """Table (cases, lignes) avec toutes les chances multipliées, liste par liste : un monstre, ou une zone de caisses."""
    if m == 1:
        return cases, lignes
    places = collections.defaultdict(list)
    for k in cases:
        places[EN_PLUS + k].append(("case", k))
    for i, (z, _c) in enumerate(lignes):
        places[z].append(("ligne", i))
    cases, lignes = dict(cases), list(lignes)
    for ou in places.values():
        avant = [cases[k] if q == "case" else lignes[k][1] for q, k in ou]
        codes, limite = multiplier_liste([c[0] for c in avant], m, plafond)
        bilan.listes += 1
        bilan.plafond += limite
        for (q, k), c, o in zip(ou, avant, codes):
            voulu = chance(c[0]) * m
            if voulu < CODES[0][0]:
                bilan.minimum += 1
            elif not limite:
                bilan.ecart = max(bilan.ecart, abs(chance(o) / voulu - 1))
            if q == "case":
                cases[k] = bytes([o]) + c[1:]
            else:
                lignes[k] = lignes[k][0], bytes([o]) + c[1:]
    return cases, lignes


def multiplier_afs(C, rt, m, say=print):
    """ItemRT d'un serveur (tables classe construites à 1) -> le même que si l'image avait été construite avec m."""
    f, b, plafond = list(C["afs"].read(rt).files), Bilan(verifier_multiplicateur(m)), lire_taux()[1]
    if len(f) != 80 or {len(x) for x in f} != {TAILLE}:
        fail("ce fichier n'a pas les tables par classe (80 entrées de 4 Ko) ; celles du GC ne sont jamais multipliées")
    if m != 1:
        f = [ecrire_rt(*multiplier(*lire_rt(x), m, plafond, b)) for x in f]
        say(str(b))
    data = C["afs"].write(C["afs"].AfsArchive(f, "auto"))
    return data + bytes(len(rt) - len(data))


# --- répartition (phase 481) --------------------------------------------------------------------------------------------------
class Zones:
    """Monstres par zone d'un épisode : {zone: {monstre: nombre moyen par traversée}}, d'après monstres.json."""

    def __init__(self, episode, chemin=None):
        d = json.loads(pathlib.Path(chemin or MONSTRES_ZONES).read_text(encoding="utf-8"))["épisodes"][str(episode)]
        num = lambda nom: int(nom.split()[0], 16)
        self.nombre = {z: {num(m): n for m, n in v.items()} for z, v in d["zones"].items()}
        self.boss = {num(m) for m in d["boss"]}
        self.exclus = self.boss | {num(m) for m in d["ne reçoivent rien"]}
        self.zone = {}                                   # monstre -> sa zone : jeu libre d'abord, puis le plus grand nombre
        for z, v in self.nombre.items():
            for m, n in v.items():
                if m not in self.boss and (m not in self.zone or self._rang(z, n) > self._rang(self.zone[m], self.nombre[self.zone[m]][m])):
                    self.zone[m] = z

    @staticmethod
    def _rang(zone, n):
        return zone != "Tour", n


def lire_repartition(chemin=None):
    """(part, taux au plus, seuil, {classe: monstres en plus}) d'après taux.json."""
    d = json.loads(pathlib.Path(chemin or TAUX).read_text(encoding="utf-8"))["répartition"]
    n = d["monstres en plus"]
    nb = {**dict.fromkeys("HRF", n["sections de classe"]), "M": n["Whitill"]}
    if not (0 <= d["part"] and 0 < d["taux au plus"] <= 1 and d["seuil"] > 0 and all(isinstance(x, int) and x >= 0 for x in nb.values())):
        fail(f"{chemin or TAUX} : répartition, valeurs hors bornes")
    return d["part"], d["taux au plus"], d["seuil"], nb


def ajouts(armes, listes, lacher, zones, reglage, plafond):
    """Rares à ajouter : {classe: [(monstre, case de 4 octets)]}. listes : {classe: {monstre: [cases]}}, monstres d'origine.
    Les monstres choisis sont les mêmes pour toutes les classes : d'abord les listes courtes de Whitill, qui a tous les rares."""
    part, au_plus, seuil, nb = reglage
    un = 2.0 ** 32
    taux = {k: {m: {c[1:]: chance(c[0]) / un for c in cs} for m, cs in v.items()} for k, v in listes.items()}
    total = {k: collections.Counter({m: sum(v.values()) for m, v in x.items()}) for k, x in taux.items()}
    charge = collections.Counter({m: len(v) for m, v in listes["M"].items()})
    laches = lambda m: zones.nombre[zones.zone[m]][m] * lacher[m] / 100 if m < len(lacher) else 0       # objets lâchés par traversée
    origines, out = collections.defaultdict(list), {k: [] for k in listes}
    for m in sorted(taux["M"]):
        if m in zones.zone and laches(m):
            for o in taux["M"][m]:
                origines[o].append(m)
    for o, z in sorted({(o, zones.zone[m]) for o, ms in origines.items() for m in ms}):
        voulu = {}                                       # classe -> (chances par traversée à ajouter, taux au plus)
        for k in listes:
            src = [(m, taux[k][m][o]) for m in origines[o] if zones.zone[m] == z and o in taux[k].get(m, {})]
            attendu = sum(laches(m) * t for m, t in src)
            if src and nb[k] and part and attendu < seuil and (k == "M" or armes.convient(o, k)):
                voulu[k] = attendu * part / nb[k], max(t for _m, t in src) * au_plus
        if not voulu:
            continue
        hotes = [m for m, n in zones.nombre[z].items() if n >= 2 and zones.zone.get(m) == z and m not in zones.exclus and laches(m)
                 and not any(o in taux[k].get(m, {}) for k in listes)]
        pris = 0
        for m in sorted(hotes, key=lambda m: (charge[m], -laches(m), m)):
            if pris == max(nb[k] for k in voulu):
                break
            codes = {}
            for k, (chances, haut) in voulu.items():
                if pris < nb[k]:
                    codes[k] = max((c for v, c in CODES if v <= min(chances / laches(m), haut) * un), key=chance, default=CODES[0][1])
            if any(total[k][m] + chance(c) / un > plafond for k, c in codes.items()):
                continue
            for k, c in codes.items():
                out[k].append((m, bytes([c]) + o))
                total[k][m] += chance(c) / un
            pris += 1
            charge[m] += 1
    return out


def etendre(armes, tables, lacher, zones, reglage, plafond):
    """Tables {classe: (cases, lignes)} avec les rares ajoutés, après ceux d'origine ; rend aussi {classe: monstres en plus}.
    Si une entrée déborde, sa classe a un monstre de moins par rare."""
    listes = {k: {m: [c] + [q for z, q in lignes if z == EN_PLUS + m] for m, c in cases.items()} for k, (cases, lignes) in tables.items()}
    nb = dict(reglage[3])
    while True:
        out, trop = {}, []
        for k, plus in ajouts(armes, listes, lacher, zones, (*reglage[:3], nb), plafond).items():
            cases, lignes = dict(tables[k][0]), list(tables[k][1])
            for m, c in plus:
                if m in cases:
                    lignes.append((EN_PLUS + m, c))
                else:
                    cases[m] = c
            out[k] = cases, lignes
            if taille_rt(len(lignes)) > TAILLE:
                trop.append(k)
        if not trop:
            return out, nb
        for k in trop:
            if not nb[k]:
                fail(f"classe {k} : liste trop longue, même sans répartition")
            nb[k] -= 1


def taille_rt(n):
    """Octets d'une entrée de n lignes (ecrire_rt)."""
    haut = lambda x, a: -(-x // a) * a
    return haut(haut(haut(4 * MONSTRES + 5 * n, 4) + 16, 32) + 6, 32) + 32


def repartir(C, rt, pt, pmt, say):
    """ITEMRT.AFS (octets) : une table par classe, pour les deux épisodes ; même taille de fichier."""
    if RAW == "gc":
        say("rares par section : ceux du GC (--butin-sections gc)")
        return rt
    armes = Armes(C["itempmt"], pmt)
    f, g = list(C["afs"].read(rt).files), C["afs"].read(pt).files
    taux, regle, plus, haut, plafonnes, moins = lire_taux(), lire_repartition(), 0, 0.0, set(), []
    zones, facteur = [Zones(1), Zones(2)], lire_multiplicateur()
    bilan = Bilan(facteur)
    for debut in range(0, len(f), 10):
        if len({bytes(taux_monstres(x)) for x in g[debut:debut + 10]}) != 1:
            fail(f"entrées {debut} à {debut + 9} : taux de lâcher différents selon la section")
        dix = [lire_rt(x) for x in f[debut:debut + 10]]
        tables = {k: table(armes, dix, k, taux) for k in "HRFM"}
        for k, (cases, lignes) in tables.items():
            for m, c in cases.items():
                x = [c] + [q for z, q in lignes if z == EN_PLUS + m]
                if taux[0][k][0] == "meilleur" and sum(max(chance(d[0][m][0]) for d in dix if d[0].get(m, b"")[1:] == q[1:])
                                                       for q in x) * taux[0][k][1] > taux[1] * 2 ** 32:
                    plafonnes.add((debut, m))
        tables, nb = etendre(armes, tables, taux_monstres(g[debut]), zones[debut // 40], regle, taux[1])
        if facteur != 1:
            tables = {k: multiplier(*t, facteur, taux[1], bilan) for k, t in tables.items()}
        moins += [f"{k} épisode {1 + debut // 40} {debut // 10 % 4} : {n}" for k, n in nb.items() if n != regle[3][k]]
        for cases, lignes in tables.values():
            somme = collections.Counter({m: chance(c[0]) for m, c in cases.items()})
            for z, c in lignes:
                somme[z - EN_PLUS] += chance(c[0]) if z >= EN_PLUS else 0
            haut = max(haut, max(somme.values()) / 2 ** 32)
        for s in range(10):
            f[debut + s] = ecrire_rt(*tables[CLASSES[s]])
            plus = max(plus, len(tables[CLASSES[s]][1]))
    data = C["afs"].write(C["afs"].AfsArchive(f, "auto"))
    if len(data) > len(rt):
        fail(f"ITEMRT.AFS : {len(data)} octets, {len(rt)} avant")
    say(f"rares par classe (phase 462) : {len(f)} entrées de {TAILLE} octets, {plus} lignes au plus ; "
        f"chance d'un rare par monstre {100 * haut:.1f} % au plus ; {len(plafonnes)} monstres plafonnés"
        + (f" ; monstres en plus réduits, faute de place : {', '.join(moins)}" if moins else ""))
    if facteur != 1:
        say(str(bilan))
    return data + bytes(len(rt) - len(data))


def main(argv):
    if len(argv) != 3:
        raise SystemExit(__doc__)
    facteur, entree, sortie = float(argv[0]), pathlib.Path(argv[1]), pathlib.Path(argv[2])
    if sortie.exists():
        fail(f"{sortie} existe déjà : garder les tables à 1, écrire ailleurs")
    if EXT.parents[2] in sortie.resolve().parents:
        fail("sortie dans le dépôt : données du disque")
    s = importlib.util.spec_from_file_location("weapon146", pathlib.Path(__file__).with_name("weapon146.py"))
    w = importlib.util.module_from_spec(s)
    s.loader.exec_module(w)
    sortie.write_bytes(multiplier_afs(w.converters(EXT.parents[2]), entree.read_bytes(), facteur))


if __name__ == "__main__":
    main(sys.argv[1:])
