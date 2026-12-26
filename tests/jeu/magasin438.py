"""Phase 438 (docs/dc/570) : les magasins du vaisseau à deux en ligne, avec nos objets.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/magasin438.py IMAGE.gdi NOM [--arrivages 3] [--coeurs 0-1,2-3]

En ville, épisode 2 : à chaque arrivage, A achète chaque article des trois listes par la fonction du magasin (player_buy_item, prix de la liste),
puis revend aussitôt l'article au prix que le jeu calcule. Après chaque achat et chaque vente : sac et mésètas de A chez A et au serveur, sac de A chez B.
B achète aussi un article par liste. Les mésètas de la console doivent bouger du prix affiché."""
import argparse
import json
import pathlib
import struct
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import appel_local as L  # noqa: E402
import butin438 as B  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Partie  # noqa: E402
from version import journal  # noqa: E402

ACHETER, VENDRE, PRIX = 0x8C023A44, 0x8C023A9C, 0x8C164128        # player_buy_item, player_sell_item, entity_item_get_price
LISTES = {"armes": (0x8C18B540, 0x8C4EC8CC, 0x8C4EC784, 0x8C4EC8C8), "armures": (0x8C18F41C, 0x8C4ECA68 + 0x15 * 20, 0x8C4ECA68, 0x8C4ECA60),
          "outils": (0x8C190068, 0x8C4ECD90, 0x8C4ECC20, 0x8C4ECD88)}      # génération, « déjà générée », liste, nombre
CALCUL, PILES = 0x8C1C8370, (0, 1, 3, 4, 5, 6, 7, 8)          # item_compute_price ; outils qui s'empilent
FOND = 900000


def arrivage(p, nom):
    creer, fait, liste, nombre = LISTES[nom]
    p.w32(fait, 0)
    L.appeler(p, creer)
    n = p.r32(nombre)
    b, r = p.lire(liste, 20 * n), []
    for i in range(n):                                     # la fenêtre du magasin fait de même : prix calculé, un article à la fois
        adr, d = liste + 20 * i, bytearray(b[20 * i:20 * i + 20])
        prix = L.appeler(p, CALCUL, adr)
        if d[0] == 3 and d[1] in PILES:
            d[5] = 1
        struct.pack_into("<I", d, 16, prix)
        L.ecrire(p, adr, d)
        r.append((adr, bytes(d[:12]).hex(), prix))
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--arrivages", type=int, default=3)
    ap.add_argument("--coeurs", default="0-1,2-3")
    o = ap.parse_args()
    c, r, panne = o.coeurs.split(","), dict(achats=[], refus=[]), None
    with Partie(o.gdi, o.nom + "-a", None, c[0], serveur=True) as a, Partie(o.gdi, o.nom + "-b", None, c[1], chez=a, console=2) as b, \
            ThreadPoolExecutor(2) as t:
        k = B.Banc(a, b, t)
        try:
            vrai = B.C.meseta
            B.C.meseta = lambda f, _n: vrai(f, FOND)
            k.deux(B.preparer, [(B.D.objet("000100"), b"", True)], 1300)
            creer_ep2(a)
            multi.rejoindre(b)
            k.deux(L.installer)
            k.a_deux = True
            for tour in range(o.arrivages):
                for nom in LISTES:
                    for p, q in ((a, "A"), (b, "B")):
                        place = p.r32(enligne.EMPLACEMENT)
                        for adr, code, prix in arrivage(p, nom)[:None if q == "A" else 1]:
                            avant = {n for _o, n, e, w, _c, _v in B.titems(p) if w == place and e in (1, 2)}
                            m = B.argent(p)
                            x = L.appeler(p, ACHETER, enligne.moi(p), adr)
                            p.images(40)
                            neuf = [(ob, n) for ob, n, e, w, _c, _v in B.titems(p) if w == place and e in (1, 2) and n not in avant]
                            if x or len(neuf) != 1 or m - B.argent(p) != prix:
                                r["refus"].append((q, nom, code, prix, x, len(neuf), m - B.argent(p)))
                                print("FAUTE", r["refus"][-1], flush=True)
                                continue
                            k.accord(f"{q} achète {code} à {prix}", avec_sacs=True)
                            vente = L.appeler(p, PRIX, neuf[0][0]) // 8
                            L.appeler(p, VENDRE, enligne.moi(p), neuf[0][1], vente, 1)
                            p.images(40)
                            k.accord(f"{q} vend {code} à {vente}", avec_sacs=True)
                            r["achats"].append((q, nom, code, prix, vente))
            a.photo("fin")
        except Exception as x:  # noqa: BLE001 — l'état des consoles est utile
            panne = repr(x)
            print("PANNE", panne, traceback.format_exc()[-900:], flush=True)
            for p in (a, b):
                if p.p.poll() is None and p.x.poll() is None:
                    p.photo("panne")
        r.update(panne=panne, pas=k.r, serveur=journal(a, r"Error (processing|in client)|Ignored error|[Dd]isconnect|price")[:40])
        print(*r["serveur"][:10], sep="\n")
        (a.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str))
    # le compteur de mésètas de newserv ignore les ventes et a son propre prix des armes rares : noté, pas compté comme une faute (doc 570 §4)
    compteur = sum(any("console et serveur" in e for e in x["ecarts"]) for x in k.r)
    ko = [x["quoi"] for x in k.r if any(not ("mésètas" in e and "console et serveur" in e) for e in x["ecarts"])]
    ok = not panne and not ko and not r["refus"] and r["achats"]
    print("RÉUSSI" if ok else "RATÉ", len(r["achats"]), "achats et ventes,", len({x[2][:6] for x in r["achats"]}), "sortes, écarts", ko[:8], "; compteur du serveur différent", compteur, "fois")
    return not ok


if __name__ == "__main__":
    sys.exit(main())
