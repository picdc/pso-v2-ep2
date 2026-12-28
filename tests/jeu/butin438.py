"""Phase 438 (docs/dc/570) : le butin de l'épisode 2 à deux en ligne. Même objet sur les deux consoles et au serveur ?

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/butin438.py IMAGE.gdi NOM [--etages 1,2] [--mode client|shared] [--rares] [--coeurs 0-1,2-3]

Le serveur doit avoir l'API HTTP (HTTPListen dans son config.example.json) : il donne ses objets au sol et sa copie des sacs.
Partie d'épisode 2 en Hard. A joue d'abord seul sur le premier étage, puis B rejoint : les objets déjà au sol doivent être là chez lui.
Puis, à chaque étage : les deux tuent et cassent des caisses ; A ramasse, B ramasse, les deux visent le même objet ; A et B posent un objet
et l'autre le prend ; B part en ville pendant que A continue, puis revient. Après chaque pas, comparaison à trois :
  au sol   table du jeu (floor_items_table0) des deux consoles, liste du serveur : étage, numéro, 12 + 4 octets, place ;
  objets   sur l'étage courant, chaque entrée a son TItem au sol, et chaque TItem au sol son entrée (sinon : fantôme) ;
  sacs     de A et de B, vus par A, par B et par le serveur : numéro et contenu ; mésètas.
--rares : tous les tirages sont rares (table du jeu forcée chez le chef, ou $allrare au serveur en mode shared)."""
import argparse
import collections
import json
import pathlib
import re
import struct
import subprocess
import sys
import time
import traceback
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import appel_local as L  # noqa: E402
import campagne as C  # noqa: E402
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import piege  # noqa: E402
import temple359 as T  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import BOUTONS, IP, Panne, Partie  # noqa: E402
from tour416 import taches  # noqa: E402
from version import journal  # noqa: E402

PORT = 5099
SOL, SOL_NB = 0x8C4ECDC4, 0x8C4ECDC8                      # floor_items_table0, floor_items_table1
TABLE, TABLE_NB = 0x8C4794F8, 0x8C4794EC                  # item_table, item_table_count : tous les TItem, triés par numéro
TENU, PROPRIO, NUMERO, CODE, LIRE = 0xE4, 0xE6, 0xE8, 0x134, 0x84   # TItem ; LIRE : slot 33 de la vtable (contenu de l'objet)
POSER = 0x8C02349C                                        # player_drop_inventory_item (joueur, numéro, nombre)
REPLACER, ETAGE_J = 0x8C192BD8, 0x37C                     # floor_items_respawn_for_area ; étage du joueur (TObjPlayer)
PT, RT = 0x8C51640C, 0x8C516410                           # item_drop_pt_data, item_drop_rare_table
MESETA = 4


def http(a, chemin):
    """Une lecture de l'API du serveur, dans l'espace réseau isolé de la partie."""
    for _ in range(5):
        r = subprocess.run(["nsenter", "--user", "--net", "--preserve-credentials", "-t", str(a.p.pid), "curl", "-s", "-m", "10",
                            f"http://{IP}:{PORT}/y/{chemin}"], capture_output=True)
        if r.returncode == 0 and r.stdout:
            return json.loads(r.stdout)
        time.sleep(0.5)
    raise Panne(f"API du serveur muette : {r}")


def contenu(d1, d2):
    """Contenu comparable. Mésètas : seul le montant compte."""
    d1 = bytes(d1)
    return ("meseta", struct.unpack("<I", bytes(d2))[0]) if d1[0] == MESETA else (d1.hex(), bytes(d2).hex())


