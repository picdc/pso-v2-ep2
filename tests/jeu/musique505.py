#!/usr/bin/env python3
"""Phase 505 (docs/dc/651-musique-des-quetes.md) : musique de chaque étage d'une quête servie, du jeu libre (épisodes 1 et 2), sur le Flycast strict.

  PSO_NEWSERV=DOSSIER PSO_SON=FICHIER PSO_FLYCAST_STRICT=BINAIRE python3 -I tests/jeu/musique505.py IMAGE.gdi NOM
        (--quete 421 | --libre 1|2) [--etages 1,2] [--coeurs 6] [--sortie F.json]

Flycast : strict, avec la mesure du niveau sonore de flycast_strict/son500.py (PSO_SON : un niveau par dixième de seconde de jeu).
En ligne. À chaque étage, puis au retour en ville : nom du morceau que joue le flux actif (snd_bgm_names), musique en cours (bgm_playing), et niveau
sonore avec les bruitages coupés et la musique à fond (les fiches des bancs ont la musique à -30). Attendu : la table MUSIQUE par variante
de la zone 0x12, ou un morceau que le script de la quête lance lui-même (SCRIPT). Aucune faute du mode strict n'est admise."""
import argparse
import json
import os
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools"), str(ICI.parents[1] / "tools" / "dc")]
import appel_local as L  # noqa: E402
import enligne  # noqa: E402
import quatre370 as Q  # noqa: E402
import quete453 as K  # noqa: E402
import sonde370 as S  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402

JOUE, ACTIF, NOMS = 0x8C4E5C90, 0x8C4E5C94, 0x8C4E5D90      # bgm_playing, bgm_active_adxt, snd_bgm_names (2 x 32)
ETAGES_ACTIFS, ZONES = 0x8C527F44, 0x8C4F2450               # quest_floor_maps_active ; quest_floor_maps : zone, a, b
MUSIQUE = {**{v: "jungle.adx" for v in (0, 1, 2, 3, 4, 5, 17, 27)}, **{v: "r_n.adx" for v in (9, 10, 11, 12, 23, 24)},
           **{v: "s_n.adx" for v in (13, 14, 15, 16, 25, 26)}, **{v: "w_n.adx" for v in (19, 20, 21, 22, 28, 29)},
           6: "gryphon.adx", 7: "delo2.adx", 8: "dragon2.adx"}  # 18 (Olga Flow) : celle de sa scène, selon le moment
# {quête: {étage: morceaux du script}} : numéros 1 à 12 de quest_bgm_name_table lancés par enable_bgmctrl
SCRIPT = {239: {16: {"ED_PIANO.adx", "carnaval.adx"}}, 494: {16: {"ED_PIANO.adx"}, 17: {"epi2.adx"}}, 232: {16: {"dreams.adx", "carnaval.adx", "hearts.adx", "nomal.adx"}}}
SEUIL = 100                                                 # niveau d'un vrai morceau : plusieurs centaines


def niveaux():
    return [int(z.split()[1]) for z in pathlib.Path(os.environ["PSO_SON"]).read_text().splitlines() if len(z.split()) == 2]


def releve(p, etage, attendu, r):
    L.installer(p)
    L.appeler(p, 0x8C060894, -127 & 0xFFFFFFFF)            # bruitages coupés
    L.appeler(p, 0x8C06084C, 0)                            # snd_set_bgm_balance
    n = len(niveaux())
    p.images(420)
    v = niveaux()[n + 20:]
    a = p.r32(ACTIF) & 1
    x = dict(etage=etage, lu=p.r32(enligne.ETAGE), variante=p.r32(K.VARIANTE), joue=p.r32(JOUE), morceau=p.lire(NOMS + 32 * a, 32).split(b"\0")[0].decode("latin1"),
             niveau=max(v or [0]), moyenne=sum(v) // max(1, len(v)))
    if attendu is None:
        ep2 = p.r32(ETAGES_ACTIFS) and p.r32(ZONES + 12 * etage) == 0x12
        attendu = {MUSIQUE[x["variante"]]} if ep2 and x["variante"] in MUSIQUE else set()
    x["attendu"] = sorted(attendu)
    x["bon"] = bool(x["joue"] and x["niveau"] > SEUIL and (not attendu or x["morceau"].lower() in {m.lower() for m in attendu}))
    x["memoire"] = S.creux(p)
    r["releves"].append(x)
    p.photo(f"musique{etage:02}")
    print("    ", json.dumps(x, ensure_ascii=False), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--quete", type=int)
    g.add_argument("--libre", type=int, choices=(1, 2))
    ap.add_argument("--etages", type=lambda x: [int(y) for y in x.split(",")])
    ap.add_argument("--coeurs", default="6")
    ap.add_argument("--sortie", type=pathlib.Path)
    o = ap.parse_args()
    r = dict(gdi=o.gdi, quete=o.quete, libre=o.libre, releves=[])
    with Partie(o.gdi, o.nom, None, o.coeurs, serveur=True, console=1) as p:
        try:
            Q.preparer(p, "RAcaseal", 3000)
            if o.quete is None:
                (enligne.creer_partie if o.libre == 1 else creer_ep2)(p)
                etages = o.etages or [1, 2, 3]
            else:
                dossier, cat, etages = K.quests()[o.quete]
                etages = [f for f in o.etages or etages]
                meta = K.json_servi(dossier, o.quete)
                if "AvailableIf" in meta or o.quete in K.LIBRE:
                    import re
                    lu = lambda: sorted(set(re.findall(r"Login: Account:([0-9A-F]{8})", (p.d / "serveur/newserv.log").read_text(errors="replace"))))  # noqa: E731
                    enligne.attendre(p, lu, "compte au journal du serveur")
                    p.ordre(f"update-account {lu()[0]} flags=DISABLE_QUEST_REQUIREMENTS")
                (enligne.creer_partie if meta.get("V25Episode") == 1 or o.quete in K.EP1 else creer_ep2)(p)
                K.menu(p, p, o.quete, cat, r)
                with ThreadPoolExecutor(1) as t:
                    K.prendre(p, [p], t)
            for f in etages:
                K.aller(p, f, 400)
                releve(p, f, SCRIPT.get(o.quete, {}).get(f), r)
            K.aller(p, 0, 600)
            releve(p, 0, set(), r)
            if r["releves"][-1]["morceau"] in MUSIQUE.values():
                r["releves"][-1]["bon"] = False            # au retour, la musique de la zone est remplacée par celle de la ville
        except (Panne, L.Refus) as x:
            r["panne"] = str(x)[:600]
            print("PANNE", r["panne"], flush=True)
            if p.p.poll() is None:
                p.photo("panne")
        r["fautes"] = p.fautes()[:5]
    r["verdict"] = "bon" if "panne" not in r and not r["fautes"] and all(x["bon"] for x in r["releves"]) else "mauvais"
    if o.sortie:
        o.sortie.write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str))
    print(r["verdict"], r["fautes"])
    return r["verdict"] != "bon"


if __name__ == "__main__":
    sys.exit(main())
