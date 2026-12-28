"""Phase 346 (docs/dc/545) : deux consoles dans la même partie ont-elles les mêmes monstres ?

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/deux346.py IMAGE.gdi NOM [--etages 1] [--ecrans 156,157] [--coeurs 4-5,6-7] [--temoin]

Deux Flycast, un newserv local isolé, partie d'épisode 1 en Hard. A joue d'abord seul, puis B arrive (6x6B à 6x6E), puis chacun
frappe à son tour, puis B passe par la ville pendant que A continue. Les coups sont ceux du jeu : PV des monstres jamais écrits.
B est faible exprès : ses monstres restent blessés, on compare donc aussi les dégâts.
Après chaque pas, relevé des deux consoles (une seule image du jeu chacune) et comparaison, répétée tant que les messages circulent.
--temoin : fausse à la main un état chez B ; la comparaison doit le voir."""
import argparse
import json
import pathlib
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import campagne as C  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import scenes  # noqa: E402
import piege  # noqa: E402
import visite  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from echange427 import MOV2A, VERSION, objet  # noqa: E402
from enligne import ENTITES, NB_ENTITES, POS  # noqa: E402
from pilote import BOUTONS, Panne, Partie  # noqa: E402
from tour416 import taches  # noqa: E402
from version import journal  # noqa: E402

GRAINE, INTERRUPTEURS, VARIANTES, ACTIF = 0x8C428B00, 0x8C473540, 0x8C4F23C0, 0x8C527F44
ENNEMIS, FICHES, ETATS_O, ETATS_E, NB_O, NB_E = 0x8C47F754, 0x8C47F7A0, 0x8C47F80C, 0x8C47F810, 0x8C47F814, 0x8C47F818
SALLE = 0x2C                                               # salle d'une entité : le verrouillage de cible (8C0DA570) exige la même pour le joueur et le monstre
AVANT = 0x48                                               # position de l'image d'avant, point de départ du balayage des murs
SPHERES = 0xDC
EDK, EDK_BONUS = 0x1D0, 0x1A2                              # résistance à la mort subite (100) ; le gaz du Mericarol passe outre : temple359.sans_mort_subite
ID, SALLE_J, DRAPEAUX, PV, ANGLE, MORT = 0x20, 0x32, 0x34, 0x330, 0x64, 0x800
ETATS = 18
FICHES_O, OBJETS = 0x8C47F750, 0x8C47F758                 # map_object_sets (0x44 octets), comptes par étage
COUP = 0xF00400                                            # bits du dernier coup : achevé par les deux à la fois, chacun garde ceux de l'autre (doc 549)
TAS = range(0x8C5A0000, 0x8CF00000)                       # modules de monstres chargés dans le tas : leur adresse change d'une console à l'autre
RAPPY = 0x8C26D564                                         # TObjEneLappy
MOTHMANT, MUR = 0x8C26D774, 0x01A7                        # TObjEneBm3Fly ; TOVS2Wall01
CIBLE = 0x23                                               # TOAttackableCol, cible à frapper
# Le nid de Mothmants en refait sans cesse avec les mêmes numéros ; Pan Arms efface ses dégâts partagés quand il est recréé (8C15E12C)
# Un Recon recréé a tous ses PV, sur GC aussi (8031D8D0) ; le prochain coup (6x0A) remet le total chez tous
RECOBOX = 0xDF
FICHES_CONNUES = {0x42: "nid de Mothmants", 0x65: "Pan Arms", RECOBOX: "Recon"}


def vaincu(vt, pv, drapeaux):
    """Un Rappy abattu se relève et s'enfuit : le jeu lui ôte le bit « mort » et lui met 1 PV (8C051850). Le moment et le
    cap sont propres à chaque console, et il court jusqu'au premier obstacle : il peut rester longtemps chez l'une seulement (doc 549)."""
    return bool(drapeaux & MORT) or (vt == RAPPY and pv == 1)


