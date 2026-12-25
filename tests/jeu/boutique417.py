"""Gallon's Shop servie par newserv à la V2.5, en ligne (phase 417, docs/dc/517-boutique-gallon.md).

  PSO_NEWSERV=../scratch/p417/ns python3 tests/jeu/boutique417.py IMAGE.gdi NOM --carte ext.map --qui hopkins|gallon|transport|borne \\
      --etapes 1,0,1,0,0,1 [--touches A,A,…] [--compteur 0x60]

Le personnage part avec 99 Photon Drops, une Photon Sphere, trois armes et des mésètas ; compteur 2 posé (Paganini connu). --etapes :
rang choisi dans chaque liste, dans l'ordre (négatif : B ; m : A martelé, mini-jeux ; tRANG:TYPE:GROUPE : lot tiré au sort) ; A est appuyé jusqu'à ce qu'une liste s'ouvre. Photo à chaque liste. Le sac et les
compteurs sont relus à la fin, et après chaque étape s'ils ont changé.
--lot (phase 424) : échange de tous les Photon Drops. Les pièces partent (en une image depuis la phase 428b), puis le lot arrive : on relit le sac jusqu'à ce qu'il ne
change plus, et l'essai échoue s'il reste des Photon Drops ou si le sac n'a pas exactement un objet nouveau.
Exemple : --qui hopkins --etapes 1,0,0,1,1 --lot. Monofluid à coup sûr : --etapes 1,0,0,t1:3:1,1,1 --lot --relire.
--relire (phase 428c) : le sac de la carte mémoire, relu sur une console rallumée, doit être celui de la fin.
--touches : par défaut, le guichet du serveur complet (« Shops » en 5e, Gallon's Shop en 2e).
"""
import argparse
import json
import pathlib
import struct
import sys

import campagne as C
import enligne
import fiche_gc_dc as F
import tour416 as Q
import visite
from ep2_enligne import creer_ep2
from pilote import BOUTONS, Panne, Partie
from quete390 import EN_QUETE, entites, nom
from version import journal

RACINES = [0x8C45C980 + 4 * k for k in range(9)]          # tl_su (quêtes), tl_00 à tl_07
TACHE, PART2 = 0x8C4EC5EC, 0x8C4EC4E4
REGISTRES = 0x8C4EBF08                                   # pointeur des registres de quête
SAC = [((3, 0x10, 0, 0, 0, 99), False), ((3, 0x10, 1, 0, 0, 1), False), ((0x00, 0x70, 0, 0, 0, 0), False),
       ((0x00, 0x8C, 0, 0, 0, 0), False), ((0x00, 0x01, 0, 0, 0, 0, 1, 20, 2, 50), True), ((3, 0, 0, 0, 0, 5), False)]
# liste ouverte et pas validée : contexte d'un fil (TQuestThread +0x20), fenêtre de liste en +0x10, état +0x80 de la fenêtre
LUA_LISTE = """local m = flycast.memory
  local function nom(o) local a = m.read32(o) if a < 0x8C010000 or a >= 0x8D000000 then return "" end
    local s = "" for i = 0, 23 do local c = m.read8(a + i) if c == 0 then break end s = s .. string.char(c) end return s end
  local vus, out = 0, "0"
  local function va(o)
    while o >= 0x8C010000 and o < 0x8D000000 and vus < 3000 do
      vus = vus + 1
      local n = nom(o)
      if n == "TQuestThread" then
        local w = m.read32(o + 0x30)
        if w >= 0x8C010000 and w < 0x8D000000 and (m.read16(w + 0x80) & 6) == 0 and (m.read32(o + 0xA4) == 7 or nom(w) == "TWindowShop") then out = nom(w) .. string.format(" %%x fil %%x etat %%x", w, o, m.read32(o + 0xA4)) end
      end
      va(m.read32(o + 0x14))
      o = m.read32(o + 0xC)
    end
  end
  for _, r in ipairs({%s}) do local a = m.read32(r) if a >= 0x8C010000 and a < 0x8D000000 then va(m.read32(a + 0x14)) end end
  return out""" % ", ".join(map(str, RACINES))


def liste(p):
    return p.lua(LUA_LISTE)


def preparer(p, sac=SAC):
    f = C.fiche(p)
    C.objets(f, [(bytes(d), b"", eq) for d, eq in sac])
    C.meseta(f, 500000)
    C.poser_fiche(p, f)


def sac(p):
    """[data1] du sac, lu sur les objets du joueur (rangés dans la fiche par la tâche de sauvegarde)."""
    p.w32(TACHE, 3)
    for _ in range(100):
        p.images(10)
        if p.r32(TACHE) == 0:
            break
    f = C.fiche(p)
    return [bytes(f[F.OBJETS + F.OBJET * k + 8:][:12]).hex() for k in range(f[0])], struct.unpack_from("<I", f, F.STATS + 0x20)[0]


