"""Jeu en ligne contre un newserv local, sans accès à Internet (phase 160, lot 9).

python3 tests/jeu/enligne.py GDI NOM [--ecran 94] [--coeurs 0-1] [--sans-157] [--patch X.s] [--boss-tous]
python3 tests/jeu/enligne.py GDI NOM --annuler               B pendant la numérotation, puis hors ligne, puis en ligne

En ligne : connexion, partie en Hard (la fiche d'essai n'y a aucun progrès), Forêt 1, Dragon vaincu, retour en ville.
Puis console redémarrée hors ligne avec la même carte mémoire : ce qui a été gagné en ligne est-il là ? (phase 156)
Écrit resultat.json et des photos dans le dossier de la partie."""
import argparse
import json
import struct
import sys

import boss
import visite
from pilote import Panne, Partie
from visite import DIFF, ECRAN_MENU, EN_LIGNE, ETAGE, JOUEUR, MODE

SALON, DEMANDE, AIGUILLAGE, FICHE2 = 0x8C42C7E4, 0x8C42D640, 0x8C4809C0, 0x8C4EC4E4
ENTITES, NB_ENTITES, VT_DRAGON = 0x8C477D40, 0x8C478370, 0x8C26E2E8
POS, PV, PHASE, PLANCHER = 0x3C, 0x330, 0x30A, 0x69E          # TObjBase, TObjMotion, TBoss1Dragon
APPARITION = 0x5BC                                           # TObjPlayer, bloc +0x5B8 : 0 caché, 1 fondu, 2 apparu
EMPLACEMENT = 0x8C428D48                                     # local_slot
VT_TELEPORTEUR, ZONES_OUVERTES = 0x8C280AEC, 0x8C4F3660     # TObjCityMainWarp, main_warp_unlocked
HARD, FORET1, DRAGON = 1, 1, 11
TOUR_MODEM, TOUR_FAUX, TOUR_VRAI = 0x8C3EDD24, 515396, 549756  # _osifGet10msCount : tour de la minuterie 0, en 10 ms (doc 614 §6)
RESULTAT, ANNULE = 0x8C4E8D80, 0xC                           # online_network_start_result ; 0 connecté, 0xC annulé par B


def menu_mode(p):
    """Titre, personnage, jusqu'au choix en ligne / hors ligne."""
    visite.titre(p)
    while p.r32(ECRAN_MENU) != 4:
        p.images(60)
        if p.r32(ECRAN_MENU) != 4:
            p.bouton("A")
    p.images(60)


def horloge_modem(p):
    """Bancs seulement, l'image n'est pas changée : sans elle, l'horloge du modem recule après 91 min 37 s et le serveur coupe la console."""
    if p.r32(TOUR_MODEM) == TOUR_FAUX:
        p.w32(TOUR_MODEM, TOUR_VRAI)


def connexion(p, aide=False):
    """Valide ONLINE MODE, puis plus rien (phase 157 ; aide : répond aux écrans) ; rend les écrans traversés."""
    horloge_modem(p)
    p.bouton("A", apres=0)
    vus, avant, stable = [], None, 0
    for _ in range(1500):
        p.images(4)
        x = p.r32(MODE), p.r32(ECRAN_MENU)
        if x not in vus:
            vus.append(x)
        if x[0] == EN_LIGNE:
            return vus
        stable = stable + 1 if x == avant else 0                # attend que la fenêtre soit ouverte, sinon « No »
        avant = x
        if aide and x[0] == 2 and stable % 40 == 39:
            if x[1] != 4:                                     # 4 = ONLINE / OFFLINE, déjà sur ONLINE
                p.bouton("UP", apres=15)                      # « Yes » : le curseur est sur « No »
            p.bouton("A")
    raise Panne(f"pas de connexion : {vus}")


def attendre(p, cond, quoi, n=60, avant=None):
    for _ in range(n):
        if cond():
            return
        if avant:
            avant()
        p.images(60)
    raise Panne("attente trop longue : " + quoi)


def boutons(p, *noms):
    for b in noms:
        p.bouton(b)
        p.images(8)


def moi(p):
    """Le joueur de cette console : player_array[local_slot]."""
    return p.r32(JOUEUR + 4 * p.r32(EMPLACEMENT))


def au_comptoir(p):
    """Du salon au comptoir des équipes : avance jusqu'à buter dessus."""
    attendre(p, lambda: moi(p), "salon", avant=lambda: p.bouton("A"))
    p.images(240)
    lieu = lambda: struct.unpack("<3f", p.lire(moi(p) + POS, 12))
    p.touche("keydown", "i")                                  # stick vers le haut
    p.images(30)
    for _ in range(30):
        avant = lieu()
        p.images(10)
        if sum((x - y) ** 2 for x, y in zip(avant, lieu())) < 0.5:
            break
    p.touche("keyup", "i")
    p.images(20)


