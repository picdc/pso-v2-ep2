"""Quête de la Tour servie par newserv à la V2.5, en ligne (phase 416, docs/dc/516-compteurs-east-tower.md).

  PSO_NEWSERV=../scratch/p416/ns python3 tests/jeu/tour416.py IMAGE.gdi NOM --carte ext.map [--ecran 155] [--etages 5,17]

Le newserv d'essai a la quête 9223 (tools/dc/quest416.py). Partie « Ver.2 Episode 2 », guichet du Labo : catégorie « Control
Tower », quête, départ. Puis : étages, ennemis, tas libre ; Hopkins et Paganini (le compteur 2 est lu : bit 0x20 absent) ;
étages 5 et 17 ; monstres de la salle 0x1E mis à mort, données ramassées ; retour au Chef, puis à Paganini : le bit est posé.
Ensuite la carte mémoire est relue et rechargée hors ligne : le compteur y est-il ? (--suite) Sans --carte (image sans compteurs) :
la quête sans Hopkins.
"""
import argparse
import json
import math
import pathlib
import struct
import sys

import banc_gc_dc as B
import boss
import enligne
import sauve296
import tour390 as T
import visite
from ep2_enligne import creer_ep2
from pilote import Panne, Partie
from quete390 import EN_QUETE, entites, nom
from version import journal

VERSION, MOV2A = 0x8C01534A, 0xE62A
REGISTRES = 0x8C4EBF08                                   # quest_registers
COMPTEUR = 0xD3C + 4 * 2                                 # Ext296.compteurs[2]
POS, ANGLE = B.DC["pos"], B.DC["angle"]


def salon(p):
    p.images(60)
    p.accelerer()
    enligne.menu_mode(p)
    p.accelerer(False)
    p.lua(f"flycast.memory.write16({VERSION}, {MOV2A})")
    enligne.connexion(p, aide=True)


def devant(p, o, d=22, cote=1):
    """Pose le joueur à d devant l'objet ou le PNJ o, tourné vers lui."""
    x, y, z = struct.unpack("<3f", p.lire(o + POS, 12))
    an = p.r32(o + 0x64)
    t = an * math.pi / 0x8000
    j = enligne.moi(p)
    B.dc_ecrire(p, j + POS, struct.pack("<3f", x + cote * d * math.sin(t), y, z + cote * d * math.cos(t)))
    B.dc_ecrire(p, j + ANGLE, struct.pack("<I", (an + (0x8000 if cote > 0 else 0)) & 0xFFFF))
    p.images(60)


def cherche(p, texte):
    o = next((o for o in entites(p) if texte in nom(p, o)), None)
    if o is None:
        raise Panne(f"{texte} introuvable : {sorted({nom(p, x) for x in entites(p)})}")
    return o


def etat(p):
    return dict(etage=p.r32(visite.ETAGE), ennemis=p.r32(T.DC_ENNEMIS), objets=p.r32(T.DC_OBJETS), quete=p.r32(EN_QUETE),
                tas=p.lua(T.LUA_TAS), en_ligne=p.r32(visite.MODE) == visite.EN_LIGNE)


def guichet(p, touches):
    """Ouvre le guichet du Labo, puis chaque touche avec une photo."""
    devant(p, cherche(p, "Cloakroom"))
    p.photo("g0")
    for k, b in enumerate(touches):
        p.bouton(b, apres=90 if b in "AB" else 20)
        p.photo(f"g{k + 1}-{b}")


def compteur(p, vif):
    return p.r32(vif + COMPTEUR)


def avancer(p, n, nom_photo, pas=70, une_sur=1):
    """n fois A ; une photo toutes les « une_sur » fenêtres."""
    for k in range(n):
        p.bouton("A", apres=pas)
        if k % une_sur == 0:
            p.photo(f"{nom_photo}-{k:02}")


def hopkins(p):
    """Hopkins à l'entrée (l'autre est chez Paganini, 2000 unités plus loin)."""
    for o in entites(p):
        if "NFM01" in nom(p, o) and struct.unpack("<f", p.lire(o + POS, 4))[0] > -1000:
            return o
    raise Panne("Hopkins introuvable")


def aller_a(p, x, z, y=0.0):
    B.dc_ecrire(p, enligne.moi(p) + POS, struct.pack("<3f", x, y, z))
    p.images(60)