def du_serveur(hexa):
    m = hexa.replace("(", "").replace(")", "").split()     # « XXXXXXXX » : octets dans l'ordre de la mémoire (mots gros-boutistes)
    d1, d2 = bytes.fromhex("".join(m[:3])), bytes.fromhex(m[4])
    if d1[0] == 2:                                         # Mag : le serveur garde synchro, QI, attaques et couleur à part ; la Ver.2 les range ailleurs
        w, (synchro, qi, pb, couleur) = struct.unpack("<4H", d1[4:]), d2
        haut = (pb >> 1 & 1, pb >> 2 & 1, 0, 0)
        w = [(x & (0x7FFE if k < 2 else 0xFFFE)) | haut[k] << 15 | couleur >> k & 1 for k, x in enumerate(w)]
        d1, d2 = d1[:4] + struct.pack("<4H", *w), struct.pack("<2H", qi, synchro | (pb & 1) << 15)
    return contenu(d1, d2)


def sol(p):
    """{(étage, numéro): (contenu, x, z)} : la table des objets au sol, étages 0 à 17."""
    v = p.lua(f"""local m = flycast.memory
      local a, b, out = m.read32({SOL}), m.read32({SOL_NB}), {{}}
      for e = 0, 17 do local l, n = m.read32(a + 4 * e), m.read32(b + 4 * e)
        if l ~= 0 then for k = 0, n - 1 do local t = {{}}
          for i = 0, 8 do t[#t + 1] = string.format("%08x", m.read32(l + 0x24 * k + 4 * i) & 0xFFFFFFFF) end
          out[#out + 1] = e .. ":" .. table.concat(t) end end end
      return table.concat(out, " ")""")
    r = {}
    for x in v.split():
        e, h = x.split(":")
        o = b"".join(struct.pack("<I", int(h[i:i + 8], 16)) for i in range(0, 72, 8))
        x, z = struct.unpack_from("<2f", o, 4)
        r[int(e), struct.unpack_from("<I", o, 0x1C)[0]] = (contenu(o[0x10:0x1C], o[0x20:0x24]), round(x, 1), round(z, 1))
    return r


def titems(p):
    """[(adresse, numéro, tenu, propriétaire, code, vtable)] de tous les TItem."""
    v = p.lua(f"""local m, out = flycast.memory, {{}}
      for k = 0, math.min(m.read32({TABLE_NB}), 1024) - 1 do local o = m.read32({TABLE} + 4 * k)
        if o >= 0x8C010000 and o < 0x8D000000 then out[#out + 1] = string.format("%x:%x:%x:%x:%02x%02x%02x:%x", o, m.read32(o + {NUMERO}) & 0xFFFFFFFF,
          m.read16(o + {TENU}), m.read16(o + {PROPRIO}), m.read8(o + {CODE}), m.read8(o + {CODE + 2}), m.read8(o + {CODE + 4}), m.read32(o + 0x18) & 0xFFFFFFFF) end end
      return table.concat(out, " ")""")
    out = []
    for x in v.split():
        o, n, t, q, c, vt = x.split(":")
        out.append((int(o, 16), int(n, 16), int(t, 16), int(q, 16), c, int(vt, 16)))
    return out


def lire_objet(p, o, vt):
    """Contenu de l'objet par sa propre fonction (celle que le jeu emploie pour l'envoyer ou le sauver)."""
    fn = p.r32(vt + LIRE)
    L.ecrire(p, L.TAMPON, bytes(20))
    L.appeler(p, fn, o, L.TAMPON)
    b = p.lire(L.TAMPON, 20)
    return contenu(b[:12], b[16:20])


def sacs(p):
    """{place: {numéro: contenu}} des sacs des deux joueurs, vus par cette console."""
    r = {0: {}, 1: {}}
    for o, n, t, q, _c, vt in titems(p):
        if t in (1, 2) and q in r:
            r[q][n] = lire_objet(p, o, vt)
    return r


def argent(p):
    return p.r32(enligne.moi(p) + 0xC20)                      # TObjPlayer.meseta : la fiche, elle, ne suit qu'à la sauvegarde


