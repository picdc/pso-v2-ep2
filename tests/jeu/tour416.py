"""Quête de la Tour servie par newserv à la V2.5, en ligne (phase 416, docs/dc/516-compteurs-east-tower.md).

  PSO_NEWSERV=../scratch/p416/ns python3 tests/jeu/tour416.py IMAGE.gdi NOM --carte ext.map [--ecran 155] [--etages 5,17]

--quete 224 (phase 418, docs/dc/518-tour-ouest.md) : The West Tower. Bit 0x20 posé d'avance (tour de l'Est finie) ; les données sont dans
les Fonds marins (étage 10, trois points), prises avant la Tour ; la remise pose le bit 0x40.

Le newserv d'essai a la quête 9223 (tools/dc/quest416.py). Partie « Ver.2 Episode 2 », guichet du Labo : catégorie « Control
Tower », quête, départ. Puis : étages, ennemis, tas libre ; Hopkins et Paganini (le compteur 2 est lu : bit 0x20 absent) ;
étages 5 et 17 ; l'Epsilon de la salle 0x1E abattu à l'arme, PV à 1, données ramassées ; retour au Chef, puis à Paganini : le bit est posé.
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
import enligne
import sauve296
import tour390 as T
import visite
from ep2_enligne import creer_ep2
from pilote import BOUTONS, Panne, Partie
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


DONNEES = {223: (17, [(20084.0, 0.0, 0.0), (20088.0, 0.0, 0.0), (20092.0, 0.0, 0.0)]),
           224: (10, [(x + d, y, z) for x, y, z in ((-1055.0, -94.0, 360.0), (-595.0, -64.0, -500.0), (605.0, -64.0, 500.0))
                      for d in (-14.0, -10.0)])}
BIT = {223: 0x20, 224: 0x40}


def donnees(p, points):
    """Se poser devant chaque point, tourné vers +x, et appuyer sur A jusqu'au bit 4 de r120."""
    for k, (x, y, z) in enumerate(points):
        aller_a(p, x, z, y)
        p.images(120)
        B.dc_ecrire(p, enligne.moi(p) + ANGLE, struct.pack("<I", 0x4000))
        avancer(p, 10, f"donnees-{k}", 60, 2)
        if registre(p, 120) & 4:
            return (x, y, z)
    return None


def taches(p, texte):
    """Tâches vivantes dont le nom contient « texte » (objets de carte : hors de la table des entités)."""
    v = p.lua("""local m, out, vus = flycast.memory, {}, 0
      local function nom(o) local a = m.read32(o) if a < 0x8C010000 or a >= 0x8D000000 then return "" end
        local s = "" for i = 0, 23 do local c = m.read8(a + i) if c < 32 or c > 126 then break end s = s .. string.char(c) end return s end
      local function va(o)
        while o >= 0x8C010000 and o < 0x8D000000 and vus < 6000 do
          vus = vus + 1
          if nom(o):find("%s", 1, true) then out[#out + 1] = string.format("%%x", o) end
          va(m.read32(o + 0x14))
          o = m.read32(o + 0xC)
        end
      end
      for k = 0, 8 do local a = m.read32(0x8C45C980 + 4 * k) if a >= 0x8C010000 and a < 0x8D000000 then va(m.read32(a + 0x14)) end end
      return table.concat(out, " ")""" % texte)
    return [int(x, 16) for x in v.split()]


def par_teleporteur(p, vers):
    """Monte sur chaque téléporteur (classe TObjWarp*, TObj*Warp) de l'étage dont la destination est « vers », et appuie sur A."""
    vus = []
    ici = [struct.unpack("<3f", p.lire(o + POS, 12)) for o in taches(p, "TObjAreaWarp")]
    for x, y, z in sorted(ici, key=lambda t: -math.hypot(t[0], t[2])):       # les deux du retour sont près de l'entrée
        vus.append((round(x), round(y), round(z)))
        aller_a(p, x, z, y + 2)
        p.images(90)
        p.photo(f"warp-{len(vus)}")
        for _ in range(6):
            p.bouton("A", apres=120)
            if p.r32(visite.ETAGE) == vers:
                enligne.attendre(p, lambda: enligne.moi(p), "arrivée")
                p.images(1500)
                p.photo("warp-arrivee")
                break
        else:
            raise Panne(f"téléporteur {vus[-1]} : reste à l'étage {p.r32(visite.ETAGE)}")
        if len(vus) == 3:
            return vus
        enligne.aller(p, 10, 500)
    raise Panne(f"aucun téléporteur vers {vers} : {vus}")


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


def jusque(p, cond, quoi, nom_photo, n=260):
    """A jusqu'à ce que cond() soit vrai ; une photo toutes les 20 fenêtres."""
    for k in range(n):
        if cond():
            return
        if k % 20 == 0:
            p.photo(f"{nom_photo}-{k:03}")
        p.bouton("A", apres=50)
    raise Panne(f"{quoi} : toujours rien après {n} appuis ; r120 = {registre(p, 120)}")


