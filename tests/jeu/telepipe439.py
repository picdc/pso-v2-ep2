"""Phase 439 (docs/dc/571) : le Telepipe ouvert par un vrai geste du joueur, en épisode 2, aller en ville et retour.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/telepipe439.py IMAGE.gdi NOM --moyen ryuker|objet [--seul] [--ep1] [--quete NOM] [--etages 1,7]

Le bouton X lance l'action rangée dans la palette : Ryuker (technique 14, une FOnewm) ou un Telepipe pris dans le sac (pile de 3).
A paie donc ses PT ou un objet. Puis, comme telepipe364 : A et B vont en ville par lui, B revient, puis A, et il se ferme.
--seul : hors ligne, une console. --quete : hors ligne, le nom du menu (event201, vr494…) ; en ligne, 223 ou 224 (guichet du Labo)."""
import argparse
import json
import pathlib
import struct
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import appel_local as L  # noqa: E402
import banc_gc_dc as G  # noqa: E402
import butin438 as B  # noqa: E402
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import piege  # noqa: E402
import quete341  # noqa: E402
import quete390  # noqa: E402
import telepipe364 as T  # noqa: E402
import tour416  # noqa: E402
import tours348  # noqa: E402
import visite  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from version import journal  # noqa: E402

PALETTE_X, PT = 0x4CC, 0x332                               # palette d'actions, bouton X (type, numéro) ; points de technique
ACTION = dict(ryuker=(3, 14), objet=(4, 11))                # technique ; objet de soin ou de voyage
TOUCHES = "A,A,UP,A,A,A,A"                                 # guichet du Labo : catégorie de la Tour, quête, départ
C = B.C


def sac(moyen):
    return [(B.D.objet("000100"), b"", moyen == "objet")] + ([B.D.objet("030700", 3)] if moyen == "objet" else [])


def fiche(p, moyen):
    f = C.fiche(p)
    C.classe(f, "FOnewm" if moyen == "ryuker" else "HUcast")
    C.niveau_exp(p, f, 200)
    C.niveau(f, 200, atp=1300, ata=1900, hp=1500, dfp=500, mst=900)
    if moyen == "ryuker":
        C.techniques(f, {14: 1})
    C.objets(f, sac(moyen))
    C.poser_fiche(p, f)


def quantite(p, o, vt):
    L.ecrire(p, L.TAMPON, bytes(20))
    L.appeler(p, p.r32(vt + B.LIRE), o, L.TAMPON)
    return p.lire(L.TAMPON, 20)[5]


def cout(p, moyen):
    """Ce que le geste doit coûter : PT, ou Telepipes du sac."""
    if moyen == "ryuker":
        return struct.unpack("<h", p.lire(enligne.moi(p) + PT, 2))[0]
    return sum(quantite(p, o, vt) for o, _n, e, q, c, vt in B.titems(p) if c == "030700" and e in (1, 2) and q == p.r32(enligne.EMPLACEMENT))


def ouvrir(p, moyen, quete=False):
    j = enligne.moi(p)
    t, n = ACTION[moyen]
    G.dc_ecrire(p, j + PALETTE_X, bytes([t, n]))
    p.images(30)
    avant = cout(p, moyen)
    depart = T.pos(p, j)
    for k in range(9 if quete else 6):
        if quete and k:                                    # un texte ouvert bloque la palette ; la capsule qui parle est au point d'arrivée : s'en écarter
            dx, dz = ((40, 0), (-40, 0), (0, 40), (0, -40))[(k - 1) % 4]
            D.aller_sur(p, depart[0] + dx, depart[1] + 1, depart[2] + dz, 30)
            for _ in range(4):
                p.bouton("A", apres=45)
            p.photo(f"ecart-{k}")
        p.bouton("X", tenu=6, apres=120)
        if T.garde(p):
            break
    T.attendre(p, lambda: T.garde(p), "ouverture du Telepipe", 6)
    p.images(60)
    return avant, cout(p, moyen)


