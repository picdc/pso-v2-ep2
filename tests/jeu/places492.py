"""Phase 492 (docs/dc/638-pnj-places-reservees.md) : recrues du guichet pendant une quête, à côté des PNJ du script. Flycast strict.

  python3 -I tests/jeu/places492.py IMAGE.gdi NOM --quete QUEST05 [--ta] [--coeurs 6] [--part 0.5]
  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/places492.py IMAGE.gdi NOM --en-ligne 602 --categorie Offline [--ta]

Hors ligne : la quête du disque part directement (nom des fichiers en 8C4ED304, request_quest_start_from_file 8C159CBC, le
rappel de la liste du guichet). En ligne : partie Ep. 1, la quête prise au menu du guichet (quete453.menu).
Puis, au guichet pendant la quête, « Recruit a partner » jusqu'au refus : les recrues doivent arriver hors des places du script
(tools/dc/pnj492.py). Ensuite chaque étage de la quête : combats jusqu'à --part des monstres (quete453.seul), mémoire relevée
(sonde370 : creux du tas >= 65 536, 0 refus), et avec --ta le volume du TA, PNJ tenus à côté (< 0,9). À la fin : fautes du Flycast
strict (pilote.Partie.fautes), places de chaque étage, PNJ de la quête vus.

--combler (hors ligne) : à chaque étage, une place de la quête restée vide (le PNJ du script n'est pas recréé après un changement
d'étage forcé) reçoit un PNJ du même modèle, par la 6x69 locale : la mesure se fait à 1 joueur + 3 PNJ."""
import argparse
import json
import pathlib
import re
import struct
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parents[1]
sys.path[:0] = [str(ICI), str(REPO / "tools"), str(REPO / "tools" / "dc")]
import appel_local as L  # noqa: E402
import campagne  # noqa: E402
import enligne  # noqa: E402
import guichet406 as G  # noqa: E402
import pilote  # noqa: E402
import quatre370 as Q  # noqa: E402
import quete453 as K  # noqa: E402
import sonde370 as S  # noqa: E402
import ta340 as TA  # noqa: E402
import temple359  # noqa: E402
from enligne import JOUEUR, attendre  # noqa: E402
from pilote import Panne, Partie  # noqa: E402

NOMS = 0x8C4ED304                                          # nom du .bin (32 octets), puis du .dat en +0x20
DEPART = 0x8C159CBC                                        # request_quest_start_from_file : is_in_quest = 1, source fichier
SEQ_HORS_LIGNE = 0x8C4EB5F0                                # guild_offline_busy (guichet408)
RECRUES = (0, 7, 5)                                        # rangs de la liste : Ash, Montague, Elenor


def places(p):
    return {k: (v[0], v[1], G.nom(p, p.r32(JOUEUR + 4 * k))) for k, v in G.joueurs(p).items()}


def etages_du_disque(gdi, quete):
    import gdi_build
    import quest450
    import zone144
    raw = gdi_build.GdiIso(gdi).read_file(f"/PSO/{quete.upper()}_J.DAT")
    try:
        lus = zone144.parse_dat(raw)
    except Exception:  # noqa: BLE001
        lus = zone144.parse_dat(quest450.unprs(raw))
    return sorted({f for _k, f, _b in lus} - {0})


def masque(gdi, quete=None, numero=None):
    """(numéro de l'en-tête, masque de la table du guichet) : disque de l'image et SERVIES, comme à la construction."""
    import gdi_build
    import pnj492 as P
    iso, ctx = gdi_build.GdiIso(gdi), P.Contexte()
    if quete:
        numero = ctx.q216.Quest(iso.read_file(f"/PSO/QUEST/{quete.upper()}_E.BIN")).number
    disque = P.table_fichiers(P.quetes_du_disque(iso.files, iso.read_file), ctx)[0]
    return numero, P.fusion(disque, P.SERVIES).get(numero, 0)


def modeles(gdi, quete):
    """{place : modèle} du premier PNJ que le script de la quête pose à chaque place."""
    import gdi_build
    import pnj492 as P
    _q, pnj = P.scan(gdi_build.GdiIso(gdi).read_file(f"/PSO/QUEST/{quete.upper()}_E.BIN"), P.Contexte())
    m = {}
    for e in pnj:
        if e.get("slot") in (1, 2, 3) and isinstance(e.get("modele"), int):
            m.setdefault(e["slot"], e["modele"])
    return m