def meme_classe(x, y):
    """Même table de fonctions, ou deux copies d'un module chargé dans le tas (aligné sur 32 octets). Le type vient de la fiche, comparée aussi."""
    return x == y or (x in TAS and y in TAS and (x - y) % 32 == 0)


def releve(p):
    """Tout l'état partagé, lu entre deux images : il ne peut pas changer pendant la lecture."""
    v = p.lua(f"""local m = flycast.memory
      local function bloc(a, n) local t = {{}} for i = 0, n - 1 do t[#t + 1] = string.format("%08x", m.read32(a + 4 * i) & 0xFFFFFFFF) end
        return table.concat(t) end
      local ne, no = m.read32({NB_E}), m.read32({NB_O})
      local nf = 0 for i = 0, {ETATS - 1} do nf = nf + m.read32({FICHES} + 4 * i) end
      local ids = {{}} for i = 0, nf - 1 do ids[#ids + 1] = string.format("%08x%08x", m.read32(m.read32({ENNEMIS}) + 72 * i) & 0xFFFFFFFF,
        m.read32(m.read32({ENNEMIS}) + 72 * i + 8) >> 16 & 0xFFFF) end
      local vif = {{}}
      for i = 0, math.min(m.read32({NB_ENTITES}), 396) - 1 do
        local o = m.read32({ENTITES} + 4 * i)
        if o >= 0x8C010000 and o < 0x8D000000 and o % 4 == 0 then
          local id = m.read16(o + {ID})
          if id >= 0x1000 and id < 0x4000 then
            local t = {{}} for _, k in ipairs({{0, 4, 8}}) do t[#t + 1] = string.format("%08x", m.read32(o + {POS} + k) & 0xFFFFFFFF) end
            vif[#vif + 1] = string.format("%x %x %x %x %x %x ", o, id, m.read16(o + 0x2C), m.read32(o + 0x18) & 0xFFFFFFFF, m.read16(o + {PV}), m.read32(o + {DRAPEAUX}) & 0xFFFFFFFF)
              .. table.concat(t, " ")
          end
        end
      end
      return table.concat({{bloc({GRAINE}, 1), bloc({visite.ETAGE}, 1), bloc({FICHES}, {ETATS}), table.concat(ids), bloc(m.read32({ETATS_E}), 3 * ne),
        bloc(m.read32({ETATS_O}), no), bloc({INTERRUPTEURS}, 144), table.concat(vif, ";"), bloc({VARIANTES}, 36) .. bloc({ACTIF}, 1),
        (function() local t, a = {{}}, m.read32({FICHES_O}) for i = 0, no - 1 do t[#t + 1] = string.format("%08x", m.read16(a + 0x44 * i)) end
          return table.concat(t) end)(), bloc({OBJETS}, {ETATS})}}, "|")""")
    mots = lambda s: [int(s[i:i + 8], 16) for i in range(0, len(s), 8)]
    g, etage, nf, ids, ee, eo, sw, vif, var, to, no = v.split("|")
    e = mots(ee)
    ids = mots(ids)                                        # par fiche : type et drapeaux (8 : vaincu), identifiant
    r = dict(graine=mots(g)[0], etage=mots(etage)[0], fiches=mots(nf), ids=[x & 0xFFFF for x in ids], vaincus=[i for x, i in zip(ids[::2], ids[1::2]) if x >> 16 & 8],
             ennemis=[dict(drapeaux=e[i], objet=e[i + 1] & 0xFFFF, degats=e[i + 1] >> 16, effets=e[i + 2]) for i in range(0, len(e), 3)],
             objets=mots(eo), interrupteurs=mots(sw), variantes=mots(var), types=mots(to), nb_objets=mots(no), vivants={})
    for x in filter(None, vif.split(";")):
        o, i, salle, vt, pv, d, *xyz = x.split()
        r["vivants"][int(i, 16)] = dict(o=int(o, 16), salle=int(salle, 16), vt=int(vt, 16), pv=int(pv, 16), mort=vaincu(int(vt, 16), int(pv, 16), int(d, 16)),
                                        pos=[struct.unpack("<f", struct.pack("<I", int(k, 16)))[0] for k in xyz])
    return r