def arriver(p, etage, replacer=False):
    """enligne.aller, avec l'étage du joueur écrit dès le départ, comme le font les téléporteurs : le jeu s'en sert pour reposer les objets.
    replacer : appelle ensuite la fonction du jeu qui les repose, avec le bon étage (essai de la correction)."""
    enligne.apparu(p)                                       # avant l'écriture : ailleurs, le jeu n'afficherait jamais le joueur
    p.w32(enligne.moi(p) + ETAGE_J, etage)
    enligne.aller(p, etage)
    if replacer:
        L.appeler(p, REPLACER, etage)
        p.images(10)


def serveur(a):
    l = next(x for x in http(a, "lobbies") if x.get("IsGame") or "FloorItems" in x)
    s = {(x["LocationFloor"], x["ItemID"]): (du_serveur(x["Data"]), round(x["LocationX"], 1), round(x["LocationZ"], 1)) for x in l["FloorItems"]}
    b = {}
    for c in http(a, "clients"):
        if "InventoryItems" in c:
            b[c.get("LobbyClientID", len(b))] = ({x["ItemID"]: du_serveur(x["Data"]) for x in c["InventoryItems"]}, c["Meseta"])
    return s, b


def differences(x, y, noms):
    d = [(noms[0] + " seul", k, x[k]) for k in sorted(x.keys() - y.keys())] + [(noms[1] + " seul", k, y[k]) for k in sorted(y.keys() - x.keys())]
    return d + [("diffère", k, x[k], y[k]) for k in sorted(x.keys() & y.keys()) if not pareil(x[k], y[k])]


def pareil(u, v):
    """Même contenu, et même place à une unité près pour un objet au sol (u, v : (contenu, x, z) ou contenu seul)."""
    if isinstance(u[0], tuple):
        return u[0] == v[0] and abs(u[1] - v[1]) <= 1 and abs(u[2] - v[2]) <= 1
    return u == v


class Banc:
    def __init__(self, a, b, t):
        self.a, self.b, self.t, self.r, self.a_deux = a, b, t, [], False

    def deux(self, f, *x):
        return list(self.t.map(lambda p: f(p, *x), (self.a, self.b)))

    def comparer(self):
        a, b = self.a, self.b
        ps = (a, b) if self.a_deux else (a,)
        vus = dict(zip("AB", self.t.map(lambda p: (p.r32(enligne.ETAGE), sol(p), titems(p)), ps)))
        s, bs = serveur(a)
        f = {}
        for q, (etage, tab, it) in vus.items():
            d = differences(tab, s, (q, "serveur"))
            if d:
                f[f"sol {q}/serveur"] = d
            ici = {n for e, n in tab if e == etage}
            au_sol = {n for _o, n, t, _p, _c, _v in it if t == 0}
            if au_sol ^ ici:
                f[f"fantômes {q}"] = dict(objet_sans_entree=[hex(n) for n in au_sol - ici], entree_sans_objet=[hex(n) for n in ici - au_sol])
        if self.a_deux and (d := differences(vus["A"][1], vus["B"][1], "AB")):
            f["sol A/B"] = d
        return f, s, bs, vus

    def accord(self, quoi, avec_sacs=False, essais=12):
        for k in range(essais):
            f, s, bs, vus = self.comparer()
            if not f:
                break
            self.a.images(20)
        if avec_sacs:
            ps = (self.a, self.b) if self.a_deux else (self.a,)
            vu = list(self.t.map(sacs, ps))
            for place in range(len(ps)):
                for q, v in zip("AB", vu):
                    d = differences(v[place], bs[place][0], (q, "serveur"))
                    if d:
                        f[f"sac {'AB'[place]} vu par {q}/serveur"] = d
                m = argent(ps[place]), bs[place][1]
                if m[0] != m[1]:
                    f[f"mésètas de {'AB'[place]}, console et serveur"] = m
        n = collections.Counter(e for e, _n in s)
        self.r.append(dict(quoi=quoi, attente=20 * k, sol=dict(sorted(n.items())), etages=[v[0] for v in vus.values()],
                           sacs=[len(bs[i][0]) for i in sorted(bs)], ecarts=f))
        print("FAUTE" if f else "OK   ", {k: v for k, v in self.r[-1].items() if k != "ecarts" or v}, flush=True)
        return s