def combler(p, m, mod):
    """Places de la quête vides à cet étage : un PNJ du modèle du script, 6x69 locale (mode 0, il suit)."""
    faits = []
    for k in (1, 2, 3):
        if m >> k & 1 and k not in G.joueurs(p):
            L.ecrire(p, L.TAMPON, struct.pack("<BBH4H", 0x69, 3, 0, 0, k, 0, mod.get(k, 10)))
            L.appeler(p, 0x8C110984, L.TAMPON)                    # sub6x69_handler
            p.images(240)
            faits.append(k)
    return faits


def recruter(p, r, m):
    """Au guichet de la quête : « Recruit a partner » jusqu'au refus (équipe pleine, ou plus de place hors de la quête)."""
    r["recrues"] = []
    for k, rang in enumerate(RECRUES):
        avant = places(p)
        print("      guichet", G.parler(p), flush=True)
        G.recruter(p, rang, f"recrue-{k}")
        p.images(300)
        apres = places(p)
        neuves = sorted(set(apres) - set(avant))
        r["recrues"].append(dict(avant=avant, apres=apres, neuves=neuves))
        print("      recrue", k, neuves, apres, flush=True)
        if not neuves:
            break
    r["recrues_sur_la_quete"] = [x for e in r["recrues"] for x in e["neuves"] if m >> x & 1]
    libres = [k for k in (3, 2, 1) if not m >> k & 1 and k not in r["recrues"][0]["avant"]]
    r["recrues_attendues"] = libres
    r["recrues_ok"] = [x for e in r["recrues"] for x in e["neuves"]] == libres and not r["recrues_sur_la_quete"]


def parcourir(p, o, r, etages, m=0, mod=None):
    r["etages"] = {}
    with ThreadPoolExecutor(4) as t:
        for f in etages:
            K.aller(p, f, 400)
            p.images(200)
            if mod is not None:
                r.setdefault("combles", {})[f] = combler(p, m, mod)
            vus = places(p)
            n = K.seul(p, t, o, f, r) if temple359.arrets(p) else len(vus) - 1
            x = S.creux(p)
            r["memoire"].append(dict(quoi=f"étage {f}", **x))
            r["etages"][f] = dict(places=vus, fin=places(p), pnj=n)
            print("     étage", f, r["etages"][f], "mémoire", x, flush=True)
            p.photo(f"etage-{f:02}")


def bilan(p, r):
    r["fautes"] = p.fautes()
    m = [x for x in r["memoire"] if x["tas"] is not None]
    r["pire"] = dict(refus=sum(x["refus"] for x in r["memoire"]), tas=min((x["tas"] for x in m), default=None),
                     bloc=min((x["bloc"] for x in m), default=None))
    ta = [v[0] for vs in r.get("ta_pnj", {}).values() for v in vs]
    r["ta_pire"] = max(ta, default=None)
    r["memoire_ok"] = not r["pire"]["refus"] and (r["pire"]["tas"] or 0) >= Q.CREUX
    r["ta_ok"] = r["ta_pire"] is None or r["ta_pire"] < 0.9
    r["pnj_au_plus"] = max((len(e["fin"]) - 1 for e in r.get("etages", {}).values()), default=0)


