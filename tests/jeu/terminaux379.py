#!/usr/bin/env python3
"""Phase 379 (docs/dc/585-terminaux-complets.md) : les terminaux du GC dans les quêtes du Labo, une console en ligne.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/terminaux379.py IMAGE.gdi NOM --quete 421 [--coeur 7] [--sans-deconnexion]

La quête est donnée par « $quest 9000+N ». Dans chaque étage désigné qui a des terminaux, pour chaque étiquette visée :
1. capsule à interrupteur : utilisée d'abord interrupteur non mis, rien ne doit s'ouvrir ;
2. interrupteur mis (en mémoire), le joueur est tenu devant, A : le fil du terminal doit vivre, ses textes passent à A, le choix 0
   (« Cancel ») est pris à chaque menu ; le fil doit finir et le joueur remarcher ;
3. seconde visite : dans un menu, dernier choix (« Disconnect VR link » au Temple et au Vaisseau), confirmé par « Disconnect » : le
   joueur doit être au Labo (étage 0), la quête en cours ; il revient à l'étage, dont les monstres vaincus et les registres nommés par
   la quête n'ont pas bougé, et le terminal répond encore."""
import argparse
import contextlib
import json
import math
import pathlib
import struct
import sys
import traceback

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import quatre370 as Q  # noqa: E402
import temple359 as T  # noqa: E402
import terminal377 as T7  # noqa: E402
import tour416  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from quete390 import EN_QUETE  # noqa: E402
from version import journal  # noqa: E402

FIL, MENU, PC = 0xE4, 0x30, 0x40                           # TObjMesBase : fil ; TQuestThread : menu ouvert, compteur
QUEST_FLAGS = 0x8C4EC1E0
ZONE = range(0x191, 0x1D7)
ARENES = (12, 13, 14, 16)
COUPURE = (1, 2, 3, 4, 14, 16)                            # Temple, Vaisseau et leurs arènes : « Disconnect VR link » (Jungle, Fonds marins : non)
ERREURS = r"Error (processing|in client)|Ignored error|FAILED"


def bon(a):
    return 0x8C010000 <= a < 0x8D000000


def fiches(p, etage):
    no = struct.unpack("<18i", p.lire(D.OBJETS, 72))
    f = p.lire(p.r32(D.FICHES_O) + 68 * sum(no[:etage]), 68 * no[etage])
    return sum(no[:etage]), [(struct.unpack_from("<H", f, 68 * k)[0], struct.unpack_from("<i", f, 68 * k + 0x34)[0]) for k in range(no[etage])]


def terminaux(p, etage):
    """{étiquette: [objets vivants]} des terminaux non muets."""
    base, f = fiches(p, etage)
    ids = {0x4000 + base + k: lab for k, (genre, lab) in enumerate(f) if genre == T7.TERMINAL and lab > 0}
    out = {}
    for o in tour416.taches(p, "Computer"):
        lab = ids.get(struct.unpack("<H", p.lire(o + D.ID, 2))[0])
        if lab:
            out.setdefault(lab, []).append(o)
    return out, sorted(set(ids.values()))


def fil(p, o):
    a = p.r32(o + FIL)
    return a if bon(a) else 0


def code(p, lab):
    """Interrupteur demandé par l'entrée d'une étiquette (leti, read_switch), ou None."""
    f = p.r32(0x8C4EC020)                                  # quest_data : base du code +0x28, étiquettes +0x2C
    base, table = p.r32(f + 0x28), p.r32(f + 0x2C)
    if not bon(base) or not bon(table):
        return None
    b = p.lire(base + p.r32(table + 4 * lab), 8)
    return struct.unpack_from("<I", b, 2)[0] if b[0] == 0x09 and b[6:8] == b"\xF8\x2D" else None


def mettre(p, etage, n):
    p.lua(f"local m = flycast.memory; local a = {D.INTERRUPTEURS + 32 * etage + (n >> 3)}; m.write8(a, m.read8(a) | {0x80 >> (n & 7)})")


def drapeaux(p):
    out = []
    for d in range(4):
        b = p.lire(QUEST_FLAGS + 0x80 * d, 0x80)
        out += [(d, i) for i in ZONE if b[i >> 3] >> (7 - (i & 7)) & 1]
    return out


