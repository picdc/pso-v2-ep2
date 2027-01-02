"""Phase 500 (docs/dc/646) : gel vu sur une vraie console. En ligne, quête 5-1 (q9421), trois PNJ recrutés au guichet ; mort du joueur, réanimation par
un PNJ, paralysie, puis menu Start, sac d'objets. Flycast strict.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/gel500.py IMAGE.gdi NOM [--scenes S1,S2…] [--ta] [--coeurs 0] [--sortie F.json]

Forcé : joueur posé près d'une Lily, PV à 1 puis à 0 (la mort suit le code du jeu), paralysie par la méthode du jeu (sauf « naturelle »).
Forcé aussi : les PNJ amenés avec le joueur.
Naturel : la réanimation par le PNJ, le menu (touches de la manette), les monstres et les PNJ.
Scènes : type-paralysie, avec type parmi
  apres     menu ouvert après la réanimation et la paralysie (le récit)
  tot       paralysie et Start dès que le joueur n'est plus mort
  pendant   Start dès la mort, fenêtre « retour en ville » ouverte ; le sac reste ouvert pendant la réanimation
  para      paralysé d'abord, puis tué, puis ranimé, puis menu
  sans      paralysie et menu, sans mort (témoin)
et paralysie : forcee, naturelle (la Lily doit toucher), aucune."""
import argparse
import json
import math
import os
import pathlib
import random
import struct
import sys
import tempfile

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parents[1]
sys.path[:0] = [str(ICI), str(REPO / "tools"), str(REPO / "tools" / "dc")]
import appel_local as L  # noqa: E402
import banc_gc_dc as B  # noqa: E402
import campagne as C  # noqa: E402
import enligne  # noqa: E402
import deux346 as D  # noqa: E402
import guichet406 as G  # noqa: E402
import piege  # noqa: E402
import pilote  # noqa: E402
import quatre370 as Q  # noqa: E402
import quete453 as K  # noqa: E402
import sonde370 as S  # noqa: E402
import ta340 as TA  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from echange427 import MOV2A, VERSION, objet  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from quete390 import entites, nom  # noqa: E402
from tour416 import taches  # noqa: E402

PV, PVMAX, PHASE, DRAPEAUX, ETAT, FENETRE = 0x330, 0x198, 0x30A, 0x34, 0x2C0, 0x508
MORT, PARALYSE = 0x800, 2
INFLIGE = 0x8C046AD8                                       # TObjAction_inflict_paralysis
MENU, TRAME = 0x8C4EC8E0, 0x8C58D144                       # window_main_menu ; entrée de njWaitVSync
PARTIE1 = 0x8C4EC4E0                                       # char_file_part1
MESETA = 54321                                             # lâchés à la mort (8C023950) par une file : player_flags & 2 tant qu'elle n'est pas vide
LILY = "TObjEneRe2Flower"


def preparer(p, niveau):
    p.images(60)
    p.accelerer()
    enligne.menu_mode(p)
    p.accelerer(False)
    p.lua(f"flycast.memory.write16({VERSION}, {MOV2A})")
    f = C.fiche(p)
    C.classe(f, "HUmar")
    C.niveau_exp(p, f, niveau)
    C.meseta(f, MESETA)
    C.niveau(f, niveau, atp=600, ata=300, hp=600, dfp=200)
    C.objets(f, [(objet("000100"), b"", True), *((objet(x, n)) for x, n in SAC)])
    C.poser_fiche(p, f)
    enligne.connexion(p, aide=True)
    piege.poser(p)
    S.poser(p)
    if Q.CODE_TA:
        Q.poser_ta(p)


# monomate, dimate, trimate, monofluide, antidote, antiparalysie, soleil, lune, étoile, télépipe, Photon Drop (pile de 99, doc 515)
SAC = [("030000", 10), ("030001", 10), ("030002", 10), ("030100", 10), ("030600", 10), ("030601", 10), ("030300", 1), ("030400", 10), ("030500", 10),
       ("030700", 10), ("031000", 99)]