def vider(p, tours=200):
    """Salle 0x1E de la Tour (if_zone_clear 17, 30) : tout monstre touchable meurt, vague après vague, jusqu'au registre r254."""
    aller_a(p, 20000.0, 0.0)
    tues = set()
    for k in range(tours):
        for o, _x in B.dc_monstres(p, enligne.moi(p)):
            f = p.r32(o + 0x34)
            if not f & (boss.MORT | boss.INTOUCHABLE):
                p.lua(f"local m=flycast.memory; m.write16({o + 0x330}, 0); m.write32({o + 0x34}, {f | boss.MORT})")
                tues.add((k, o))
        p.images(30)
        if k % 20 == 0:
            p.photo(f"tour-{k:03}")
        if registre(p, 254) == 1:
            return len(tues)
    raise Panne(f"salle 0x1E pas vidée ({len(tues)} monstres)")


def registre(p, n):
    return p.r32(p.r32(REGISTRES) + 4 * n)


def jouer(a):
    r = {}
    vif = a.carte and next(int(x.split()[0], 16) for x in pathlib.Path(a.carte).read_text().splitlines()
                           if x.split()[1:2] == ["_ext296_vif"])
    with Partie(a.gdi, a.nom, a.ecran, a.coeurs, serveur=True) as p:
        try:
            salon(p)
            creer_ep2(p)
            p.accelerer()
            r["ville"] = etat(p)
            guichet(p, a.touches.split(","))
            for _ in range(40):
                p.images(60)
                if p.r32(EN_QUETE) and enligne.moi(p):
                    break
            p.images(400)
            p.photo("labo")
            r["labo"] = etat(p)
            r["pnj"] = sorted({nom(p, o) for o in entites(p) if "Npc" in nom(p, o)})
            avancer(p, 14, "intro", une_sur=6)
            r["r120"] = registre(p, 120)                      # bit 1 : le Chef a parlé
            if a.menu:
                raise StopIteration
            if vif:
                r["compteur"] = [compteur(p, vif)]
                devant(p, hopkins(p), 14)
                avancer(p, 7, "hopkins")                      # « Would you come see my father now? »
                avancer(p, 80, "paganini", 60, 8)
                r["r120_accepte"] = registre(p, 120)
            for f in (int(x) for x in a.etages.split(",")):
                enligne.aller(p, f, 500)
                r[f"etage{f}"] = etat(p)
                p.photo(f"etage{f}")
            r["tues"] = vider(p)
            p.photo("tour-vide")
            avancer(p, 2, "fin")
            if vif:                                           # données de recherche : objet en (20100, 0), puis le téléporteur
                aller_a(p, 20090.0, 0.0)
                avancer(p, 8, "donnees", 90)
                r["r120_donnees"] = registre(p, 120)          # bit 4
                aller_a(p, 19870.0, 0.0)
                avancer(p, 3, "depart")
            enligne.attendre(p, lambda: p.r32(visite.ETAGE) == 0 and enligne.moi(p), "retour au Labo")
            p.images(500)
            avancer(p, 14, "chef", une_sur=4)
            r["r255"] = registre(p, 255)                      # quête réussie
            if vif:
                devant(p, hopkins(p), 14)
                avancer(p, 60, "retour", 60, 6)
                r["compteur"].append(compteur(p, vif))
            guichet(p, ["A"] * 6)
            r["fin"] = etat(p)
        except StopIteration:
            pass
        except Panne as e:
            r["panne"] = str(e)
            if p.p.poll() is None:
                r["etat"] = etat(p)
                p.photo("panne")
        r["erreurs"] = journal(p, r"Error (processing|in client)|Ignored error|disconnect")[:6]
        (p.d / "resultat.json").write_text(json.dumps(r, indent=1))
        print(p.d)
    return r


def suite(a):
    """Carte mémoire de la partie, hors ligne : bloc d'extension relu dans le fichier et dans le jeu."""
    r, _s = sauve296.partie(a.gdi, a.suite, a.nom, a.ecran, None, sauver=False)
    c = sauve296.Carte(pathlib.Path(a.suite).read_bytes())
    b, fautes = sauve296.bloc_de(c.lire(sauve296.NOUVEAU))
    return dict(panne=r.get("panne"), fautes=fautes, compteurs=struct.unpack_from("<16I", b, 0xD3C))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--carte", help="ext.map de la construction")
    ap.add_argument("--ecran", type=int, default=155)
    ap.add_argument("--coeurs", default="8-9")
    ap.add_argument("--touches", default="A,A,A,A,UP,A,A,A,A", help="touches au guichet, dans l'ordre")
    ap.add_argument("--menu", action="store_true", help="s'arrête au Labo de la quête")
    ap.add_argument("--etages", default="5,17")
    ap.add_argument("--suite", help="carte mémoire d'une partie finie")
    a = ap.parse_args()
    r = suite(a) if a.suite else jouer(a)
    for k, v in r.items():
        print(k, v)
    sys.exit(bool(r.get("panne") or r.get("erreurs") or r.get("fautes")))


if __name__ == "__main__":
    main()