def essai(o, a, b, e):
    r = dict(etage=e, pas=[])
    deux = [p for p in (a, b) if p]

    def noter(quoi):
        r["pas"].append((quoi, [p.r32(enligne.ETAGE) for p in deux], [T.garde(p) for p in deux]))
        print("   ", r["pas"][-1], flush=True)
    for p in deux:
        B.arriver(p, e)
        if o.quete:                                        # un texte de la quête peut attendre à l'arrivée : les actions sont bloquées
            p.images(300)
    r["cout"] = ouvrir(a, o.moyen, o.quete)
    lieu = struct.unpack("<3f", a.lire(enligne.moi(a) + T.ETAT_PIPE + 8, 12))
    noter("ouvert")
    a.photo(f"pipe-{e}")
    for p in deux:
        T.prendre(p, lambda: lieu, 0, "vers la ville")
    noter("en ville")
    for p in reversed(deux):                               # A en dernier : son retour ferme le Telepipe
        T.prendre(p, lambda: T.appareil(p), e, "retour")
        r.setdefault("ecarts", []).append(round(sum((x - y) ** 2 for x, y in zip(T.pos(p, enligne.moi(p))[::2], lieu[::2])) ** 0.5))
    for p in deux:
        p.images(120)
    noter("de retour")
    n = len(deux)
    attendu = [([e] * n, [e] * n), ([0] * n, [e] * n), ([e] * n, [0] * n)]
    r["ok"] = [x[1:] for x in r["pas"]] == attendu and max(r["ecarts"]) < 40 and r["cout"][1] < r["cout"][0]
    print("OK   " if r["ok"] else "FAUTE", "étage", e, "écarts", r["ecarts"], "coût", r["cout"], flush=True)
    return r


def en_ligne(o, a, b, t):
    def salon(p):
        p.images(60)
        p.accelerer()
        enligne.menu_mode(p)
        p.accelerer(False)
        p.lua(f"flycast.memory.write16({B.D.VERSION}, {B.D.MOV2A})")
        fiche(p, o.moyen)
        enligne.connexion(p, aide=True)
        piege.poser(p)
    list(t.map(salon, (a, b)))
    (enligne.creer_partie if o.ep1 else creer_ep2)(a)
    multi.rejoindre(b)
    if o.quete:
        tours348.au_guichet(a, b)                          # le guichet attend que toute l'équipe soit devant
        tour416.guichet(a, ["A", "A"])
        a.images(200)
        for k, x in enumerate(TOUCHES.split(",")):
            a.photo(f"q{k}")
            a.bouton(x, apres=90 if x in "AB" else 20)
        for p in (a, b):
            enligne.attendre(p, lambda: p.r32(quete390.EN_QUETE) and enligne.moi(p), "départ de la quête")
            p.images(400)
        for p in (a, b):
            tour416.avancer(p, 14, "intro", une_sur=6)


def hors_ligne(o, a):
    a.images(60)
    a.accelerer()
    visite.demarrer(a) if o.ep1 else G.dc_menu_ep2(a, visite)
    fiche(a, o.moyen)
    piege.poser(a)
    G.dc_aller(a, visite, 0, (0, 0))
    a.images(120)
    if o.quete:
        for nom, v in quete341.menu(o.gdi):                # une quête du Labo attend la fin de la précédente : la rendre visible
            if nom == o.quete and v >= 0:
                quete341.pose(a, v)
        quete390.prendre(a, o.gdi, o.quete, a.photo)
        quete341.dialogues(a, 120)                         # la quête bloque les actions tant que son texte d'ouverture n'est pas lu


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--moyen", choices=sorted(ACTION), required=True)
    ap.add_argument("--ep1", action="store_true")
    ap.add_argument("--seul", action="store_true")
    ap.add_argument("--quete")
    ap.add_argument("--etages", default="1,7")
    ap.add_argument("--coeurs", default="0-1,2-3")
    o = ap.parse_args()
    c, r, panne, serveur = o.coeurs.split(","), [], None, []
    with Partie(o.gdi, o.nom + "-a", None, c[0], serveur=not o.seul) as a, \
            (nullcontext() if o.seul else Partie(o.gdi, o.nom + "-b", None, c[-1], chez=a, console=2)) as b, ThreadPoolExecutor(2) as t:
        try:
            hors_ligne(o, a) if o.seul else en_ligne(o, a, b, t)
            if o.quete and not a.r32(quete390.EN_QUETE):
                raise Panne("pas en quête")
            a.photo("depart")
            L.installer(a)
            for e in o.etages.split(","):
                r.append(essai(o, a, b, int(e)))
            if o.quete:
                r[-1]["ok"] &= bool(a.r32(quete390.EN_QUETE))
        except Exception as x:  # noqa: BLE001 — l'état des consoles est utile
            panne = repr(x)
            print("PANNE", panne, traceback.format_exc()[-900:], flush=True)
            for p in (a, b):
                if p and p.p.poll() is None and p.x.poll() is None:
                    p.photo("panne")
        if not o.seul:
            serveur = journal(a, r"Error (processing|in client)|Ignored error")
        (a.d / "resultat.json").write_text(json.dumps(dict(essais=r, panne=panne, serveur=serveur), indent=1, ensure_ascii=False))
    print(*serveur[:10], sep="\n")
    ok = not panne and r and all(x["ok"] for x in r) and not serveur
    print("RÉUSSI" if ok else "RATÉ", o.moyen, sum(x["ok"] for x in r), "sur", len(o.etages.split(",")))
    return not ok


if __name__ == "__main__":
    sys.exit(main())
