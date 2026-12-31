"""Console sans fournisseur d'accès réglé (phase 160, lot 9) : python3 tests/jeu/fai.py GDI NOM [--ecran 98] [--sans-157]

Les connexions 1 et 2 sont des blocs de la flash : 0xC0 à 0xC5, puis 0xC6 à 0xCB. Flycast remet la connexion 1 à chaque
démarrage : on la change donc après, par les commandes de la puce émulée, avant que le jeu la lise. Deux cas :
- aucune connexion : l'avis des frais normal, puis « ISP Information Not Found », puis le choix du mode ; hors ligne marche ;
- connexion 2 seule, alors que le disque demande la 1 : l'écran de choix normal ; la connexion 2 mène au salon ;
- « auto » et « auto2 » (phase 497) : les deux connexions, ou la 2 seule ; un A sur ONLINE MODE, puis aucun appui jusqu'à la connexion.
Le jeu n'accepte les numéros que si le bloc 0xC0 porte la marque « SEGA » : il doit donc exister, même vide."""
import argparse
import struct
import sys

import enligne
import visite
from identite import m
from pilote import Panne, Partie
from visite import ECRAN_MENU, EN_LIGNE, MODE

FLASH, PARTITION, BLOC1, BLOC2, LIBRE = 0xA0200000, 0x1C000, 66, 72, 111      # blocs physiques de base-essai
NUMEROS, CHOISIE, TEMOIN = 0x8C472B0C, 0x8C472B00, 0x7777
MODES, ABSENT, FRAIS, CHOIX, EPISODE = 4, 6, 7, 14, 24                                     # écrans du menu


def programmer(p, o, octets):
    """Commande de programmation de la puce, octet par octet (ne peut que mettre des bits à 0)."""
    p.lua("local m = flycast.memory; " + " ".join(
        f"m.write8({FLASH + 0x5555}, 0xAA) m.write8({FLASH + 0x2AAA}, 0x55) m.write8({FLASH + 0x5555}, 0xA0) "
        f"m.write8({FLASH + o + i}, {v})" for i, v in enumerate(octets)))


def sans_connexion(p):
    """Détruit les deux connexions : sommes fausses, blocs ignorés."""
    for b in (BLOC1, BLOC2):
        programmer(p, PARTITION + b * 64, bytes(6 * 64))


