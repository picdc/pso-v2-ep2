"""PNJ équipiers en vrai jeu : newserv local, Flycast isolé (phase 170, docs/dc/290).

python3 tests/jeu/pnj.py GDI NOM [--ecran 94] [--coeurs 0-1] [--sans-157] [--patch X.s]

Partie en Hard, un PNJ ($npc 10), puis : empoisonné et PV bas en Forêt 1, meneur tué, retour en ville avec un sac entamé.
Témoin : un disque sans la phase 170 ; rien de tout cela ne doit arriver. --patch : NpcCompanions.s par le serveur.
Écrit resultat.json et des photos dans le dossier de la partie."""
import argparse
import json
import pathlib
import struct
import sys

import enligne
from enligne import FORET1, JOUEUR, PHASE, POS, PV, aller, attendre, connexion, creer_partie, menu_mode, moi
from pilote import Panne, Partie

MATE, FLUID, LUNE = 0x8C2890F4, 0x8C28932C, 0x8C289818       # vtables des outils (monomate, monofluid, atomiseur)
TUER, POISON, PARALYSIE, SAC = 0x8C1E92F4, 0x8C046A14, 0x8C046AD8, 0x8C02330C
CROCHETS = (0x8C275084, 0x8C10CA0C, 0x8C2F9178)
CORRECTIF = pathlib.Path(__file__).resolve().parents[2] / "patches/newserv/NpcCompanions.s"
MODELE = 10                                                  # aucune technique, 10 monomates, 10 monofluids


def s16(p, a):
    return struct.unpack("<h", p.lire(a, 2))[0]


def piles(p, pnj):
    """{vtable: (nombre, identifiant)} des outils du PNJ, lus dans la mémoire."""
    t = p.lua(f"""local m, r = flycast.memory, ''
        for a = 0x8C600000, 0x8CFFFE00, 4 do
            if m.read32(a + 0x13C) == {pnj} then
                local v = m.read32(a + 0x18)
                if v == {MATE} or v == {FLUID} or v == {LUNE} then
                    r = r .. string.format('%d,%d,%d;', v, m.read32(a + 0x144) ~ (a + 0x144), m.read32(a + 0xE8)) end end end
        return r""")
    return {v: (n, i) for v, n, i in (map(int, x.split(",")) for x in t.split(";") if x)}


def nombres(p, pnj):
    q = piles(p, pnj)
    return [q.get(v, (0,))[0] for v in (MATE, FLUID, LUNE)]


def jouer(gdi, nom, ecran=94, coeurs="0-1", sans_157=False, patch=None):
    r = {}
    appel = pathlib.Path(__file__).resolve().parent / "Appel.s"
    try:
        with Partie(gdi, nom, ecran, coeurs, serveur=True, patch=patch or appel) as p:
            p.images(60)
            p.accelerer()
            menu_mode(p)
            p.accelerer(False)
            connexion(p, sans_157)
            creer_partie(p)
            r["crochets"] = [hex(p.r32(a)) for a in CROCHETS]
            p.ordre(f"cc $npc {MODELE} 1", 10)
            attendre(p, lambda: p.r32(JOUEUR + 4), "PNJ créé", 20)
            p.images(240)
            pnj = lambda: p.r32(JOUEUR + 4)
            r["creation"] = nombres(p, pnj())
            p.photo("1-ville")
            aller(p, FORET1)
            attendre(p, lambda: p.r32(pnj() + 0xBC4) == 0, "modèle du PNJ", 20)
            # 1. empoisonné, PV à 40 %
            for quoi, fn, bit in (("poison", POISON, 1), ("paralysie", PARALYSIE, 2)):
                p.appel(fn, pnj())
                q = pnj()
                haut = s16(p, q + 0x198)
                avant = nombres(p, q)                         # avant les PV bas : le PNJ prend son mate 1 ou 2 images après
                p.lua(f"flycast.memory.write16({q + PV}, {haut * 2 // 5})")
                etat = p.r32(q + 0x34) & bit
                p.images(300)
                r[quoi] = dict(pose=bool(etat), avant=avant, apres=nombres(p, pnj()), pv=[haut * 2 // 5, s16(p, pnj() + PV), haut],
                               reste=bool(p.r32(pnj() + 0x34) & bit))
                p.photo(f"2-{quoi}")
            # 2. le meneur meurt
            j = moi(p)
            p.appel(TUER, j, 15, 5, n=30)
            r["mort"] = [s16(p, j + PHASE), s16(p, j + PV)]
            debout = None
            for k in range(60):
                p.images(10)
                if k == 5:
                    p.photo("3-mort")
                if s16(p, moi(p) + PHASE) == 1:
                    debout = 30 + 10 * (k + 1)
                    break
            p.photo("3-apres")
            r["reanime"] = dict(images=debout, pv=s16(p, moi(p) + PV), sac=nombres(p, pnj()), etage=p.r32(enligne.ETAGE))
            if debout:
                p.images(120)
                x = p.lire(moi(p) + POS, 12)                  # le joueur répond-il de nouveau aux commandes ?
                p.touche("keydown", "i")
                p.images(40)
                p.touche("keyup", "i")
                r["reanime"]["marche"] = p.lire(moi(p) + POS, 12) != x
            # 3. retour en ville, sac entamé
            aller(p, 0)
            attendre(p, lambda: p.r32(pnj() + 0xBC4) == 0, "modèle du PNJ", 20)
            p.images(120)
            r["retour"] = nombres(p, pnj())
            p.photo("4-ville")
    except Panne as e:
        r["panne"] = str(e)
        if p.x.poll() is None:
            p.photo("panne")
    (p.d / "resultat.json").write_text(json.dumps(r))
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ecran", type=int, default=94)
    ap.add_argument("--coeurs", default="0-1")
    ap.add_argument("--sans-157", action="store_true", help="disque sans connexion rapide")
    ap.add_argument("--patch", help="patch newserv (.s) envoyé à la connexion")
    a = ap.parse_args()
    r = jouer(a.gdi, a.nom, a.ecran, a.coeurs, a.sans_157, a.patch)
    for k, v in r.items():
        print(f"{k:11}", v)
    sys.exit("panne" in r)


if __name__ == "__main__":
    main()