def choisir(p, i, k, n=120):
    """A jusqu'à une liste, puis la ligne i (négatif : B, annuler)."""
    for _ in range(n):
        x = liste(p)
        if x != "0":
            break
        p.bouton("A", apres=50)
    else:
        raise Panne(f"étape {k} : pas de liste après {n} appuis")
    p.images(40)
    for _ in range(max(i, 0)):
        p.bouton("DOWN", apres=15)
    p.photo(f"e{k:02}-{i}")
    p.bouton("A" if i >= 0 else "B", apres=60)
    print("étape", k, "ligne", i, x, flush=True)


DROPS = "031000"


def lot_recu(avant, apres):
    """Objets de plus dans le sac après l'échange, sans compter les Photon Drops ; None s'il en reste (échange pas fini)."""
    if any(d.startswith(DROPS) for d in apres):
        return None
    reste, neufs = list(avant), []
    for d in apres:
        if d in reste:
            reste.remove(d)
        else:
            neufs.append(d)
    return neufs


def attendre_lot(p, avant, tours=60):
    """Relit le sac jusqu'au lot ; rend (sac, objets neufs, nombre de Photon Drops à chaque lecture)."""
    suivi, neufs, s = [], None, avant
    for k in range(tours):
        s = sac(p)[0]
        suivi.append(next((int(d[10:12], 16) for d in s if d.startswith(DROPS)), 0))
        neufs = lot_recu(avant, s)
        if neufs:
            break
        p.bouton("A", apres=40)
    p.images(120)
    p.photo("lot")
    s = sac(p)[0]
    return s, lot_recu(avant, s), suivi


def tirer(p, rang, code, images=4000):
    """Le lot tiré au sort est celui de ce rang : r57, lu une image après le tirage, est tenu pendant le dialogue. A avance le texte,
    jusqu'à ce que le script ait posé le code du lot (r11, r12) ; la question « No / Yes » reste à choisir."""
    b, regs = 1 << BOUTONS["A"], p.r32(REGISTRES)
    vu = p.lua(f"""local m, r = flycast.memory, {regs}
      return function(k)
      m.write32(r + 4 * 57, {rang})
      if m.read32(r + 44) == {code[0]} and m.read32(r + 48) == {code[1]} then flycast.input.releaseButtons(1, {b}) return true, "oui" end
      if k % 20 == 0 then flycast.input.pressButtons(1, {b}) elseif k % 20 == 4 then flycast.input.releaseButtons(1, {b}) end
      if k >= {images} then flycast.input.releaseButtons(1, {b}) return true, "non" end
      return false end""", 300)
    if vu != "oui":
        raise Panne(f"lot de rang {rang} pas tiré")


def relire(a, carte):
    """Le sac, relu sur une console rallumée avec la carte écrite pendant l'essai."""
    with Partie(a.gdi, a.nom + "-relu", a.ecran, a.coeurs, vmu=carte) as p:
        p.images(60)
        p.accelerer()
        visite.demarrer(p)
        p.images(200)
        f = C.fiche(p)
        return [bytes(f[F.OBJETS + F.OBJET * k + 8:][:12]).hex() for k in range(f[0])]


def marteler(p, images=1000):
    """A appuyé 3 images sur 8 : mini-jeux."""
    b = 1 << BOUTONS["A"]
    p.lua(f"""return function(k)
      if k % 8 == 0 then flycast.input.pressButtons(1, {b}) elseif k % 8 == 3 then flycast.input.releaseButtons(1, {b}) end
      if k >= {images} then flycast.input.releaseButtons(1, {b}) return true, "" end
      return false end""", 120)