def debout(p, lab, objet):
    """Une place où le jeu laisse le joueur debout près du terminal, à la même hauteur ; tourné vers lui, puis A, sans être tenu."""
    x, y, z = struct.unpack("<3f", p.lire(objet() + D.POS, 12))
    face = (p.r32(objet() + D.ANGLE) & 0xFFFF) * math.pi / 0x8000
    for d in (12, 16, 9):
        for k in (0, 1, -1, 2, -2, 3, -3, 4):
            t = face + k * math.pi / 4
            D.aller_sur(p, x + d * math.sin(t), y + 2, z + d * math.cos(t), 20)
            o, j = objet(), enligne.moi(p)
            if not o:
                continue
            p.lua(f"flycast.memory.write16({j + D.SALLE_J}, flycast.memory.read16({o + D.SALLE})) return function(k) return k >= 30 end")
            a, b, c = struct.unpack("<3f", p.lire(j + D.POS, 12))
            if math.dist((a, c), (x, z)) < 20 and abs(b - y) < 8:
                p.w32(j + D.ANGLE, round(math.atan2(x - a, z - c) * 0x8000 / math.pi) & 0xFFFF)
                p.images(20)
                p.bouton("A", apres=10)
                return round(math.dist((a, b, c), (x, y, z)), 1)
    return None


def marche(p):
    """Le joueur remarche : sur place, sinon depuis le point d'arrivée de l'étage (posé dans un mur, il ne bouge pas)."""
    v = T7.libre(p)
    b = p.__dict__.get("arrivees", {}).get(p.r32(enligne.ETAGE))
    if v < 5 and b:
        D.aller_sur(p, *b, 60)
        v = T7.libre(p)
    return v


def utiliser(p, lab, nom, choix):
    """Tenu devant, A, puis les textes ; choix(rang du menu) = appuis sur BAS. Rend (menus vus, étage à la fin, images)."""
    p.lua(f"return function(k) flycast.memory.write16({enligne.moi(p) + D.PV}, 1500) return k >= 2 end")
    e = p.r32(enligne.ETAGE)
    objet = lambda: terminaux(p, e)[0].get(lab, [0])[0]    # relu : le jeu recrée l'objet quand le joueur change de salle
    place = debout(p, lab, objet)
    if place is None:
        print("   ", nom, ": aucune place debout autour du terminal", flush=True)
    o = objet()
    vu, menus = False, 0
    for k in range(90):
        if p.r32(enligne.ETAGE) != e:
            return True, menus
        o = o if vu else objet() or o
        f = fil(p, o)
        if not f:
            if vu or k > 24:                               # deux secondes : la première fenêtre tarde
                return vu, menus
            p.images(5)
            continue
        vu = True
        m = p.r32(f + MENU)
        if bon(m):
            p.images(30)
            p.photo(f"{nom}-menu{menus}")
            for _ in range(choix(menus)):
                p.bouton("DOWN", apres=12)
            if choix(menus):
                p.photo(f"{nom}-choix{menus}")
            menus += 1
            p.bouton("A", apres=30)
            continue
        if k in (1, 3):
            p.photo(f"{nom}-texte{k}")
        p.bouton("A", apres=35)
    raise Panne(f"{nom} : le fil du terminal ne finit pas (compteur {p.r32(fil(p, o) + PC):#x})")


def etat(p, etage):
    v = D.releve(p)
    return dict(restants=T.restants(v, etage), registres=T7.registres(p))


def boss_vaincu(p, e):
    """Arène : son terminal et sa sortie (salle 1) n'existent qu'après le combat. Le boss est marqué vaincu avant l'arrivée."""
    n = struct.unpack("<18i", p.lire(D.FICHES, 72))
    a = p.r32(D.ENNEMIS) + 72 * sum(n[:e])
    p.lua("local m = flycast.memory " + " ".join(f"m.write16({a + 72 * i + 2}, m.read16({a + 72 * i + 2}) | 8)" for i in range(n[e])))