def joueur(p):
    j = enligne.moi(p)
    m = p.r32(MENU)
    return dict(pv=C.s16(p, j + PV), phase=C.u16(p, j + PHASE), drapeaux=hex(p.r32(j + DRAPEAUX)), etat=hex(p.r32(j + ETAT)), tache=hex(p.r32(j + FENETRE)),
                menu=hex(p.r32(m + 0x20)), retour=hex(p.r32(j + 0x350)),
                meseta=p.r32(j + 0xC20), file=p.r32(p.r32(j + 0xBC8) + 0x24))


def vivante(p):
    """La boucle du jeu tourne-t-elle ? None, ou ce qui l'arrête."""
    a = p.r32(TRAME)
    p.images(120)
    x = piege.lu(p)
    if x:
        return dict(exception=x)
    return None if p.r32(TRAME) != a else dict(boucle=True)


def controle(p, r, quoi):
    x = vivante(p)
    e = dict(quoi=quoi, **(x or joueur(p)))
    if Q.CODE_TA and not x:                                # pic du volume rangé par le TA depuis le contrôle d'avant (part de 0x10F700)
        v = struct.unpack("<176I", p.lire(TA.ETAT, 0x2C0))
        e["ta"] = round(v[0x268 // 4] / TA.TA, 3)
        p.w32(TA.ETAT + 0xC, 1)
    r["suivi"].append(e)
    print("      ", e if not x else (quoi, "GEL", str(x)[:1500]), flush=True)
    if x:
        p.photo(f"GEL-{quoi}")
        raise Panne(f"GEL : {quoi}")
    return e


def jusque(p, cond, n=900, pas=10, chaque=None):
    for k in range(n // pas):
        if cond():
            return k * pas
        if chaque:
            chaque()
        p.images(pas)
    return None


# d'un seul coup en Lua : une lecture par entité prend une image chacune, trop long pour une boucle
LUA_LILYS = """local m, t = flycast.memory, {}
  for k = 0, math.min(m.read32(%d), 600) - 1 do local o = m.read32(%d + 4 * k)
    if o >= 0x8C010000 and o < 0x8D000000 then local a, ok = m.read32(o), true
      if a >= 0x8C010000 and a < 0x8D000000 then
        for i, c in ipairs({string.byte("%s", 1, -1)}) do if m.read8(a + i - 1) ~= c then ok = false break end end
        local pv = m.read16(o + %d) if pv >= 0x8000 then pv = 0 end
        if ok and pv > 0 then t[#t + 1] = o end end end end
""" % (B.DC_NB, B.DC_ENTITES, LILY, PV)


def lilys(p):
    """[(objet, position)] des Lilys vivantes."""
    v = p.lua(LUA_LILYS + "  for i, o in ipairs(t) do t[i] = string.format('%x', o) end return table.concat(t, ' ')")
    return [(o, struct.unpack("<3f", p.lire(o + 0x3C, 12))) for o in (int(x, 16) for x in v.split())]


def garder_lilys(p):
    p.lua(LUA_LILYS + f"  for _, o in ipairs(t) do m.write16(o + {PV}, m.read16(o + {PVMAX})) end return ''")


def equipe(p):
    return [x for x in (p.r32(enligne.JOUEUR + 4 * k) for k in range(4)) if x]


def placer(p, x, y, z):
    """Le joueur et ses PNJ : sans eux, ils restent derrière les portes fermées et personne ne le ranime."""
    j = enligne.moi(p)
    for k, o in enumerate([j, *(x for x in equipe(p) if x != j)]):
        for a in (D.POS, D.AVANT):
            L.ecrire(p, o + a, struct.pack("<3f", x + (0, 12, -12, 0)[k], y, z + (0, 6, 6, 14)[k]))


def pnj(p):
    """[(distance au joueur, PV, phase, drapeaux)]"""
    j = enligne.moi(p)
    lieu = lambda o: struct.unpack("<3f", p.lire(o + D.POS, 12))  # noqa: E731
    return [(round(math.dist(lieu(o), lieu(j))), C.s16(p, o + PV), C.u16(p, o + PHASE), hex(p.r32(o + DRAPEAUX))) for o in equipe(p) if o != j]


def trouver(p):
    """Une Lily sortie : chaque déclencheur de vague de l'étage, jusqu'à en voir une."""
    v = lilys(p)
    for o in [] if v else taches(p, "EvtCollision"):
        pt = struct.unpack("<3f", p.lire(o + 0x3C, 12))
        placer(p, *pt)
        p.images(150)
        C.w16(p, enligne.moi(p) + PV, C.s16(p, enligne.moi(p) + PVMAX))
        v = lilys(p)
        print("      déclencheur", [round(x) for x in pt], sorted({nom(p, e) for e in entites(p)}), flush=True)
        if v:
            break
    if not v:
        raise Panne("aucune Lily")
    return v[0]


def mort(p):
    return bool(p.r32(enligne.moi(p) + DRAPEAUX) & MORT)


def paralyse(p):
    return bool(p.r32(enligne.moi(p) + DRAPEAUX) & PARALYSE)


def mourir(p):
    C.w16(p, enligne.moi(p) + PV, 0)
    return jusque(p, lambda: mort(p), 600)


def paralyser(p, mode):
    if mode == "aucune":
        return None
    if mode == "forcee":
        L.appeler(p, INFLIGE, enligne.moi(p))
        p.images(4)
        return paralyse(p)
    j = enligne.moi(p)
    return jusque(p, lambda: paralyse(p), 5400, 10, lambda: (C.w16(p, j + PV, C.s16(p, j + PVMAX)), garder_lilys(p)))


def sac(p, r, nom, utiliser=True):
    """Start, « Item pack », « Use item », parcourt la liste, prend l'antiparalysie, ferme."""
    for k, (b, n) in enumerate((("START", 30), ("A", 30), ("DOWN", 15), ("A", 60))):
        p.bouton(b, apres=n)
        essais = 0
        while b == "START" and not p.r32(p.r32(MENU) + 0x20) & 1 and essais < 40:      # ignoré tant que le joueur se relève
            p.bouton(b, apres=6)
            essais += 1
        if essais:
            r["suivi"].append(dict(quoi="Start ignoré", fois=essais))
        p.photo(f"{nom}-menu{k}")
        controle(p, r, f"menu-{k}-{b}")
    for k in range(13):
        p.bouton("DOWN", apres=12)
    p.photo(f"{nom}-bas")
    controle(p, r, "liste parcourue")
    if utiliser:
        for k in range(7):                                # au hasard de la ligne où l'on est : ouvrir, utiliser
            p.bouton("UP", apres=12)
        for k in range(3):
            p.bouton("A", apres=40)
            p.photo(f"{nom}-objet{k}")
            controle(p, r, f"objet-{k}")


def fermer(p, r):
    for _ in range(8):
        if not p.r32(p.r32(MENU) + 0x20) & 1:
            break
        p.bouton("B", apres=40)
    controle(p, r, "fermé")


def scene(p, nom, r, rang):
    quand, para = nom.split("-")
    x = dict(scene=nom, suivi=[])
    r["scenes"].append(x)
    o, (a, b, c) = trouver(p)
    placer(p, a + 25, b, c + 25)
    C.w16(p, enligne.moi(p) + PV, C.s16(p, enligne.moi(p) + PVMAX))
    p.images(60)
    controle(p, x, "début")
    x["pnj"] = pnj(p)
    print("       PNJ", x["pnj"], flush=True)
    f = f"{rang:02}-{nom}"
    if quand == "para":
        x["paralyse"] = paralyser(p, para)
        controle(p, x, "paralysé")
    if quand != "sans":
        x["mort"] = mourir(p)
        p.photo(f"{f}-mort")
        if quand == "pendant":
            jusque(p, lambda: p.r32(enligne.moi(p) + FENETRE), 600, 5)
            sac(p, x, f, False)
        x["ranime"] = jusque(p, lambda: not mort(p), 2400, 5)
        p.photo(f"{f}-ranime")
        print("       ranimé après", x["ranime"], "images ; PNJ", pnj(p), flush=True)
        if x["ranime"] is None:
            raise Panne("pas ranimé")
        if quand != "tot":
            p.images(150)
            controle(p, x, "ranimé")
    if quand not in ("para",):
        x["paralyse"] = paralyser(p, para)
        if quand != "tot":
            controle(p, x, "paralysé")
    if quand == "pendant":
        fermer(p, x)
    sac(p, x, f)
    controle(p, x, "fin du sac")
    fermer(p, x)
    p.images(600)
    controle(p, x, "après")
    x["memoire"] = S.creux(p)
    x["fautes"] = p.fautes()
    x["ok"] = True
    print("   scène", nom, {k: x[k] for k in ("mort", "ranime", "paralyse", "memoire", "fautes") if k in x}, flush=True)


def hasard(p, r, n, graine):
    """n cycles : mort naturelle hâtée (PV à 1, le prochain coup tue), réanimation par un PNJ, paralysie par la Lily gardée en vie, sac ouvert à un
    moment tiré au sort, touches au hasard dans le menu. Un relevé par cycle."""
    al = random.Random(graine)
    o, (a, b, c) = trouver(p)
    x = dict(scene=f"hasard-{graine}", suivi=[], cycles=[])
    r["scenes"].append(x)
    for k in range(n):
        v = lilys(p)
        if not v:
            o, (a, b, c) = trouver(p)
        else:
            o, (a, b, c) = v[0]
        for e in equipe(p):
            C.w16(p, e + PV, C.s16(p, e + PVMAX))
        placer(p, a + al.choice((-1, 1)) * al.randint(12, 40), b, c + al.choice((-1, 1)) * al.randint(12, 40))
        tenir = lambda: garder_lilys(p)  # noqa: E731
        y = dict(cycle=k)
        p.w32(enligne.moi(p) + 0xC20, MESETA)
        C.w16(p, enligne.moi(p) + PV, 1)
        y["mort"] = jusque(p, lambda: mort(p), 1200, 10, tenir)
        if y["mort"] is None:
            mourir(p)
            y["forcee"] = True
        y["lache"] = jusque(p, lambda: joueur(p)["meseta"] == 0, 300, 5)
        y["file_vide"] = jusque(p, lambda: joueur(p)["file"] == 0 and not p.r32(enligne.moi(p) + 0x350) & 2, 900, 5)
        y["ranime"] = jusque(p, lambda: not mort(p), 2400, 10)
        if y["ranime"] is None:
            y["pnj"] = pnj(p)
            L.appeler(p, 0x8C027910, enligne.moi(p))           # Player_revive : pour continuer les cycles
        C.w16(p, enligne.moi(p) + PV, C.s16(p, enligne.moi(p) + PVMAX))
        y["paralyse"] = jusque(p, lambda: paralyse(p), 900, 10, tenir) if al.random() < 0.7 else None
        if y["paralyse"] is None and al.random() < 0.7:
            y["infligee"] = paralyser(p, "forcee")
        p.images(al.randint(0, 40))
        for _ in range(40):
            if p.r32(p.r32(MENU) + 0x20) & 1:
                break
            p.bouton("START", apres=6)
        y["menu"] = hex(p.r32(p.r32(MENU) + 0x20))
        p.bouton("A", apres=al.randint(5, 30))
        for _ in range(al.choice((0, 1, 1, 1, 2))):
            p.bouton("DOWN", apres=al.randint(3, 15))
        p.bouton("A", apres=al.randint(5, 60))
        for _ in range(al.randint(4, 30)):
            p.bouton(al.choice(("DOWN", "DOWN", "DOWN", "UP", "A", "B")), apres=al.randint(2, 20))
        if k % 5 == 0:
            p.photo(f"hasard-{k:02}")
        x["suivi"] = []
        y["fin"] = controle(p, x, f"cycle {k}")
        y["pnj"] = pnj(p)
        fermer(p, x)
        x["cycles"].append(y)
        print("     ", {i: j for i, j in y.items() if i != "fin"}, flush=True)
    x["memoire"], x["fautes"] = S.creux(p), p.fautes()
    print("   endurance", n, "cycles", x["memoire"], x["fautes"], flush=True)


def accessoires(p, r, liste, fichier):
    """Réponses faussées d'un accessoire (Flycast de la phase 500, tests/jeu/flycast_strict/maple500.py) : pour chacune, coups, mort, réanimation, paralysie, sac."""
    f2 = p.r32(enligne.FICHE2)
    p.w32(f2 + 0x10, p.r32(f2 + 0x10) & ~8)
    x = dict(scene="accessoires", suivi=[], essais=[])
    r["scenes"].append(x)
    for g in liste:
        x["suivi"] = []
        y = dict(faute=g)
        x["essais"].append(y)
        v = lilys(p)
        a, b, c = v[0][1] if v else trouver(p)[1]
        placer(p, a + 25, b, c + 25)
        C.w16(p, enligne.moi(p) + PV, C.s16(p, enligne.moi(p) + PVMAX))
        fichier.write_text(g.replace("+", "\n").replace(",", " ") + "\n" if g != "sain" else "")
        print("    faute", g, flush=True)
        try:
            jusque(p, lambda: False, 200, 10, lambda: garder_lilys(p))
            controle(p, x, "sous les coups")
            mourir(p)
            y["ranime"] = jusque(p, lambda: not mort(p), 1500, 10)
            controle(p, x, "réanimé")
            y["paralyse"] = paralyser(p, "forcee")
            for _ in range(40):
                if p.r32(p.r32(MENU) + 0x20) & 1:
                    break
                p.bouton("START", apres=6)
            for b_, n in (("A", 30), ("DOWN", 15), ("A", 60), *[("DOWN", 8)] * 12):
                p.bouton(b_, apres=n)
            y["fin"] = controle(p, x, "sac ouvert")
            fichier.write_text("")
            fermer(p, x)
            y["bilan"] = "pas de gel"
        except Panne as e:
            y["bilan"] = str(e)[:300]
            print("    ", y, flush=True)
            fichier.write_text("")
            p.images(300)
            y["reprise"] = vivante(p) is None                  # le jeu repart-il quand l'accessoire répond de nouveau bien ?
            print("     repart après :", y["reprise"], flush=True)
            if not y["reprise"]:
                raise
        print("    ", y["faute"], y["bilan"], y.get("fin", {}).get("menu"), flush=True)
    x["memoire"], x["fautes"] = S.creux(p), p.fautes()


VIBRE, OPTION = 0x8C191A6C, 0x8C209C3C                     # vibration_play_pattern ; char_options_has_flag
SON_JOUE, SON_ACTIF, SON_NOMS = 0x8C4E5C90, 0x8C4E5C94, 0x8C4E5D90       # bgm_playing, bgm_active_adxt, snd_bgm_names
CODE = 0x8C1A9E4C                                          # option_window_preview_jump_pack : ne sert qu'à l'écran des options, place pour ARRETS
ARRETS = {"exception": (0xFFFD,), "boucle": (0xAFFE, 9),   # instruction illégale ; bra sur soi
          "boucle-sans-interruptions": (0x0102, 0xE00F, 0x4008, 0x4008, 0x210B, 0x410E, 0xAFFE, 9)}      # SR.IMASK = 15, puis bra sur soi


def vibreur(p, r, liste, fichier):
    """Vibration forcée par la fonction du jeu (motif 1, celui d'un coup majeur) pendant chaque réponse faussée, sac ouvert."""
    f2 = p.r32(enligne.FICHE2)
    p.w32(f2 + 0x10, p.r32(f2 + 0x10) & ~8)                # la fiche des bancs coupe la vibration
    x = dict(scene="vibreur", suivi=[], essais=[], option_coupee=L.appeler(p, OPTION, 8))
    r["scenes"].append(x)
    print("   option « pas de vibration » :", x["option_coupee"], flush=True)
    for _ in range(40):
        if p.r32(p.r32(MENU) + 0x20) & 1:
            break
        p.bouton("START", apres=6)
    for g in liste:
        fichier.write_text(g.replace("+", "\n").replace(",", " ") + "\n" if g != "sain" else "")
        n = len(journal_maple())
        try:
            for k in range(4):
                L.appeler(p, VIBRE, 1)
                p.images(20)
            controle(p, x, "vibreur " + g)
            b = "pas de gel"
        except Panne as e:
            b = str(e)[:300]
        x["essais"].append(dict(faute=g, bilan=b, commandes=[z for z in journal_maple()[n:] if " port1 " in z][:6]))
        print("    ", x["essais"][-1], flush=True)
        fichier.write_text("")
        if b != "pas de gel":
            raise Panne(b)
        p.images(60)
    x["fautes"] = p.fautes()


def journal_maple():
    return pathlib.Path(os.environ["PSO_MAPLE_JOURNAL"]).read_text().splitlines()


def arret(p, r, genre):
    """Arrêt voulu, pour connaître sa signature : le son continue-t-il ? (PSO_SON, dixièmes de seconde de jeu)"""
    son = pathlib.Path(os.environ["PSO_SON"])
    trouver(p)
    p.lua(f"for i, c in ipairs({{string.byte('r_n.adx', 1, -1)}}) do flycast.memory.write8({CODE + 0x3F} + i, c) end flycast.memory.write8({CODE + 0x47}, 0)")
    L.appeler(p, 0x8C06084C, 0)                             # balances à 0 : la fiche des bancs est à -30
    L.appeler(p, 0x8C060894, 0)
    L.appeler(p, 0x8C100798, CODE + 0x40)                   # snd_play_bgm : la quête 421 ne lance pas de musique à cet étage
    for _ in range(20):
        C.w16(p, enligne.moi(p) + PV, C.s16(p, enligne.moi(p) + PVMAX))
        p.images(120)
        if min([int(z.split()[1]) for z in son.read_text().splitlines()][-20:]) > 300:
            break
    avant = [int(z.split()[1]) for z in son.read_text().splitlines()][-50:]
    n = len(son.read_text().splitlines())
    for i, v in enumerate(ARRETS[genre]):
        p.w16(CODE + 2 * i, v) if hasattr(p, "w16") else p.lua(f"flycast.memory.write16({CODE + 2 * i}, {v})")
    try:
        L.appeler(p, CODE, delai=60)
    except (Panne, RuntimeError) as e:
        print("   appel sans retour (voulu) :", str(e)[:80], flush=True)
    p.images(1200)
    apres = [int(z.split()[1]) for z in son.read_text().splitlines()][n:]
    x = dict(scene="arret-" + genre, avant=avant, apres=apres, boucle=p.r32(TRAME), piege=piege.lu(p))
    p.photo("arret")
    x["tourne"] = p.r32(TRAME) != x["boucle"]
    r["scenes"].append(x)
    print("   ", genre, "avant", avant[-20:], "après", apres[::10], "jeu tourne", x["tourne"], "piège", str(x["piege"])[:200], flush=True)


def etat_son(p, r):
    """Variables du son et niveau sortant, tout de suite puis pendant que le joueur avance dans l'étage."""
    son = pathlib.Path(os.environ["PSO_SON"])
    x = dict(scene="son", releves=[])
    r["scenes"].append(x)

    def releve(quoi):
        p.images(300)
        v = [int(z.split()[1]) for z in son.read_text().splitlines()][-40:]
        y = dict(quoi=quoi, niveau=max(v), mots={hex(a): p.r32(a) for a in range(0x8C478540, 0x8C478580, 4)}, lecture=p.r32(SON_JOUE), actif=p.r32(SON_ACTIF),
                 noms=p.lire(SON_NOMS, 64).split(b"\0")[0].decode("latin1"))
        x["releves"].append(y)
        print("   ", y, flush=True)
    releve("arrivée")
    trouver(p)
    releve("près d'une Lily")
    L.appeler(p, 0x8C0609BC)                                # snd_apply_bgm_volume : remet l'écart à 0
    L.appeler(p, 0x8C060A08)                                # snd_reset_se_volume_offset
    releve("volumes remis")
    L.appeler(p, 0x8C06084C, 0)
    L.appeler(p, 0x8C060894, 0)
    releve("balances à 0")
    print("fautes", p.fautes(), flush=True)


def parler(p, ici):
    """guichet406.parler, au comptoir où la quête a été prise : au Labo, la consigne porte le même nom de classe."""
    import tour416
    g = min((o for o in entites(p) if "Cloakroom" in nom(p, o)),
            key=lambda o: sum((a - b) ** 2 for a, b in zip(struct.unpack("<3f", p.lire(o + tour416.POS, 12)), ici)))
    tour416.devant(p, g)
    p.bouton("A", apres=60)
    enligne.attendre(p, lambda: p.r32(G.SEQUENCE), "guichet ouvert", 10)
    p.images(150)
    p.bouton("A", apres=150)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--scenes", default="sans-forcee,apres-forcee,tot-forcee,pendant-forcee,para-forcee,apres-naturelle")
    ap.add_argument("--niveau", type=int, default=60)
    ap.add_argument("--coeurs", default="0")
    ap.add_argument("--sortie", type=pathlib.Path)
    ap.add_argument("--hasard", type=int, default=0, help="N cycles d'endurance à la place des scènes")
    ap.add_argument("--graine", type=int, default=1)
    ap.add_argument("--vibreur", action="store_true", help="manette avec une carte mémoire et un vibreur (les bancs ont deux cartes mémoire)")
    ap.add_argument("--accessoires", help="réponses faussées, « port,commande,genre,valeur » séparées par ; (+ pour en cumuler) ou « sain »")
    ap.add_argument("--son", action="store_true", help="état du son à l'étage 1")
    ap.add_argument("--vibre", help="vibration forcée sous les mêmes réponses faussées")
    ap.add_argument("--arret", choices=ARRETS, help="arrête le jeu exprès et mesure le son")
    ap.add_argument("--ta", action="store_true", help="pic du TA à chaque étape (Flycast à 32 Mo)")
    o = ap.parse_args()
    if o.vibreur:
        pilote.CFG += "[input]\ndevice1 = 0\ndevice1.1 = 1\ndevice1.2 = 3\n"
    if o.ta:
        with tempfile.TemporaryDirectory() as d:
            Q.CODE_TA = TA.construire(pathlib.Path(d))
        pilote.CFG = pilote.CFG.replace("[config]\n", "[config]\nDreamcast.RamMod32MB = yes\n")
    r = dict(gdi=o.gdi, scenes=[])
    dossier, cat, _e = K.quests()[421]
    with Partie(o.gdi, o.nom, None, o.coeurs, serveur=True, console=1) as p:
        try:
            preparer(p, o.niveau)
            creer_ep2(p)
            K.menu(p, p, 421, cat, r)
            with ThreadPoolExecutor(1) as t:
                K.prendre(p, [p], t)
            G.SEQUENCE = 0x8C5154FC
            L.installer(p)
            p.photo("quete")
            for k, rang in enumerate((0, 7, 5)):
                parler(p, r["guichet"])
                G.recruter(p, rang, f"recrue-{k}")
                p.images(300)
            r["places"] = {k: v[:2] for k, v in G.joueurs(p).items()}
            print("   places", r["places"], flush=True)
            K.aller(p, 1, 400)
            L.installer(p)
            p.photo("etage1")
            if Q.CODE_TA:                                      # la sonde remet les mots que le chargement a changés
                for a, v in TA.EMISSION.items():
                    p.w32(a, v)
            if o.son:
                etat_son(p, r)
            if o.arret:
                arret(p, r, o.arret)
            if o.vibre:
                vibreur(p, r, o.vibre.split(";"), pathlib.Path(os.environ["PSO_MAPLE_FAUTE"]))
            if o.accessoires:
                accessoires(p, r, o.accessoires.split(";"), pathlib.Path(os.environ["PSO_MAPLE_FAUTE"]))
            if o.hasard:
                hasard(p, r, o.hasard, o.graine)
            for k, s in enumerate(o.scenes.split(",") if o.scenes and not (o.hasard or o.accessoires or o.vibre or o.arret or o.son) else []):
                scene(p, s, r, k)
        except (Panne, L.Refus) as x:
            r["panne"] = str(x)
            print("PANNE", x, flush=True)
            if p.p.poll() is None:
                p.photo("panne")
                r["exception"] = piege.lu(p)
                if r["exception"] or "GEL" in str(x):
                    piege.memoire(p, p.d / "gel.ram")
        finally:
            r["fautes"] = p.fautes()
    print(json.dumps({k: r.get(k) for k in ("places", "panne", "exception", "fautes")}, ensure_ascii=False), flush=True)
    if o.sortie:
        o.sortie.write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str))
    return 1 if "panne" in r or r["fautes"] else 0


if __name__ == "__main__":
    sys.exit(main())