def casser(p, n, faites):
    """Casse jusqu'à n caisses en frappant devant ; rend leur nombre."""
    a, j, fait = 1 << BOUTONS["A"], enligne.moi(p), 0
    for o in taches(p, "Container"):
        if fait == n or p.p.poll() is not None:
            break
        x, y, z = struct.unpack("<3f", p.lire(o + D.POS, 12))
        cle = p.r32(enligne.ETAGE), round(x), round(z)
        if cle in faites or not -1e5 < x < 1e5:
            continue
        faites.add(cle)
        salle = struct.unpack("<H", p.lire(o + D.SALLE, 2))[0]
        if not D.aller_sur(p, x, y + 1, z + 12, 20):
            continue
        k = p.lua(f"""local m = flycast.memory
          local function w32f(a, x) m.write32(a, string.unpack('<I4', string.pack('<f', x))) end
          return function(k)
            local la = m.read32({o + D.POS}) == {p.r32(o + D.POS)} and m.read32({o}) ~= 0 and m.read16({o + 4}) & 1 == 0
            if not la or k >= 260 then flycast.input.releaseButtons(1, {a}); return true, la and "0" or "1" end
            m.write16({j + D.PV}, m.read16({j + 0x198}))
            m.write16({j + D.SALLE_J}, {salle}) m.write16({j + D.SALLE}, {salle})
            w32f({j + D.POS}, {x}) w32f({j + D.POS + 8}, {z + 12}) w32f({j + D.AVANT}, {x}) w32f({j + D.AVANT + 8}, {z + 12})
            m.write32({j + D.ANGLE}, 0x8000)
            if k % 24 == 0 then flycast.input.pressButtons(1, {a}) elseif k % 24 == 6 then flycast.input.releaseButtons(1, {a}) end
            return false end""", 60)
        fait += int(k)
        D.tenir(p, 40)
    return fait


def au_sol(p):
    """Objets au sol de l'étage : [(adresse, numéro, code)]."""
    return [(o, n, c) for o, n, t, _q, c, _v in titems(p) if t == 0]


def prendre(p, numero, essais=10):
    """Se place sur l'objet et appuie sur A ; vrai s'il a quitté le sol. Faux s'il n'y a jamais été, vu de cette console."""
    for k in range(essais):
        q = [o for o, n, _c in au_sol(p) if n == numero]
        if not q:
            return k > 0
        x, y, z = struct.unpack("<3f", p.lire(q[0] + D.POS, 12))
        D.aller_sur(p, x + k % 3, y, z, 25)
        D.pas(p)                                           # le serveur refuse un ramassage à plus de 30 unités de la place qu'il connaît
        D.aller_sur(p, x + k % 3, y, z, 10)
        p.bouton("A", apres=60)
    reste = [(o, c) for o, n, c in au_sol(p) if n == numero]
    if reste:                                              # de quoi comprendre un ramassage manqué
        o, code = reste[0]
        j = enligne.moi(p)
        pos = lambda q: [round(v, 1) for v in struct.unpack("<3f", p.lire(q + D.POS, 12))]
        print(f"      pas pris : {code} {numero:#x} en {pos(o)}, joueur en {pos(j)}, PV {struct.unpack('<h', p.lire(j + D.PV, 2))[0]},",
              f"phase {p.r32(j + 0x348) & 0xFFFF:x}, sac {sum(q == p.r32(enligne.EMPLACEMENT) and e in (1, 2) for _o, _n, e, q, _c, _v in titems(p))},",
              "autres objets", [(c, pos(q)) for q, n, c in au_sol(p) if n != numero and sum((u - v) ** 2 for u, v in zip(pos(q), pos(o))) < 2500], flush=True)
        p.photo(f"pas-pris-{numero:x}")
    return not reste