def hors_ligne(o, r):
    numero, m = masque(o.gdi, quete=o.quete)
    r.update(quete=o.quete, numero=numero, masque=m)
    etages = etages_du_disque(o.gdi, o.quete)
    G.SEQUENCE = SEQ_HORS_LIGNE
    with Partie(o.gdi, o.nom, None, o.coeurs) as p:
        try:
            campagne.demarrer(p, 1)
            p.accelerer(False)
            p.images(200)
            L.installer(p)
            S.poser(p)
            if Q.CODE_TA:
                Q.poser_ta(p)
            nm = o.quete.lower()
            L.ecrire(p, NOMS, f"{nm}_e.bin".encode().ljust(32, b"\0") + f"{nm}_j.dat".encode().ljust(32, b"\0"))
            L.appeler(p, DEPART, 0)
            attendre(p, lambda: p.r32(G.EN_QUETE) and p.r32(JOUEUR), "quête", 60)
            p.images(600)
            r["depart"] = places(p)
            r["numero_vu"] = struct.unpack("<H", p.lire(p.r32(p.r32(0x8C4EC020) + 0xAC) + 0x12, 2))[0]
            print("     départ", r["depart"], "numéro", r["numero_vu"], flush=True)
            r["memoire"] = [dict(quoi="départ", **S.creux(p))]
            recruter(p, r, m)
            parcourir(p, o, r, etages, m, modeles(o.gdi, o.quete) if o.combler else None)
        except Panne as x:
            r["panne"] = str(x)
            print("PANNE", x, flush=True)
            p.photo("panne")
        finally:
            bilan(p, r)


def en_ligne(o, r):
    numero, m = masque(o.gdi, numero=o.numero)
    r.update(quete=o.en_ligne, numero=numero, masque=m)
    import quest450
    import zone144
    d = next((pilote.NEWSERV / "newserv/system/quests").glob(f"*/q{o.en_ligne}-dc.dat"))
    etages = sorted({f for _k, f, _b in zone144.parse_dat(quest450.unprs(d.read_bytes()))} - {0})
    K.SERVI = 0
    with Partie(o.gdi, o.nom, None, o.coeurs, serveur=True, console=1) as p:
        try:
            Q.preparer(p, "RAcaseal", o.atp)
            enligne.creer_partie(p)
            r["memoire"] = [dict(quoi="partie", **S.creux(p))]
            K.menu(p, p, o.en_ligne, o.categorie, r)
            with ThreadPoolExecutor(1) as t:
                K.prendre(p, [p], t)
            r["depart"] = places(p)
            print("     départ", r["depart"], flush=True)
            G.SEQUENCE = 0x8C5154FC
            recruter(p, r, m)
            log = (p.d / "serveur/newserv.log").read_text(errors="replace")
            r["serveur_npc"] = re.findall(r"\$npc[^\n]*", log)[-6:]
            r["serveur_erreurs"] = len(re.findall(K.ERREURS, log))
            parcourir(p, o, r, etages)
        except Panne as x:
            r["panne"] = str(x)
            print("PANNE", x, flush=True)
            p.photo("panne")
        finally:
            bilan(p, r)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--quete", help="quête du disque, hors ligne (QUEST05…)")
    ap.add_argument("--en-ligne", type=int, help="quête servie (numéro du fichier : 602…)")
    ap.add_argument("--numero", type=int, help="numéro de l'en-tête de la quête servie (table du guichet)")
    ap.add_argument("--categorie", default="Offline")
    ap.add_argument("--ta", action="store_true")
    ap.add_argument("--combler", action="store_true", help="hors ligne : places de la quête vides remplies à chaque étage")
    ap.add_argument("--coeurs", default="6")
    ap.add_argument("--part", type=float, default=0.5)
    ap.add_argument("--atp", type=int, default=1200)
    ap.add_argument("--sortie", type=pathlib.Path)
    o = ap.parse_args()
    if bool(o.quete) == bool(o.en_ligne):
        ap.error("--quete ou --en-ligne")
    if o.ta:
        with tempfile.TemporaryDirectory() as d:
            Q.CODE_TA = TA.construire(pathlib.Path(d))
        pilote.CFG = pilote.CFG.replace("[config]\n", "[config]\nDreamcast.RamMod32MB = yes\n")
    r = dict(gdi=str(o.gdi))
    (hors_ligne if o.quete else en_ligne)(o, r)
    ok = r.get("recrues_ok") and r["memoire_ok"] and r["ta_ok"] and not r["fautes"] and "panne" not in r
    r["ok"] = bool(ok)
    print(json.dumps({k: r[k] for k in ("quete", "numero", "masque", "recrues_ok", "recrues_attendues", "pire", "ta_pire", "pnj_au_plus",
                                        "fautes", "ok") if k in r}, ensure_ascii=False), flush=True)
    if o.sortie:
        o.sortie.write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