def creer_partie(p):
    """Du salon au comptoir, « Create a TEAM », nom A, difficulté Hard."""
    au_comptoir(p)
    for b in ("A", "A", "DOWN", "A", "A", "A"):               # comptoir, équipe, créer, Ver.2, nom
        p.bouton(b)
        p.images(70 if b == "A" else 15)
    boutons(p, "A", *["DOWN"] * 5, "RIGHT", "RIGHT", "A")     # lettre A, puis Enter
    p.images(40)
    boutons(p, "UP", "UP", "A")
    p.images(40)
    boutons(p, "DOWN", "A")
    p.images(40)
    p.photo("1-equipe")
    boutons(p, "DOWN", "A")
    attendre(p, lambda: p.r32(ETAGE) == 0 and p.r32(JOUEUR) and p.r32(DIFF) == HARD, "partie créée")
    p.images(240)


def apparu(p):
    """Attend la fin de l'apparition du joueur (état 2, +0x5BC). À appeler avant d'écrire son étage : le jeu n'affiche qu'un joueur de l'étage courant."""
    attendre(p, lambda: p.r32(moi(p) + APPARITION) == 2, "joueur apparu")


def aller(p, etage, n=240):
    """Change d'étage comme les téléporteurs : area_dispatch, puis floor_change_request. Le joueur doit être apparu (état 2, +0x5BC) :
    parti pendant le fondu de son apparition (état 1, 20 images), il reste caché et sans action à l'arrivée (8C03C180, code d'origine, doc 576)."""
    apparu(p)
    p.lua(f"local m=flycast.memory; m.write32({AIGUILLAGE + 12},{etage}); m.write32({AIGUILLAGE + 24},0); m.write32({DEMANDE},1)")
    attendre(p, lambda: p.r32(ETAGE) == etage and not p.r32(DEMANDE) and moi(p), f"étage {etage}")
    p.images(n)


def drapeaux(p, diff=HARD):
    """Drapeaux de quête de la fiche hors ligne (char_file_part2 + 0x44)."""
    b = p.lire(p.r32(FICHE2) + 0x44 + diff * 0x80, 0x80)
    return [i for i in range(0x400) if b[i >> 3] >> (7 - (i & 7)) & 1]


def vaincre_dragon(p):
    """Baisse ses points de vie à 1, puis le frappe : la mort suit le code du jeu."""
    u16 = lambda a: struct.unpack("<H", p.lire(a, 2))[0]
    f32 = lambda x: struct.unpack("<I", struct.pack("<f", x))[0]
    dr = next(q for q in (p.r32(ENTITES + 4 * i) for i in range(p.r32(NB_ENTITES))) if q and p.r32(q + 0x18) == VT_DRAGON)
    for _ in range(60):
        p.lua(f"local m=flycast.memory; if m.read16({dr + PV})>1 then m.write16({dr + PV},1) end; m.write16({dr + PLANCHER},0)")
        x, _y, z = struct.unpack("<3f", p.lire(dr + POS, 12))
        j = p.r32(JOUEUR)
        p.w32(j + POS, f32(x - 10))
        p.w32(j + POS + 8, f32(z - 10))
        for _k in range(3):
            p.bouton("A")
            p.images(16)
        if u16(dr + PHASE) == 0x15:
            attendre(p, lambda: u16(dr + PHASE) == 0x16, "mort du Dragon")
            p.images(120)
            return
    raise Panne("Dragon toujours debout")


def vaincre_tous(p):
    """De Rol Le, Vol Opt et Dark Falz après le Dragon, par boss.combat ; retour en ville entre chaque, comme en jeu."""
    r = {}
    for z in (12, 13, 14):
        aller(p, z, 60)
        n, etats = boss.combat(p, z, HARD)
        r[visite.NOMS[z]] = etats
        p.images(300)
        if p.r32(MODE) != EN_LIGNE:
            raise Panne(f"après {visite.NOMS[z]} : mode {p.r32(MODE)}")
        if z != 14:
            aller(p, 0)
    return r