def poser(p, code):
    """Pose au sol le premier objet de ce code tenu par le joueur local ; rend son numéro (une pile séparée en prend un neuf)."""
    moi = p.r32(enligne.EMPLACEMENT)
    x = next((n for _o, n, t, q, c, _v in titems(p) if q == moi and t in (1, 2) and c == code), None)
    if x is None:
        raise Panne(f"{code} pas dans le sac")
    avant = {n for _o, n, _c in au_sol(p)}
    L.appeler(p, POSER, enligne.moi(p), x, 1)
    for _ in range(20):
        p.images(20)
        neufs = [n for _o, n, c in au_sol(p) if n not in avant and c == code]
        if neufs:
            return neufs[0]
    j = enligne.moi(p)
    raise Panne(f"{code} pas posé ; joueur {struct.unpack('<3f', p.lire(j + D.POS, 12))}, drapeaux {p.r32(j + 0x34):x} {p.r32(j + 0x350):x}, phase {p.r32(j + 0x574):x}, file {p.lire(p.r32(j + 0xBC8), 0x80).hex()}")


def forcer_rares(p):
    """Tables du chef : chaque monstre et chaque caisse a sa chance au plus (0xFF), et chaque monstre lâche quelque chose."""
    rt, pt = p.r32(RT), p.r32(PT)
    m, nb, c = p.r32(rt), p.r32(rt + 4), p.r32(rt + 0xC)
    for base, n in ((m, 51), (c, nb)):
        b = bytearray(p.lire(base & ~3, 4 * n + 4))
        for k in range(n):
            i = (base & 3) + 4 * k
            if any(b[i + 1:i + 4]):
                b[i] = 0xFF
        L.ecrire(p, base & ~3, b[:(len(b) + 3) & ~3])
    t = p.r32(pt + 0x1C)
    b = bytearray(p.lire(t & ~3, 0x3C))
    b[t & 3:(t & 3) + 0x34] = bytes([100]) * 0x34
    L.ecrire(p, t & ~3, b)


def recolte(k, ps, etage, points, monstres):
    """Fait tomber du butin : chaque console tue, puis casse des caisses, jusqu'au nombre de monstres voulu."""
    morts = lambda: sum(1 for e in D.releve(ps[0])["ennemis"] if e["drapeaux"] & D.MORT)
    m0, caisses = morts(), 0
    while morts() - m0 < monstres and points:
        x, y, z = points.pop(0)
        for p in ps:
            D.aller_sur(p, x, y, z, 30)
        T.vider_ici(ps, k.t, 12)
    caisses = sum(k.t.map(lambda q: casser(q, 3, k.caisses), ps[:1])) + (sum(k.t.map(lambda q: casser(q, 3, k.caisses), ps[1:])) if len(ps) > 1 else 0)
    for p in ps:
        p.images(60)
    return morts() - m0, caisses


def ramassages(k, etage, r):
    """A puis B ramassent chacun trois objets ; puis les deux visent le même."""
    a, b = k.a, k.b
    ici = lambda: [n for (e, n) in sorted(sol(a)) if e == etage]
    pris = dict(A=0, B=0)
    for p, q in ((a, "A"), (b, "B")):
        for n in ici()[:3]:
            pris[q] += prendre(p, n, 5)
        k.accord(f"étage {etage}, {q} a ramassé", avec_sacs=True)
    course = None
    if ici():
        n = ici()[0]
        q = [o for o, m, _c in au_sol(a) if m == n]
        if q:
            x, y, z = struct.unpack("<3f", a.lire(q[0] + D.POS, 12))
            for p in (a, b):
                D.aller_sur(p, x, y, z, 20)
                D.pas(p)
                D.aller_sur(p, x, y, z, 10)
            for _ in range(6):
                list(k.t.map(lambda p: p.bouton("A", apres=40), (a, b)))
                if n not in ici():
                    break
            course = n not in ici()
            k.accord(f"étage {etage}, les deux sur le même objet", avec_sacs=True)
    r["ramasses"] = dict(pris, course=course)