def fiche(r, i):
    """Type de la fiche qui a réservé l'état i (enfants compris) : la dernière dont l'identifiant ne dépasse pas 0x1000 + i."""
    t = [(x, n) for n, x in zip(r["ids"][::2], r["ids"][1::2]) if x <= 0x1000 + i]
    return max(t)[1] if t else None


def connue(r, i):
    """Nom de l'écart d'origine attendu pour l'état i, ou None. Une Recobox compte comme tout monstre ; ses Recons, non."""
    t = fiche(r, i)
    return None if t == RECOBOX and 0x1000 + i in r["ids"][1::2] else FICHES_CONNUES.get(t)


def comparer(a, b):
    """(écarts, info). écarts : {quoi: [...]}, vide si les deux consoles s'accordent. info : « place », plus grande distance entre les deux
    copies d'un monstre ; « connus », écarts que le code d'origine fait aussi en épisode 1 (doc 545 §4), avec leur nombre."""
    f, connus = {}, {}

    def connu(quoi):
        connus[quoi] = connus.get(quoi, 0) + 1
    for k in ("graine", "variantes", "fiches", "ids"):
        if a[k] != b[k]:
            f[k] = [a[k], b[k]] if k == "graine" else [i for i, (x, y) in enumerate(zip(a[k], b[k])) if x != y][:8] or [len(a[k]), len(b[k])]
    for k in ("ennemis", "objets", "interrupteurs"):
        if len(a[k]) != len(b[k]):
            f[k] = [len(a[k]), len(b[k])]
            continue
        d = []
        for i, (x, y) in enumerate(zip(a[k], b[k])):
            if x == y:
                continue
            if k == "ennemis":
                t = fiche(a, i)
                # 0xFFFF : butin déjà donné. Le bit « mort » de l'état peut manquer : il date du dernier coup reçu (Poison Lily)
                if {**x, "objet": 0} == {**y, "objet": 0} and (x["drapeaux"] & MORT or 0xFFFF in (x["objet"], y["objet"])):
                    connu("numéro d'objet d'un mort")
                elif x["drapeaux"] & y["drapeaux"] & MORT and (x["objet"] == y["objet"] or 0xFFFF in (x["objet"], y["objet"])) and (x["drapeaux"] ^ y["drapeaux"]) & ~COUP == 0 and all(x[q] == y[q] for q in ("degats", "effets")):
                    connu("coups croisés sur un mort")
                elif connue(a, i):
                    connu(connue(a, i))
                elif (x["drapeaux"] ^ y["drapeaux"]) & MORT and all(0x1000 + i in r["vaincus"] and 0x1000 + i not in r["vivants"] for r in (a, b)):
                    # vaincu et parti chez les deux ; un 6x0A « réveillé, sans dégât » de l'autre console a croisé le coup (doc 558)
                    connu("état croisé sur un mort")
                else:
                    d.append((i, hex(t or 0), x, y))
            elif k == "objets":                               # moitié basse : état ; haute : numéro d'objet
                t = a["types"][i]
                if (x ^ y) & 0xFFFF == 0 and 0xFFFF in (x >> 16, y >> 16):
                    connu("numéro d'objet d'une caisse")
                elif (x ^ y) & 0xFFFF == 0 and t == MUR:
                    connu("mur à casser")
                elif (x ^ y) & 0xFFFF == 1 and t == CIBLE:    # cassée chez les deux à la fois : le 6x91 de l'autre porte l'ancien état (8C2630E4) ; l'interrupteur est comparé à part
                    connu("cible à frapper")
                else:
                    d.append((i, hex(t), hex(x), hex(y), next(e for e in range(ETATS) if i < sum(a["nb_objets"][:e + 1]))))
            elif i >= 142:                                    # le jeu coupe les 8 derniers octets de 6x6E (étage 17, interrupteurs 0xC0 et plus)
                connu("fin des interrupteurs")
            else:
                d.append((i, x, y))
        if d:
            f[k] = d[:8]
    place = 0
    if a["etage"] == b["etage"]:
        fa, fb = ({i for i, x in r["vivants"].items() if x["vt"] == RAPPY and x["pv"] == 1} for r in (a, b))
        for _ in fa ^ fb:
            connu("Rappy en fuite chez un seul")
        va, vb = ({i: x for i, x in r["vivants"].items() if not x["mort"]} for r in (a, b))
        d = [(hex(i), "A" if i in va else "B", hex((va.get(i) or vb[i])["vt"])) for i in sorted(va.keys() ^ vb.keys())]
        d += [(hex(i), k, hex(va[i]["vt"]), [va[i][k], vb[i][k]]) for i in sorted(va.keys() & vb.keys()) for k in ("vt", "pv")
              if not (meme_classe if k == "vt" else int.__eq__)(va[i][k], vb[i][k])]
        for x in d[:]:
            t = connue(a, int(x[0], 16) - 0x1000)
            if t:
                connu(t)
                d.remove(x)
        if d:
            f["vivants"] = d[:8]
        place = max((sum((x - y) ** 2 for x, y in zip(va[i]["pos"], vb[i]["pos"])) ** 0.5 for i in va.keys() & vb.keys()), default=0)
    return f, dict(place=round(place), connus=connus)