def hopkins(p):
    """Hopkins à l'entrée (l'autre est chez Paganini, 2000 unités plus loin)."""
    for o in entites(p):
        if "NFM01" in nom(p, o) and struct.unpack("<f", p.lire(o + POS, 4))[0] > -1000:
            return o
    raise Panne("Hopkins introuvable")


def aller_a(p, x, z, y=0.0):
    B.dc_ecrire(p, enligne.moi(p) + POS, struct.pack("<3f", x, y, z))
    p.images(60)


def vider(p, images=9000):
    """Salle 0x1E de la Tour (if_zone_clear 17, 30), l'Epsilon : PV à 1, joueur tenu devant lui (12 unités), coups portés pour de
    bon, jusqu'au registre r254. PV du joueur tenus au maximum. Rend les images passées."""
    aller_a(p, 20000.0, 0.0)
    p.images(200)
    j = enligne.moi(p)
    c = next((o for o in entites(p) if nom(p, o) == "TObjEneEpsilonBody"), None)
    if c is None:
        raise Panne("Epsilon introuvable")
    p.photo("epsilon")
    vt = p.r32(c + 0x18)
    a, tour = 1 << BOUTONS["A"], 1000
    for k in range(images // tour):
        r = p.lua(f"""local m = flycast.memory
          local function f32(a) return string.unpack('<f', string.pack('<I4', m.read32(a) & 0xFFFFFFFF)) end
          local function w32f(a, x) m.write32(a, string.unpack('<I4', string.pack('<f', x))) end
          return function(k)
            local fini = m.read32(m.read32({REGISTRES}) + {4 * 254}) == 1
            local mort = m.read16({c + 0x330}) == 0 or m.read32({c + 0x18}) ~= {vt}
            if fini or mort or k >= {tour} then flycast.input.releaseButtons(1, {a}); return true, mort and "mort" or fini and "oui" or "non" end
            m.write16({j + 0x330}, m.read16({j + 0x198}))
            if m.read16({c + 0x330}) > 1 then m.write16({c + 0x330}, 1) end
            local x, z = f32({c + POS}), f32({c + POS + 8})
            if (x - f32({j + POS})) ^ 2 + (z + 12 - f32({j + POS + 8})) ^ 2 > 9 then
              w32f({j + POS}, x); w32f({j + POS + 8}, z + 12)
            end
            m.write32({j + ANGLE}, 0x8000)
            if k % 24 == 0 then flycast.input.pressButtons(1, {a}) elseif k % 24 == 6 then flycast.input.releaseButtons(1, {a}) end
            return false
          end""", 300)
        p.photo(f"tour-{k}")
        if r != "non":
            aller_a(p, 20000.0, 0.0)
            for _ in range(6):                                # la quête attend un joueur qui court (F88A rend 3)
                p.touche("keydown", "i")
                vus = p.lua(f"""local m, v = flycast.memory, {{}}
                  return function(k)
                    local x = string.format("%x/%d/%d", m.read32({j + 0x310}), m.read32(m.read32({REGISTRES}) + 400), m.read32(m.read32({REGISTRES}) + 1016))
                    if v[#v] ~= x then v[#v + 1] = x end
                    return k >= 90, table.concat(v, " ")
                  end""")
                p.touche("keyup", "i")
                p.images(20)
                if registre(p, 254) == 1:
                    p.photo("tour-videe")
                    return k * tour
                print("course (états, r100, r254) :", vus, flush=True)
                aller_a(p, 20000.0, 0.0)
            break
    raise Panne(f"salle 0x1E pas vidée ; {r}, état du joueur, drapeaux {drapeaux_salle(p)}, r60 à r63 "
                f"{[registre(p, n) for n in (60, 61, 63)]}, r100 {registre(p, 100)}, joueur {p.lire(j + 0x30, 0x20).hex()} PV {p.lire(j + 0x330, 2).hex()}")


def drapeaux_salle(p, etage=17, salle=0x1E):
    """[(type, drapeaux)] des monstres placés d'une salle ; 8 = vaincu (is_room_cleared, 8C09EB18)."""
    n = [p.r32(0x8C47F7A0 + 4 * i) for i in range(18)]
    a = p.r32(0x8C47F754) + 0x48 * sum(n[:etage])
    t = [struct.unpack("<HH8xH", p.lire(a + 0x48 * i, 14)) for i in range(n[etage])]
    return [(hex(x), hex(f)) for x, f, s in t if s == salle]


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
            avancer(p, 14 if not a.labo else 40, "intro", une_sur=6)
            r["r120"] = registre(p, 120)                      # bit 1 : le Chef a parlé
            if a.menu:
                raise StopIteration
            if a.labo:                                        # téléporteurs du Labo : ce qu'ils proposent, où ils mènent
                r["warps"] = []
                for k, o in enumerate(taches(p, "Warp")):
                    x, y, z = struct.unpack("<3f", p.lire(o + POS, 12))
                    r["warps"].append((nom(p, o), round(x), round(y), round(z)))
                    aller_a(p, x, z, y + 2)
                    p.images(120)
                    p.photo(f"labo-warp{k}")
                    for i in range(4):
                        p.bouton("A", apres=150)
                        p.photo(f"labo-warp{k}-{i}")
                        if p.r32(visite.ETAGE):
                            p.images(1500)
                            p.photo("labo-arrivee")
                            r["arrivee"] = etat(p)
                            raise StopIteration
                raise StopIteration
            if vif:
                if a.quete == 224:
                    p.w32(vif + COMPTEUR, compteur(p, vif) | BIT[223])
                r["compteur"] = [compteur(p, vif)]
            if vif and not a.court and not a.teleporteur:
                devant(p, hopkins(p), 14)
                avancer(p, 7, "hopkins")                      # « Would you come see my father now? »
                jusque(p, lambda: registre(p, 120) & 2, "demande de Paganini", "paganini")
                avancer(p, 6, "accepte")
                r["r120_accepte"] = registre(p, 120)
            if vif and a.court:                               # à la place de Paganini : le bit posé directement
                p.w32(vif + COMPTEUR, compteur(p, vif) | BIT[a.quete])
            etage, points = DONNEES[a.quete]
            for f in (int(x) for x in a.etages.split(",")):
                enligne.aller(p, f, 500)
                r[f"etage{f}"] = etat(p)
                p.photo(f"etage{f}")
                if vif and f == etage != 17 and registre(p, 120) & 2:
                    r["donnees_en"] = donnees(p, points)
                if a.teleporteur and f == 10:
                    r["teleporteur"] = par_teleporteur(p, 17)
                    r["arrivee"] = etat(p)
                    raise StopIteration
            r["images_epsilon"] = vider(p)
            p.photo("tour-vide")
            avancer(p, 2, "fin")
            if vif:                                           # données de recherche : objet en (20100, 0), puis le téléporteur
                if etage == 17 and registre(p, 120) & 2:
                    r["donnees_en"] = donnees(p, points)
                r["r120_donnees"] = registre(p, 120)          # bit 4
                aller_a(p, 19870.0, 0.0)
                avancer(p, 3, "depart")
            enligne.attendre(p, lambda: p.r32(visite.ETAGE) == 0 and enligne.moi(p), "retour au Labo")
            p.images(500)
            avancer(p, 14, "chef", une_sur=4)
            r["r255"] = registre(p, 255)                      # quête réussie
            if vif:
                devant(p, hopkins(p), 14)
                if registre(p, 120) & 4:
                    jusque(p, lambda: compteur(p, vif) & BIT[a.quete], "compteur", "retour")
                avancer(p, 10, "remerciement", 60, 3)
                r["compteur"].append(compteur(p, vif))
            guichet(p, ["A"] * 6)
            r["fin"] = etat(p)
            if vif:                                           # au salon : sauvegarde du jeu, sinon demandée (tâche de fond, état 3)
                p.images(600)
                r["compteur"].append(compteur(p, vif))
                r["sauvegarde_seule"] = p.lua(f"""local m, vu = flycast.memory, 0
                  return function(k) vu = math.max(vu, m.read32({sauve296.TACHE})); return k >= 1200, vu end""", 120)
                p.w32(sauve296.TACHE, 3)
                for _ in range(100):
                    p.images(10)
                    if p.r32(sauve296.TACHE) == 0:
                        break
                p.images(120)
                r["compteur"].append(compteur(p, vif))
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
    ap.add_argument("--quete", type=int, default=223, choices=sorted(BIT))
    ap.add_argument("--teleporteur", action="store_true", help="étage 10 : prend le téléporteur vers la Tour, puis s'arrête")
    ap.add_argument("--labo", action="store_true", help="prend les téléporteurs du Labo, puis s'arrête")
    ap.add_argument("--menu", action="store_true", help="s'arrête au Labo de la quête")
    ap.add_argument("--etages", default="5,17")
    ap.add_argument("--court", action="store_true", help="sans Paganini ; le compteur est posé directement, pour la sauvegarde")
    ap.add_argument("--suite", help="carte mémoire d'une partie finie")
    a = ap.parse_args()
    r = suite(a) if a.suite else jouer(a)
    for k, v in r.items():
        print(k, v)
    sys.exit(bool(r.get("panne") or r.get("erreurs") or r.get("fautes")))


if __name__ == "__main__":
    main()