def annuler(p, essais=2, aide=False):
    """ONLINE MODE, B pendant la numérotation : retour aux menus, sans nouvel appel ; rend (résultat de la
    numérotation, mode 15 s après) à chaque fois. Puis ONLINE MODE sans rien annuler : le salon doit s'ouvrir."""
    r = []
    for _ in range(essais):
        menu_mode(p)
        p.w32(RESULTAT, 0xFFFF)
        connexion(p, aide)
        p.photo(f"annuler-{len(r) + 1}-appel")
        for _k in range(40):
            p.bouton("B")
            if p.r32(RESULTAT) != 0xFFFF:
                break
        attendre(p, lambda: p.r32(MODE) != EN_LIGNE, "sortie du mode en ligne")
        r.append(p.r32(RESULTAT))
        for _k in range(15):                                  # 15 s : rien ne rappelle tout seul
            p.images(60)
            if p.r32(MODE) in (31, EN_LIGNE):
                raise Panne("nouvel appel sans demande")
        r[-1] = r[-1], p.r32(MODE)
        p.photo(f"annuler-{len(r)}-apres")
    menu_mode(p)
    connexion(p, aide)
    attendre(p, lambda: moi(p), "salon", avant=lambda: p.bouton("A"))
    r.append((p.r32(RESULTAT), p.r32(MODE)))
    return r


def teleporteur(p):
    """Hors ligne, en ville : monte sur le téléporteur principal et rend les zones proposées (bits de main_warp_unlocked)."""
    attendre(p, lambda: p.r32(JOUEUR), "ville")
    for _ in range(45):                                       # discours du Principal
        p.bouton("A")
        p.images(25)
    o = int(p.lua(f"""for a = 0x8C600000, 0x8CFFFFE0, 32 do
        if flycast.memory.read32(a + 0x18) == {VT_TELEPORTEUR} then return a end
        if flycast.memory.read32(a + 0x08) == {VT_TELEPORTEUR} then return a - 16 end end return 0"""))
    if not o:
        raise Panne("téléporteur introuvable")
    p.w32(ZONES_OUVERTES, 0)
    b = p.lire(o + POS, 12)
    j = p.r32(JOUEUR)
    for k in (0, 2):
        p.w32(j + POS + 4 * k, struct.unpack_from("<I", b, 4 * k)[0])
    p.images(90)
    return [i + 1 for i in range(10) if p.r32(ZONES_OUVERTES) >> i & 1]


def jouer(gdi, nom, ecran=94, coeurs="0-1", sans_157=False, patch=None, tous=False):
    """L'essai entier ; rend les drapeaux de la fiche à chaque étape, et « panne » si quelque chose a échoué."""
    r = {}
    try:
        with Partie(gdi, nom, ecran, coeurs, serveur=True, patch=patch) as p:
            p.images(60)
            p.accelerer()
            menu_mode(p)
            p.accelerer(False)
            r["avant"] = drapeaux(p)
            r["ecrans"] = connexion(p, sans_157)
            creer_partie(p)
            aller(p, FORET1)
            r["foret"] = drapeaux(p)
            aller(p, DRAGON, 400)
            vaincre_dragon(p)
            p.photo("2-dragon")
            r["dragon"] = drapeaux(p)
            if tous:
                r["boss"] = vaincre_tous(p)
                p.photo("2-falz")
            aller(p, 0)
            r["retour"] = drapeaux(p)
            d = p.d
        with Partie(gdi, nom + "-hl", ecran, coeurs, vmu=d / "data/flycast/MK-51193_vmu_save_A1.bin") as p:
            p.images(60)
            p.accelerer()
            visite.demarrer(p)
            r["hors_ligne"] = drapeaux(p)
            visite.visiter(p, 0, HARD)
            r["zones"] = teleporteur(p)
            p.photo("3-teleporteur")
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
    ap.add_argument("--sans-157", action="store_true", help="disque sans connexion rapide : valide les écrans un à un")
    ap.add_argument("--boss-tous", action="store_true", help="aussi De Rol Le, Vol Opt et Dark Falz")
    ap.add_argument("--annuler", action="store_true", help="seulement l'annulation de la numérotation")
    ap.add_argument("--patch", help="patch newserv (.s) envoyé à la connexion")
    a = ap.parse_args()
    if a.annuler:
        with Partie(a.gdi, a.nom, a.ecran, a.coeurs, serveur=True) as p:
            p.images(60)
            try:
                print(annuler(p, aide=a.sans_157))
            except Panne as e:
                p.photo("panne")
                sys.exit(f"PANNE {e}")
        return
    r = jouer(a.gdi, a.nom, a.ecran, a.coeurs, a.sans_157, a.patch, a.boss_tous)
    for k, v in r.items():
        print(f"{k:11}", [hex(x) for x in v] if k not in ("ecrans", "panne", "boss") else v)
    sys.exit("panne" in r)


if __name__ == "__main__":
    main()