def echanges(k, etage, r):
    """Chacun pose une arme et une pile entamée ; l'autre les prend."""
    r["poses"] = []
    for p, q, u in ((k.a, "A", k.b), (k.b, "B", k.a)):
        x, y, z = struct.unpack("<3f", p.lire(enligne.moi(p) + D.POS, 12))
        for code in ("000200", "030000"):
            if not any(c == code and etat in (1, 2) and q_ == p.r32(enligne.EMPLACEMENT) for _o, _n, etat, q_, c, _v in titems(p)):
                continue                                   # déjà donné à l'autre à un étage précédent
            n = poser(p, code)
            k.accord(f"étage {etage}, {q} a posé {code}")
            ok = prendre(u, n)
            r["poses"].append((q, code, hex(n), ok))
        k.accord(f"étage {etage}, posé par {q}, pris par l'autre", avec_sacs=True)


def preparer(p, objets_sac, atp):
    p.images(60)
    p.accelerer()
    enligne.menu_mode(p)
    p.accelerer(False)
    p.lua(f"flycast.memory.write16({D.VERSION}, {D.MOV2A})")
    f = C.fiche(p)
    C.classe(f, "HUcast")
    C.niveau_exp(p, f, 200)
    C.niveau(f, 200, atp=atp, ata=1900, hp=1500, dfp=500)
    C.meseta(f, 5000)
    C.objets(f, objets_sac)
    C.poser_fiche(p, f)
    enligne.connexion(p, aide=True)
    piege.poser(p)


def sac_de_depart():
    """Sabre porté ; assez d'armes différentes et de Monomates pour les échanges."""
    return [(D.objet("000100"), b"", True)] + [D.objet("000200", 0, "0105020a0000") for _ in range(3)] + [D.objet("030000", 3)]


def journal_octets(p, debut):
    """Les octets des paquets écrits au journal du serveur depuis la position debut."""
    with open(p.d / "serveur/newserv.log", "rb") as f:
        f.seek(debut)
        t = f.read().decode("latin-1")
    return bytes(int(h, 16) for l in re.findall(r"^[0-9A-F]{4,8} \| ((?:[0-9A-F]{2} )+)", t, re.M) for h in l.split())


def ordre_joueurs(p, texte, attendu, tous=False):
    """Une commande de discussion au nom des joueurs, un par un, jusqu'à la réponse attendue du serveur (tous : chacun son tour).

    « cc … » seul est refusé dès que deux joueurs sont connectés (« multiple clients on game server »), sans autre signe : c'est arrivé aux
    phases 438 et 445 (doc 579). Ici, l'absence de réponse arrête l'essai. Rend les noms qui ont répondu."""
    log, ok = p.d / "serveur/newserv.log", []
    for nom in dict.fromkeys(re.findall(r"\[(C-[0-9A-F]+)\] Created", log.read_text(errors="replace"))):
        debut = log.stat().st_size
        p.ordre(f"on {nom} cc {texte}", 40)
        if attendu.encode() in journal_octets(p, debut):
            ok.append(nom)
            if not tous:
                break
    if not ok:
        raise Panne(f"le serveur n'a pas confirmé « {texte} »")
    print("SERVEUR", texte, "confirmé pour", ok, flush=True)
    return ok


MODES = {"shared": "server shared", "duplicate": "server duplicate"}


def mode_serveur(p, mode, rares=False):
    ordre_joueurs(p, f"$dropmode {mode}", MODES[mode])
    if rares:
        ordre_joueurs(p, "$allrare", "All-rares enabled", tous=True)


