"""Quête réservée à la V2.5 (phase 181, docs/dc/303 §6) : qui la voit, qui peut la charger ?

PSO_NEWSERV=../scratch/p181 python3 tests/jeu/quetes_v25.py V25.gdi ORIGINE.gdi NOM [--ecrans 87,88]

Deux quêtes témoins (copies de q058, ClientCustomizationOnly) : 901 en partie, 902 à télécharger. Les deux disques jouent
en même temps, chacun avec son serveur. Les demandes au serveur passent par « ss » (console de newserv) : comme si la
console les envoyait, y compris une demande truquée pour une quête cachée. La V2.5 doit tout avoir, l'autre disque rien."""
import argparse
import json
import pathlib
import re
import struct
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import enligne
import pilote
from multi import salon
from pilote import Panne, Partie

JEU, TELE = 901, 902
MENU, TELECHARGER = 0x11000011, 0x11444411                   # menu principal de newserv, « Download quests »
REPO = pathlib.Path(__file__).resolve().parents[2]
PATCH = REPO / "patches" / "newserv" / "ProgressionOnlineToOffline.s"


def serveur_temoin(d, src):
    """Copie (par liens) de newserv, avec les deux quêtes témoins en plus."""
    q = src / "newserv/system/quests"
    (d / "newserv/system").mkdir(parents=True)
    (d / "build-newserv").symlink_to(src / "build-newserv")
    for x in (src / "newserv/system").iterdir():
        if x.name != "quests":
            (d / "newserv/system" / x.name).symlink_to(x)
    for c in q.iterdir():
        (d / "newserv/system/quests" / c.name).mkdir(parents=True)
        for x in c.iterdir():
            (d / "newserv/system/quests" / c.name / x.name).symlink_to(x)
    t = subprocess.run([src / "build-newserv/newserv", "disassemble-quest-script", "--dc-v2", "--reassembly", q / "retrieval/q058-dc-e.bin", "-"],
                       capture_output=True, text=True, check=True).stdout
    assert ".quest_num 58\n" in t and '.name "Lost HEAT SWORD"' in t
    for n, dossier in ((JEU, "team"), (TELE, "download")):
        b = d / "newserv/system/quests" / dossier / f"q{n}"
        pathlib.Path(f"{b}-dc-e.bin.txt").write_text(t.replace(".quest_num 58\n", f".quest_num {n}\n")
                                                     .replace("Lost HEAT SWORD", f"V25 TEST {n}"))
        pathlib.Path(f"{b}-dc.dat").symlink_to(q / "retrieval/q058-dc.dat")
        pathlib.Path(f"{b}.json").write_text('{"ClientCustomizationOnly": true}')
    return d


def envois(p, depuis=0):
    """[(commande, octets)] envoyés au client, lus dans le journal de newserv."""
    out, cur = [], None
    for x in (p.d / "serveur/newserv.log").read_text(errors="replace").splitlines():
        m = re.search(r"Sending to .*command=([0-9A-F]+) ", x)
        h = re.match(r"[0-9A-F]{4,} \| ((?:[0-9A-F]{2} |   ){1,16})", x)
        if m:
            cur = bytearray()
            out.append((int(m[1], 16), cur))
        elif h and cur is not None:
            cur += bytes.fromhex(h[1].replace(" ", ""))
        elif not h:
            cur = None
    return out[depuis:]


def demande(p, octets, n=60):
    """Envoie octets au serveur comme si la console l'avait fait ; rend les réponses."""
    deja = len(envois(p))
    p.ordre("ss " + octets.hex().upper(), n)
    return envois(p, deja)


def choix(menu, item):
    return struct.pack("<BBHII", 0x10, 0, 12, menu, item)


def liste(reponses, cmd):
    """{numéro: (menu, nom)} d'un menu de quêtes A2 ou A4 ; None sans réponse."""
    for c, b in reponses:
        if c == cmd:
            e = [struct.unpack_from("<II32s", b, 4 + 0x98 * i) for i in range(b[1])]
            return {i: (m, n.split(b"\0")[0].decode("latin-1")) for m, i, n in e}
    return None