def sans_connexion_1(p):
    """Écrit une copie plus récente du bloc 0xC0, valide mais sans identifiant ni numéro."""
    if p.lire(FLASH + PARTITION + LIBRE * 64, 64) != b"\xff" * 64:
        raise Panne("le bloc de flash prévu n'est pas libre")
    b = p.lire(FLASH + PARTITION + BLOC1 * 64, 10)             # numéro du bloc et marque SEGA
    b += bytes(52)
    programmer(p, PARTITION + LIBRE * 64, b + struct.pack("<H", m.flash_crc(b)))
    n = LIBRE - 1                                             # table des blocs pris, en fin de partition
    programmer(p, PARTITION + 255 * 64 + n // 8, [0xFF ^ 0x80 >> n % 8])


def reglees(p):
    """Connexions dont le jeu a lu le numéro."""
    return [n + 1 for n in (0, 1) if p.lire(NUMEROS + n * 3 * 0x1D, 1)[0]]


def arret(p, n=20):
    """Attend un écran stable (n fois 10 images) ou la sortie des menus ; rend l'écran, ou None."""
    avant, stable = None, 0
    for _ in range(400):
        p.images(10)
        if p.r32(MODE) != 2:
            return None
        x = p.r32(ECRAN_MENU)
        stable = stable + 1 if x == avant else 0
        avant = x
        if stable == n:
            return x
    raise Panne("menus instables")


def demarrer(p, changer):
    changer(p)
    p.images(60)
    p.accelerer()
    enligne.menu_mode(p)


def aucune(p):
    """Aucune connexion : rend les connexions lues et les écrans jusqu'au retour au choix du mode, puis joue hors ligne."""
    demarrer(p, sans_connexion)
    r = dict(lues=reglees(p), ecrans=[])
    p.bouton("A")
    r["ecrans"].append(arret(p))
    p.photo("aucune-1")
    p.bouton("UP", apres=15)                                  # « Yes »
    p.bouton("A")
    r["ecrans"].append(arret(p))
    p.photo("aucune-2")
    p.bouton("A")
    r["ecrans"].append(arret(p))
    p.bouton("DOWN", apres=20)
    p.bouton("A")
    if arret(p) == EPISODE:                                   # image avec l'épisode 2 : épisode 1
        p.bouton("A")
    visite.avance(p, 0)
    r["mode"], r["fautes"] = p.r32(MODE), p.fautes()[:5]
    return r


def deuxieme(p, aide=False):
    """Connexion 2 seule : rend les connexions lues, les écrans, la connexion choisie et le mode final (salon)."""
    demarrer(p, sans_connexion_1)
    r = dict(lues=reglees(p), ecrans=[])
    p.bouton("A")
    for _ in range(6):                                        # disque sans 157 : répond aux écrans d'avant
        e = arret(p)
        r["ecrans"].append(e)
        if e == CHOIX or not aide:
            break
        p.bouton("UP", apres=15)
        p.bouton("A")
    p.photo("deuxieme-choix")
    p.w32(CHOISIE, TEMOIN)
    p.bouton("A", apres=60)                                   # ligne 1, sans numéro : rien ne doit être choisi
    p.photo("deuxieme-refus")
    r["refus"] = arret(p) == CHOIX and p.r32(CHOISIE) == TEMOIN
    p.bouton("DOWN", apres=15)
    p.bouton("A", apres=60)
    p.photo("deuxieme-confirmation")
    for _ in range(4):                                        # « Is this ISP OK? » Yes, puis les règles sans 157
        if p.r32(MODE) != 2:
            break
        p.bouton("UP", apres=15)
        p.bouton("A")
        arret(p)
    enligne.attendre(p, lambda: p.r32(MODE) == EN_LIGNE and enligne.moi(p), "salon", avant=lambda: p.bouton("A"))
    r["choisie"], r["mode"] = p.r32(CHOISIE) + 1, p.r32(MODE)
    return r


def auto(p, changer):
    """Choix automatique : rend les connexions lues, les écrans, la connexion choisie et le mode, sans aucun appui entre ONLINE MODE et la connexion."""
    demarrer(p, changer)
    p.accelerer(False)
    r = dict(lues=reglees(p))
    p.w32(CHOISIE, TEMOIN)
    r["ecrans"] = enligne.connexion(p)
    r["choisie"], r["mode"] = p.r32(CHOISIE) + 1, p.r32(MODE)
    print(r, flush=True)
    enligne.attendre(p, lambda: enligne.moi(p), "salon", avant=lambda: p.bouton("A"))          # personnage, avis du serveur
    p.photo("auto-salon")
    r["fautes"] = p.fautes()[:5]
    return r


def jouer(gdi, nom, cas, ecran=98, coeurs="0-1", aide=False):
    with Partie(gdi, nom, ecran, coeurs, serveur=cas != "aucune") as p:
        try:
            if cas in ("auto", "auto2"):
                return auto(p, sans_connexion_1 if cas == "auto2" else lambda p: None)
            return aucune(p) if cas == "aucune" else deuxieme(p, aide)
        except Panne as e:
            if p.x.poll() is None:
                p.photo("panne")
            return dict(panne=str(e))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("cas", choices=("aucune", "deuxieme", "auto", "auto2"))
    ap.add_argument("--ecran", type=int, default=98)
    ap.add_argument("--coeurs", default="0-1")
    ap.add_argument("--sans-157", action="store_true")
    a = ap.parse_args()
    r = jouer(a.gdi, a.nom, a.cas, a.ecran, a.coeurs, a.sans_157)
    print(a.nom, r)
    sys.exit("panne" in r)


if __name__ == "__main__":
    main()