def jouer(o):
    c, r, etages = o.coeurs.split(","), {"etages": {}}, [int(x) for x in o.etages.split(",")]
    with Partie(o.gdi, o.nom + "-a", None, c[0], serveur=True) as a, Partie(o.gdi, o.nom + "-b", None, c[1], chez=a, console=2) as b, \
            ThreadPoolExecutor(2) as t:
        k = Banc(a, b, t)
        k.caisses = set()
        try:
            k.deux(preparer, sac_de_depart(), o.atp)
            creer_ep2(a)
            L.installer(a)
            if o.mode == "shared":
                mode_serveur(a, "shared", o.rares)
            for i, e in enumerate(etages):
                re = r["etages"][e] = {}
                arriver(a, e, o.replacer)
                T.sans_mort_subite(a)
                if o.rares and o.mode == "client":
                    forcer_rares(a)
                points = T.arrets(a)
                re["seul"] = recolte(k, (a,), e, points, 4)
                k.accord(f"étage {e}, A seul")
                if i == 0:
                    a.photo("avant-b")
                    multi.rejoindre(b)
                    L.installer(b)
                    k.a_deux = True
                    k.accord("B vient de rejoindre", avec_sacs=True)
                arriver(b, e, o.replacer)
                T.sans_mort_subite(b)
                k.accord(f"étage {e}, B arrive sur l'étage")
                re["ensemble"] = recolte(k, (a, b), e, points, 8)
                k.accord(f"étage {e}, à deux")
                k.deux(lambda p: p.photo(f"etage{e}"))
                ramassages(k, e, re)
                echanges(k, e, re)
                arriver(b, 0)
                re["sans_b"] = recolte(k, (a,), e, points, 4)
                k.accord(f"étage {e}, B en ville")
                arriver(b, e, o.replacer)
                k.accord(f"étage {e}, B revenu", avec_sacs=True)
            r["mode"] = o.mode
        except Exception as x:  # noqa: BLE001 — l'état des deux consoles est utile
            r["panne"] = repr(x)
            print("PANNE", repr(x), flush=True)
            traceback.print_exc()
            for p in (a, b):
                if p.p.poll() is None and p.x.poll() is None:
                    p.photo("panne")
        r["pas"] = k.r
        r["serveur"] = journal(a, r"Error (processing|in client)|Ignored error|not updated|does not match|too far away|not visible|disconnect")[:60]
        r["crees"] = [x.split("] ", 1)[-1] for x in journal(a, r"created floor item|created item|split stack|dropped item|picked up")][:400]
        loin, r["serveur"] = [x for x in r["serveur"] if "too far away" in x], [x for x in r["serveur"] if "too far away" not in x]
        r["trop_loin"] = len(loin)                         # le banc déplace A d'un coup : ramassage refusé, l'objet reste au sol pour tous
        print(*r["serveur"], sep="\n")
        (a.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str))
    ko = [x["quoi"] for x in k.r if x["ecarts"]]
    print("RÉUSSI" if "panne" not in r and not ko and not r["serveur"] else "RATÉ", len(k.r), "comparaisons, fautes :", ko, len(r["serveur"]), "lignes du serveur")
    for e, x in r["etages"].items():
        print("  étage", e, x)
    return "panne" in r or bool(ko)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--etages", default="1")
    ap.add_argument("--mode", choices=("client", "shared"), default="client")
    ap.add_argument("--rares", action="store_true")
    ap.add_argument("--replacer", action="store_true", help="repose les objets au sol à chaque arrivée, par la fonction du jeu (image sans la correction)")
    ap.add_argument("--atp", type=int, default=6000)
    ap.add_argument("--coeurs", default="0-1,2-3")
    return jouer(ap.parse_args())


if __name__ == "__main__":
    sys.exit(main())