def jouer(a):
    r = {}
    vif = next(int(x.split()[0], 16) for x in pathlib.Path(a.carte).read_text().splitlines() if x.split()[1:2] == ["_ext296_vif"])
    with Partie(a.gdi, a.nom, a.ecran, a.coeurs, serveur=True) as p:
        try:
            p.images(60)
            p.accelerer()
            enligne.menu_mode(p)
            p.accelerer(False)
            p.lua(f"flycast.memory.write16({Q.VERSION}, {Q.MOV2A})")
            preparer(p)
            enligne.connexion(p, aide=True)
            creer_ep2(p)
            p.accelerer()
            p.w32(vif + 0xD3C + 8, a.compteur)
            r["depart"] = sac(p)
            Q.guichet(p, a.touches.split(","))
            for _ in range(40):
                p.images(60)
                if p.r32(EN_QUETE) and enligne.moi(p):
                    break
            for _ in range(30):                               # les PNJ arrivent après la présentation
                p.images(60)
                if any("Npc" in nom(p, o) for o in entites(p)):
                    break
            p.images(200)
            p.photo("labo")
            r["labo"] = Q.etat(p)
            if a.qui == "menu":
                raise StopIteration
            pnj = [(nom(p, o), [round(v) for v in struct.unpack("<3f", p.lire(o + Q.POS, 12))], o) for o in entites(p) if "Npc" in nom(p, o)]
            r["pnj"] = [x[:2] for x in pnj]
            if a.qui == "hopkins":
                o = min((x for x in pnj if "NFM01" in x[0]), key=lambda t: abs(t[1][0]))
            elif a.qui == "gallon":
                Q.aller_a(p, -3950.0, 0.0)
                p.images(200)
                pnj = [(nom(p, o), [round(v) for v in struct.unpack("<3f", p.lire(o + Q.POS, 12))], o) for o in entites(p) if "Npc" in nom(p, o)]
                o = min(pnj, key=lambda t: abs(t[1][0] + 4000) + abs(t[1][2]))
            elif a.qui == "borne":
                o = None
                Q.aller_a(p, a.x, a.z)
                p.images(200)
            else:
                o = min(pnj, key=lambda t: abs(t[1][0] + a.x) + abs(t[1][2] + a.z))
            if a.points:                                      # octet bas du compteur 0 : points Gallon
                p.w32(vif + 0xD3C, p.r32(vif + 0xD3C) & ~0xFF | a.points)
            print("vers", o or (a.x, a.z), flush=True)
            if o:
                Q.devant(p, o[2], 14)
            p.photo("devant")
            avant = None
            for k, e in enumerate([e for e in a.etapes.split(",") if e]):
                if e[0] == "t":                               # t1:3:1 : rang du tirage, puis code du lot attendu
                    n = [int(x) for x in e[1:].split(":")]
                    tirer(p, n[0], n[1:])
                elif e == "m":
                    marteler(p)
                    p.photo(f"e{k:02}-m")
                else:
                    choisir(p, int(e), k)
                if a.suivre:
                    s = sac(p)
                    if s != avant:
                        print("   sac", s, "compteurs", [hex(p.r32(vif + 0xD3C + 4 * i)) for i in range(4)], flush=True)
                        avant = s
            if a.lot:
                s, neufs, suivi = attendre_lot(p, r["depart"][0])
                r["lot"] = {"neufs": neufs, "photon_drops": suivi}
                if neufs is None or len(neufs) != 1:
                    raise Panne(f"échange : lot attendu, sac {s}")
            for k in range(a.apres):
                p.bouton("A", apres=70)
                p.photo(f"f{k:02}")
            r["fin"] = sac(p)
            r["compteurs"] = [hex(p.r32(vif + 0xD3C + 4 * i)) for i in range(4)]
            r["etat"] = Q.etat(p)
        except StopIteration:
            pass
        except Panne as e:
            r["panne"] = str(e)
            if p.p.poll() is None:
                r["fin"] = sac(p)
                p.photo("panne")
        r["erreurs"] = journal(p, r"Error (processing|in client)|Ignored error|disconnect")[:6]
        print(p.d)
    if a.relire and "panne" not in r:
        r["relu"] = relire(a, p.d / "data/flycast/MK-51193_vmu_save_A1.bin")
        if r["relu"] != r["fin"][0]:
            r["panne"] = "la carte relue n'a pas le sac de la fin"
    (p.d / "resultat.json").write_text(json.dumps(r, indent=1))
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--carte", required=True, help="ext.map de la construction")
    ap.add_argument("--qui", default="hopkins", choices=("menu", "hopkins", "gallon", "transport", "borne"))
    ap.add_argument("--etapes", default="1")
    ap.add_argument("--compteur", type=lambda s: int(s, 0), default=0x60)
    ap.add_argument("--points", type=int, default=0)
    ap.add_argument("--suivre", action="store_true")
    ap.add_argument("--lot", action="store_true", help="échange : attendre et contrôler l'objet reçu")
    ap.add_argument("--relire", action="store_true", help="relit la carte mémoire à la fin, sur une console rallumée")
    ap.add_argument("--apres", type=int, default=6)
    ap.add_argument("--x", type=int, default=0)
    ap.add_argument("--z", type=int, default=0)
    ap.add_argument("--ecran", type=int, default=155)
    ap.add_argument("--coeurs", default="8-9")
    ap.add_argument("--touches", default="A,A,A,A,DOWN,DOWN,DOWN,DOWN,A,DOWN,A,A,A")
    a = ap.parse_args()
    r = jouer(a)
    for k, v in r.items():
        print(k, v)
    sys.exit(bool(r.get("panne") or r.get("erreurs")))


if __name__ == "__main__":
    main()