def menu_telechargement(p, r):
    enligne.attendre(p, lambda: any(c == 7 for c, _ in envois(p)), "menu principal")
    p.images(200)
    cats = liste(demande(p, choix(MENU, TELECHARGER)), 0xA4)
    cat = next(i for i, (_m, n) in cats.items() if "ownload" in n)
    q = liste(demande(p, choix(cats[cat][0], cat)), 0xA4)
    r["telechargement_liste"], r["telechargement_autres"] = TELE in q, len(set(q) - {TELE})
    menu = next(iter(q.values()))[0]
    r["telechargement_force"] = sorted({c for c, _ in demande(p, choix(menu, TELE))} & {0xA6, 0x01, 0x1A, 0xD5})


def en_partie(p, r, cle):
    cats = liste(demande(p, bytes.fromhex("A2000400")), 0xA2)
    cat = next((i for i, (_m, n) in cats.items() if n.endswith("Team")), None)
    r[cle] = cat is not None and JEU in liste(demande(p, choix(cats[cat][0], cat)), 0xA2)
    r[cle + "_autres"] = len(cats) - (cat is not None)
    r["menu_quete"] = menu = r.get("menu_quete") or next(
        m for i, (cm, n) in cats.items() if n.endswith("Retrieval") for m, _ in liste(demande(p, choix(cm, i)), 0xA2).values())
    return menu


def jouer(gdi, nom, ecran):
    r = {}
    with Partie(gdi, nom + "-tele", ecran, "0-1" if ecran % 2 else "2-3", serveur=True, patch=PATCH) as p:
        try:                                                  # sa propre partie : un téléchargement ne se quitte pas simplement
            salon(p)
            menu_telechargement(p, r)
        except (Panne, StopIteration, AttributeError, TypeError) as e:
            r["panne"] = repr(e)
        p.photo("menu")
    with Partie(gdi, nom, ecran, "0-1" if ecran % 2 else "2-3", serveur=True, patch=PATCH) as p:
        try:
            salon(p)
            enligne.creer_partie(p)
            menu = en_partie(p, r, "partie_liste")
            compte = re.search(r"Login: Account:([0-9A-F]{8})", (p.d / "serveur/newserv.log").read_text(errors="replace"))[1]
            p.ordre(f"update-account {compte} flags=DISABLE_QUEST_REQUIREMENTS")
            en_partie(p, r, "compte_libre_liste")
            if not r["partie_liste"]:
                r["force"] = 0x44 in {c for c, _ in demande(p, choix(menu, JEU))}
            deja = len(envois(p))
            p.ordre(f"cc $quest {JEU}", 200)
            r["commande_quest"] = 0x44 in {c for c, _ in envois(p, deja)}
            p.photo("quete")
        except (Panne, StopIteration, AttributeError, TypeError) as e:
            r["panne"] = repr(e)
            if p.x.poll() is None:
                p.photo("panne")
        r["erreurs"] = [x for x in (p.d / "serveur/newserv.log").read_text(errors="replace").splitlines() if "Error processing" in x]
        (p.d / "resultat.json").write_text(json.dumps(r))
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("v25")
    ap.add_argument("origine")
    ap.add_argument("nom")
    ap.add_argument("--ecrans", type=lambda s: [int(x) for x in s.split(",")], default=[87, 88])
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(2) as t:
        pilote.NEWSERV = serveur_temoin(pathlib.Path(d), pilote.NEWSERV.resolve())
        x = t.submit(jouer, a.v25, a.nom + "-v25", a.ecrans[0]), t.submit(jouer, a.origine, a.nom + "-origine", a.ecrans[1])
        v25, autre = x[0].result(), x[1].result()
    print("V2.5   ", v25)
    print("origine", autre)
    vus = ("telechargement_liste", "partie_liste", "compte_libre_liste", "commande_quest")
    ok = (not any("panne" in r or r["erreurs"] for r in (v25, autre)) and all(v25[k] for k in vus) and v25["telechargement_force"] == [0xA6]
          and not any(autre[k] for k in (*vus, "force")) and 0xA6 not in autre["telechargement_force"]
          and all(r["telechargement_autres"] and r["partie_liste_autres"] for r in (v25, autre)))
    print("OK" if ok else "ÉCHEC")
    sys.exit(not ok)


if __name__ == "__main__":
    main()
