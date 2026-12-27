"""Phase 464 (docs/dc/605) : partie de l'épisode 1 dont le serveur donne une valeur choisie à la case du salon (variations, étage 15).

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/marque464.py IMAGE.gdi NOM --case 2 [--ep2] [--coeurs 12-13,14-15]

La valeur est posée par la commande « $variations » de newserv, avant la création. A crée la partie, on relit l'épisode que joue sa console ;
puis B rejoint. --ep2 : partie de l'épisode 2, sans valeur posée. Rend 0 si A joue l'épisode demandé et si B entre."""
import argparse
import json
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import visite  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from version import journal  # noqa: E402

LIBRE_EP2 = 3                                              # quest_floor_maps_active, posé par floors_apply (ext/zone190)


def jouer(o):
    c, r = o.coeurs.split(","), dict(case=o.case, ep2=o.ep2)
    with Partie(o.gdi, o.nom + "-a", None, c[0], serveur=True) as a, Partie(o.gdi, o.nom + "-b", None, c[1], chez=a, console=2) as b, \
            ThreadPoolExecutor(2) as t:
        try:
            D.preparer(a, True)                            # seul au salon : « cc » vise alors sa connexion
            if not o.ep2:
                enligne.attendre(a, lambda: enligne.moi(a), "salon", avant=lambda: a.bouton("A"))
                for _ in range(20):
                    a.ordre("cc $variations " + "0" * 30 + str(o.case) + "0", 60)
                    if journal(a, "Override variations set"):
                        break
                else:
                    raise Panne("valeur pas posée")
            (creer_ep2 if o.ep2 else enligne.creer_partie)(a)
            r["episode_a"] = 2 if a.r32(D.ACTIF) == LIBRE_EP2 else 1
            r["cartes_a"] = [a.r32(D.VARIANTES + 8 * k) for k in range(1, 6)]
            print("     A joue l'épisode", r["episode_a"], "cartes 1 à 5", r["cartes_a"], flush=True)
            list(t.map(lambda p: D.preparer(p, False), [b]))
            multi.rejoindre(b)
            r["episode_b"] = 2 if b.r32(D.ACTIF) == LIBRE_EP2 else 1
            a.images(300)
            r["ensemble"] = [sum(bool(p.r32(visite.JOUEUR + 4 * k)) for k in range(4)) for p in (a, b)]
            r["ecarts"] = D.comparer(D.releve(a), D.releve(b))[0]
        except Exception as x:  # noqa: BLE001
            r["panne"] = repr(x)[:200]
        r["serveur"] = journal(a, r"override|variations:|Lobby floor|more enemies|more objects|Episode 2 game|Ignored error")
        (a.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print(json.dumps(r, ensure_ascii=False, indent=1))
    pose = o.ep2 or any("client override" in x and f"0F:[{o.case},0]" in x for x in r["serveur"])
    ok = pose and r.get("episode_a") == r.get("episode_b") == (2 if o.ep2 else 1) and r.get("ensemble") == [2, 2] and not r["ecarts"]
    print("RÉUSSI" if ok else "RATÉ", o.nom)
    return not ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--case", type=int, default=2, choices=range(10))
    ap.add_argument("--ep2", action="store_true")
    ap.add_argument("--coeurs", default="12-13,14-15")
    return jouer(ap.parse_args())


if __name__ == "__main__":
    sys.exit(main())