def tenir(p, n):
    """Laisse passer n images, le joueur gardé en vie : PV pleins et résistance à la mort subite, comme pendant les coups."""
    j = enligne.moi(p)
    p.lua(f"""local m = flycast.memory return function(k)
        if m.read32({j + DRAPEAUX}) & {MORT} == 0 then
          m.write16({j + PV}, m.read16({j + 0x198})) m.write16({j + EDK}, 100) m.write16({j + EDK_BONUS}, 100) end
        return k >= {n} end""", 60 + n // 10)


def frapper(p, cible, images=900):
    """Le joueur de cette console est tenu devant le monstre « cible » (identifiant) et frappe. Rend les dégâts vus sur cette console."""
    j = enligne.moi(p)
    v = releve(p)["vivants"].get(cible)
    if not v or v["mort"]:
        return None
    o, a = v["o"], 1 << BOUTONS["A"]
    s = p.r32(o + SPHERES)
    rayon = struct.unpack("<f", p.lire(s + 0xC, 4))[0] if 0x8C010000 <= s < 0x8D000000 else 0
    dz = 12 if not 15 < rayon < 60 else round(rayon) + 8  # dans un gros corps (Mericarol : 25), le jeu repousse le joueur et aucun coup ne porte
    if v["vt"] == RAPPY:                                   # touché par un joueur à 100 unités ou plus, il fuit (8C051518) : l'autre console doit nous voir près de lui
        aller_sur(p, v["pos"][0], v["pos"][1], v["pos"][2] + 12, 5)
        pas(p)
    r = p.lua(f"""local m = flycast.memory
      local function f32(a) return string.unpack('<f', string.pack('<I4', m.read32(a) & 0xFFFFFFFF)) end
      local function w32f(a, x) m.write32(a, string.unpack('<I4', string.pack('<f', x))) end
      return function(k)
        local la = m.read16({o + ID}) == {cible}
        local pv = la and m.read16({o + PV}) or 0
        if not la or pv < {v['pv']} or m.read32({o + DRAPEAUX}) & {MORT} ~= 0 or k >= {images} then
          flycast.input.releaseButtons(1, {a}); return true, tostring(k < {images} and {v['pv']} - pv or -1) end
        local perte = m.read16({j + 0x198}) - m.read16({j + PV})   -- PV perdus dans l'image : dit ce qui a tué le joueur
        if perte > 0 then pertes = pertes or {{}}; pertes[#pertes + 1] = k .. ":" .. perte; if #pertes > 12 then table.remove(pertes, 1) end end
        m.write16({j + PV}, m.read16({j + 0x198}))
        m.write16({j + EDK}, 100) m.write16({j + EDK_BONUS}, 100)
        m.write16({j + SALLE_J}, m.read16({o + SALLE}))
        m.write16({j + SALLE}, m.read16({o + SALLE}))
        local x, y, z = f32({o + POS}), f32({o + POS + 4}), f32({o + POS + 8})
        if (x - f32({j + POS})) ^ 2 + (z + {dz} - f32({j + POS + 8})) ^ 2 > 9 then
          for _, a in ipairs({{{j + POS}, {j + AVANT}}}) do w32f(a, x); w32f(a + 4, y); w32f(a + 8, z + {dz}) end
        end
        m.write32({j + ANGLE}, 0x8000)
        if k % 24 == 0 then flycast.input.pressButtons(1, {a}) elseif k % 24 == 6 then flycast.input.releaseButtons(1, {a}) end
        return false
      end""", 120)
    tenir(p, 30)
    if p.r32(j + DRAPEAUX) & MORT:
        raise Panne(f"joueur mort devant {cible:#x}, classe {v['vt']:#x}, PV {p.r32(j + PV) & 0xFFFF}, pertes {p.lua('return table.concat(pertes or {}, chr32)'.replace('chr32', 'string.char(32)'))}")    # il n'a plus de cible : la suite ne vaudrait rien
    return int(r)


def chercher(p, visites=60):
    """Marche d'objet en objet jusqu'à ce que des monstres vivent sur cette console."""
    vus = set()
    for _q, _v, x, y, z in scenes.entites(p):
        if [i for i, v in releve(p)["vivants"].items() if not v["mort"]]:
            return True
        cle = (round(x / 80), round(z / 80))
        if cle in vus or not -1e5 < x < 1e5 or len(vus) > visites:
            continue
        vus.add(cle)
        aller_sur(p, x, y + 2, z)
    return False


def aller_sur(p, x, y, z, n=90):
    """Pose le joueur ; vrai s'il y est. Le jeu balaie le trajet depuis l'ancienne position (+0x48) et bute sur les murs : on l'écrit aussi.
    Refusé malgré tout (sol absent à cette hauteur) : on repasse par le point d'arrivée sur l'étage, puis on essaie plus bas et plus haut."""
    j = enligne.moi(p)
    base = p.__dict__.setdefault("arrivees", {}).setdefault(p.r32(visite.ETAGE), struct.unpack("<3f", p.lire(j + POS, 12)))
    la = lambda: all(abs(u - v) < 15 for u, v in zip(struct.unpack("<3f", p.lire(j + POS, 12))[::2], (x, z)))

    def poser(q, m):
        for a in (POS, AVANT):
            for k, f in enumerate(q):
                p.w32(j + a + 4 * k, struct.unpack("<I", struct.pack("<f", f))[0])
        tenir(p, m)
    poser((x, y, z), n)
    for dy in (0, -8, -16, 10, 25):
        if la():
            return True
        poser(base, 10)
        poser((x, y + dy, z), max(n, 20))
    if not la():                                           # salle isolée : tenu en place une seconde, le temps qu'un déclencheur nous voie
        w = [struct.unpack("<I", struct.pack("<f", f))[0] for f in (x, y, z)]
        p.lua("local m = flycast.memory return function(k) " + " ".join(f"m.write32({j + a + 4 * k}, {w[k]})" for a in (POS, AVANT) for k in range(3))
              + " return k >= 30 end", 90)
    return la()


def pas(p):
    """Un pas et retour : un joueur seulement déplacé en mémoire est cru ailleurs par l'autre console."""
    for x in "ik":
        p.touche("keydown", x)
        p.images(3)
        p.touche("keyup", x)
        p.images(20)


def boutons(p, n, saut=0):
    """Se place sur des boutons de l'étage (TOKey et dérivés) et appuie sur A ; rend le nombre d'interrupteurs posés en plus."""
    compte = lambda: sum(bin(w).count("1") for w in releve(p)["interrupteurs"])
    avant = compte()
    for o in taches(p, "Key")[saut:]:
        if compte() - avant >= n:
            break
        aller_sur(p, *struct.unpack("<3f", p.lire(o + POS, 12)))
        pas(p)
        p.bouton("A", apres=60)
    return compte() - avant


def preparer(p, fort, atp=None):
    p.images(60)
    p.accelerer()
    enligne.menu_mode(p)
    p.accelerer(False)
    p.lua(f"flycast.memory.write16({VERSION}, {MOV2A})")
    f = C.fiche(p)
    C.classe(f, "HUcast")                                  # androïde : une Poison Lily ne le paralyse pas (doc 549)
    C.niveau_exp(p, f, 200 if fort else 60)
    C.niveau(f, 200 if fort else 60, atp=atp or (1300 if fort else 330), ata=1900, hp=1500, dfp=500)
    C.objets(f, [(objet("000100"), b"", True), objet("030000", 5)])
    C.poser_fiche(p, f)
    enligne.connexion(p, aide=True)
    piege.poser(p)


class Banc:
    def __init__(self, a, b, classe=0):
        self.classe = classe
        self.a, self.b, self.r = a, b, []

    def accord(self, quoi, essais=15):
        """Compare jusqu'à l'accord : un message met quelques images à passer. Un écart qui reste est une faute."""
        for k in range(essais):
            with ThreadPoolExecutor(2) as t:
                x, y = t.map(releve, (self.a, self.b))
            f, info = comparer(x, y)
            if not f:
                break
            self.a.images(20)
            self.b.images(20)
        n = [sum(1 for e in r["ennemis"] if e["drapeaux"] & MORT) for r in (x, y)]
        d = [sum(1 for e in r["ennemis"] if e["degats"]) for r in (x, y)]
        s = [sum(bin(w).count("1") for w in r["interrupteurs"]) for r in (x, y)]
        vif = [sum(not v["mort"] for v in r["vivants"].values()) for r in (x, y)]
        self.r.append(dict(quoi=quoi, etages=[x["etage"], y["etage"]], attente=k * 20, morts=n, blesses=d, interrupteurs=s, vivants=vif, vaincus=[len(r["vaincus"]) for r in (x, y)], **info, ecarts=f))
        print("FAUTE" if f else "OK   ", {k: v for k, v in self.r[-1].items() if k != "ecarts" or v}, flush=True)
        return not f

    def coups(self, p, n):
        """n monstres frappés par la console p (une touche chacun)."""
        t = []
        for _ in range(n * 3):
            if len(t) == n:
                break
            if not chercher(p):
                break
            viv = {i: v for i, v in releve(p)["vivants"].items() if not v["mort"]}
            c = [i for i, v in viv.items() if v["vt"] == self.classe] or list(viv)
            if c:
                d = frapper(p, c[len(t) % len(c)])
                if d is not None and d >= 0:
                    t.append((hex(c[len(t) % len(c)]), d, "M" if viv[c[len(t) % len(c)]]["vt"] == MOTHMANT else ""))
        print("     coups", "A" if p is self.a else "B", t, flush=True)
        return t


def jouer(o):
    e, c = ([int(x) for x in o.ecrans.split(",")] if o.ecrans else [None] * 2), o.coeurs.split(",")
    r, loin = {}, []
    with Partie(o.gdi, o.nom + "-a", e[0], c[0], serveur=True) as a, Partie(o.gdi, o.nom + "-b", e[1], c[1], chez=a, console=2) as b, \
            ThreadPoolExecutor(2) as t:
        k = Banc(a, b, o.classe)
        try:
            for x in [t.submit(preparer, a, True), t.submit(preparer, b, False)]:
                x.result()
            (creer_ep2 if o.ep2 else enligne.creer_partie)(a)
            enligne.aller(a, o.etages[0])
            r["seul"] = k.coups(a, 4)
            multi.rejoindre(b)
            for p, q in ((a, "a"), (b, "b")):
                p.photo(f"arrivee-{q}")
            r["actif"] = [p.r32(ACTIF) for p in (a, b)]
            print("     épisode 2 actif", r["actif"], flush=True)
            k.accord("B arrive en cours de partie")
            for et in o.etages:
                for p in (a, b):
                    enligne.aller(p, et)
                k.accord(f"étage {et}, ensemble")
                for tour in range(o.tours):
                    r[f"{et}-{tour}"] = [k.coups(a, 3), k.coups(b, 3)]
                    k.accord(f"étage {et}, tour {tour + 1}")
                r[f"{et}-boutons"] = [boutons(a, 2), boutons(b, 2)]
                print("     boutons", r[f"{et}-boutons"], flush=True)
                k.accord(f"étage {et}, boutons")
                for p, q in ((a, "a"), (b, "b")):
                    p.photo(f"etage{et}-{q}")
                enligne.aller(b, 0)
                r[f"{et}-sans-B"] = k.coups(a, 3)
                k.accord(f"étage {et}, B en ville")
                enligne.aller(b, et)
                if not k.accord(f"étage {et}, B revenu") and set(k.r[-1]["ecarts"]) == {"vivants"}:
                    # B n'est pas dans la salle de A : le jeu ne crée une vague que près d'un joueur. Il le rejoint, puis on compare
                    r[f"{et}-salles"] = [dict(o=[(hex(i), v["salle"], hex(v["vt"])) for i, v in releve(p)["vivants"].items() if not v["mort"]],
                                              joueur=[p.lire(enligne.moi(p) + SALLE_J, 2).hex(), p.lire(enligne.moi(p) + POS, 12).hex()])
                                         for p in (a, b)]
                    print("     salles", r[f"{et}-salles"], flush=True)
                    aller_sur(b, *struct.unpack("<3f", a.lire(enligne.moi(a) + POS, 12)), n=300)
                    k.r[-1]["quoi"] += " (loin de A)"
                    loin.append(k.r.pop())
                    k.accord(f"étage {et}, B a rejoint A")
            if o.temoin:
                i = next(i for i, x in enumerate(releve(b)["ennemis"]) if not x["degats"])
                b.w32(b.r32(ETATS_E) + 12 * i + 4, b.r32(b.r32(ETATS_E) + 12 * i + 4) | 0x70000)
                r["temoin_vu"] = not k.accord("témoin : 7 dégâts ajoutés à la main chez B", 3)
                k.r.pop()
        except Exception as x:  # noqa: BLE001 — l'état des deux consoles est utile
            r["panne"] = repr(x)
            print("PANNE", repr(x), flush=True)
            for p in (a, b):
                if p.p.poll() is None and p.x.poll() is None:
                    p.photo("panne")
        r["pas"], r["loin"] = k.r, loin
        r["serveur"] = journal(a, r"Error (processing|in client)|Ignored error|not updated")[:30]
        print(*r["serveur"], sep="\n")
        (a.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    ok = "panne" not in r and not any(x["ecarts"] for x in k.r) and r.get("temoin_vu", True)
    print("ACCORD" if ok else "DÉSACCORD", len(k.r), "comparaisons", len(r["serveur"]), "erreurs du serveur")
    return not ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--etages", type=lambda s: [int(x) for x in s.split(",")], default=[1])
    ap.add_argument("--tours", type=int, default=3)
    ap.add_argument("--ecrans", help="par défaut : écrans libres")
    ap.add_argument("--coeurs", default="4-5,6-7")
    ap.add_argument("--temoin", action="store_true")
    ap.add_argument("--classe", type=lambda x: int(x, 16), default=0, help="vtable des monstres à frapper d'abord, par exemple 8C26D774 (Mothmant)")
    ap.add_argument("--ep2", action="store_true", help="partie « Ver.2 Episode 2 » (phase 347)")
    return jouer(ap.parse_args())


if __name__ == "__main__":
    sys.exit(main())