def etage(p, e, o, r):
    if e in ARENES:
        boss_vaincu(p, e)
    enligne.aller(p, e)
    T.sans_mort_subite(p)
    for _ in range(40):
        if T7.libre(p) >= 5:
            break
        p.bouton("A", apres=60)
    vivants, voulus = terminaux(p, e)
    print("étage", e, "étiquettes", voulus, "objets", {k: len(v) for k, v in vivants.items()}, "drapeaux", drapeaux(p), flush=True)
    if set(voulus) != set(vivants):
        r["rates"] = r.get("rates", []) + [f"{e}:{x} absent" for x in sorted(set(voulus) - set(vivants))]
        print("ABSENTS", r["rates"], flush=True)
    for lab in sorted(vivants):
        objets, nom, s = vivants[lab], f"e{e}-{lab}", code(p, lab)
        x = r["terminaux"].setdefault(f"{e}:{lab}", dict(interrupteur=s, objets=len(objets)))
        if s is not None:
            x["ferme"], _m = utiliser(p, lab, nom + "-ferme", lambda _k: 0)
            x["ferme"] = [x["ferme"], marche(p)]
            mettre(p, e, s)
        vu, menus = utiliser(p, lab, nom, lambda _k: 0)
        x.update(vu=vu, menus=menus, libre=marche(p), drapeaux=drapeaux(p))
        print("  ", lab, x, flush=True)
        if not vu or x["libre"] < 5:
            r["rates"] = r.get("rates", []) + [f"{e}:{lab}"]
            p.photo(f"{nom}-rate")
            continue
        if o.deconnexion and e in COUPURE and s is None and "deconnexion" not in r:
            avant = etat(p, e)
            vu, m = utiliser(p, lab, nom + "-coupe", lambda k: 3 if k == 0 else 1)
            enligne.attendre(p, lambda: p.r32(enligne.ETAGE) == 0 and enligne.moi(p), "retour au Labo", 30)
            for _ in range(20):                            # effet de téléportation, puis l'arrivée
                p.images(120)
                if T7.libre(p) >= 5:
                    break
            p.photo("labo")
            labo = dict(quete=p.r32(EN_QUETE), libre=T7.libre(p), registres=T7.registres(p))
            enligne.aller(p, e)
            T.sans_mort_subite(p)
            apres = etat(p, e)
            encore = utiliser(p, lab, nom + "-retour", lambda _k: 0)
            stable = all(avant["registres"][n] == apres["registres"][n] for n in ("r230", "r231", "reussi", "echoue"))
            r["deconnexion"] = dict(menus=m, avant=avant, labo=labo, apres=apres, encore=encore, libre=T7.libre(p),
                                    ok=bool(labo["quete"]) and labo["libre"] >= 5 and avant["restants"] == apres["restants"] and stable and encore[0])
            print("   DÉCONNEXION", r["deconnexion"], flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--quete", type=int, required=True)
    ap.add_argument("--etages", type=lambda x: [int(i) for i in x.split(",")])
    ap.add_argument("--coeur", default="7")
    ap.add_argument("--sans-deconnexion", dest="deconnexion", action="store_false")
    o = ap.parse_args()
    r = dict(quete=o.quete, terminaux={})
    with contextlib.ExitStack() as pile:
        p = pile.enter_context(Partie(o.gdi, o.nom, None, o.coeur, serveur=True, console=1))
        try:
            Q.preparer(p, "HUcast", 3000)
            creer_ep2(p)
            p.ordre(f"cc $quest {9000 + o.quete}")
            enligne.attendre(p, lambda: p.r32(EN_QUETE) and enligne.moi(p), "quête")
            p.images(500)
            tour416.avancer(p, 14, "intro", une_sur=14)
            for e in o.etages or [e for e in range(1, 18) if any(g == T7.TERMINAL and lab > 0 for g, lab in fiches(p, e)[1])]:
                etage(p, e, o, r)
        except Exception as x:  # noqa: BLE001
            r["panne"] = repr(x)
            print("PANNE", repr(x), traceback.format_exc()[-900:], flush=True)
            if p.p.poll() is None:
                with contextlib.suppress(Exception):
                    p.photo("panne")
        r["serveur"] = journal(p, ERREURS)
        (p.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    ok = "panne" not in r and not r.get("rates") and not r["serveur"] and r["terminaux"] and r.get("deconnexion", {"ok": True})["ok"]
    print("RÉUSSI" if ok else "RATÉ", o.quete, len(r["terminaux"]), "terminaux", "déconnexion" if "deconnexion" in r else "", r.get("rates", ""))
    return not ok


if __name__ == "__main__":
    sys.exit(main())
