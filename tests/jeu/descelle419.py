"""Phase 419 (docs/dc/519-descellement.md) : SEALED J-SWORD, compteur de victimes et descellement.

  python3 -I tests/jeu/descelle419.py IMAGE.gdi NOM [--ecran 154] [--coeurs 8-9] [--depart 22998] [--menu DOWN,A] [--ligne]

L'arme part à --depart victimes, équipée, avec un attribut mal placé (3e place) si --depart vaut -1. Deux monstres de la Forêt
sont tués pour de bon (PV à 1, coups portés). Puis le menu : « Use », et le sac relu dans la fiche après une sauvegarde."""
import argparse
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import banc_gc_dc as B  # noqa: E402
import campagne as C  # noqa: E402
import enligne  # noqa: E402
import fiche_gc_dc as F  # noqa: E402
import visite  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import BOUTONS, Panne, Partie  # noqa: E402
from pile415 import sauver  # noqa: E402
from tour416 import MOV2A, VERSION  # noqa: E402

POS, ANGLE, VICTIMES, PORTE = B.DC["pos"], B.DC["angle"], 0x1A0, 0xBCC
fautes = []


def attendu(quoi, vu, prevu):
    print("OK   " if vu == prevu else "FAUTE", quoi, vu, "" if vu == prevu else f"attendu {prevu}", flush=True)
    if vu != prevu:
        fautes.append(quoi)


def arme(p):
    """(attributs, victimes du joueur) de l'arme portée."""
    j = p.r32(C.JOUEUR)
    portes = (p.r32(j + PORTE + 4 * k) for k in range(13))
    o = next((x for x in portes if x and p.lire(x + 0x134, 1)[0] == 0), 0)
    return (p.lire(o + 0x1E8, 6).hex() if o else None), C.s16(p, j + VICTIMES)


def sac(p):
    f = C.fiche(p)
    return [f[F.OBJETS + F.OBJET * k + 8:][:12].hex() for k in range(f[0])]


def tuer(p, n, images=1500, essais=6):
    """n victimes de plus au compteur du joueur : le monstre vivant le plus proche a 1 PV, le joueur est tenu devant lui et frappe."""
    j = p.r32(C.JOUEUR)
    but = C.s16(p, j + VICTIMES) + n
    a, rates = 1 << BOUTONS["A"], 0
    while C.s16(p, j + VICTIMES) < but:
        m = B.dc_monstres(p, j) or C.trouver_monstres(p)
        if not m:
            raise Panne("aucun monstre")
        c = m[rates % len(m)][0]
        avant = C.s16(p, j + VICTIMES)
        r = p.lua(f"""local m = flycast.memory
          local function f32(a) return string.unpack('<f', string.pack('<I4', m.read32(a) & 0xFFFFFFFF)) end
          local function w32f(a, x) m.write32(a, string.unpack('<I4', string.pack('<f', x))) end
          return function(k)
            local fini = m.read16({j + VICTIMES}) > {avant}
            if fini or k >= {images} then flycast.input.releaseButtons(1, {a}); return true, fini and "oui" or "non" end
            m.write16({j + 0x330}, m.read16({j + 0x198}))
            if m.read16({c + 0x330}) > 1 then m.write16({c + 0x330}, 1) end
            local x, y, z = f32({c + POS}), f32({c + POS + 4}), f32({c + POS + 8})
            if (x - f32({j + POS})) ^ 2 + (z + 12 - f32({j + POS + 8})) ^ 2 > 9 then
              w32f({j + POS}, x); w32f({j + POS + 4}, y); w32f({j + POS + 8}, z + 12)
            end
            m.write32({j + ANGLE}, 0x8000)
            if k % 24 == 0 then flycast.input.pressButtons(1, {a}) elseif k % 24 == 6 then flycast.input.releaseButtons(1, {a}) end
            return false
          end""", 300)
        if r != "oui":
            rates += 1
            p.photo(f"pas-tue{rates}")
            if rates == essais:
                raise Panne("monstre pas tué")
        p.images(60)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ecran", type=int, default=154)
    ap.add_argument("--coeurs", default="8-9")
    ap.add_argument("--depart", type=int, default=22998)
    ap.add_argument("--menu", default="A")
    ap.add_argument("--ligne", action="store_true", help="avec le serveur de PSO_NEWSERV : partie d'épisode 2, Temple")
    o = ap.parse_args()
    with Partie(o.gdi, o.nom, o.ecran, o.coeurs, **({"serveur": True} if o.ligne else {})) as p:
        try:
            if o.ligne:
                p.images(60)
                p.accelerer()
                enligne.menu_mode(p)
                p.accelerer(False)
                p.lua(f"flycast.memory.write16({VERSION}, {MOV2A})")
            else:
                C.demarrer(p)
            f = C.fiche(p)
            C.classe(f, "HUmar")
            C.niveau_exp(p, f, 200)
            C.niveau(f, 200, atp=1300, ata=1900, hp=1500, dfp=500)
            fin = struct.pack(">H", 0x8000 | o.depart) if o.depart >= 0 else bytes.fromhex("032d")
            debut = max(o.depart, 0)
            C.objets(f, [(bytes.fromhex("003300050000011e0000") + fin, b"", True), bytes.fromhex("030000000005")])
            C.poser_fiche(p, f)
            if o.ligne:
                enligne.connexion(p, aide=True)
                creer_ep2(p)
                p.accelerer()
                enligne.aller(p, 1)
            else:
                C.aller(p, 1, 0, (0, 2))
            p.images(200)
            tete = "011e0000" if o.depart >= 0 else "011e032d"
            n = lambda k: tete + struct.pack(">H", 0x8000 | debut + k).hex()
            attendu("à l'équipement", arme(p)[0], n(0))
            p.photo("depart")
            tuer(p, 1)
            vu, k = arme(p)                                   # un coup peut tuer deux monstres
            attendu(f"{k} victime(s)", vu, n(k))
            tuer(p, 1)
            vu, k = arme(p)
            attendu(f"{k} victimes", vu, n(k))
            p.photo("tue")
            for i, b in enumerate(["START", "A", "DOWN", "A", "A", *o.menu.split(",")]):
                p.bouton(b, apres=60)
                p.photo(f"menu{i}")
            p.images(120)
            for _ in range(3):
                p.bouton("B", apres=40)
            p.photo("apres")
            sauver(p)
            k = arme(p)[1]
            neuve = "003200000000" + n(k) if debut + k >= 23000 else "003300050000" + n(k)
            s = sac(p)                                        # les coups ramassent parfois un objet au sol
            print("sac :", s, flush=True)
            if o.ligne:
                enligne.aller(p, 0)                           # le serveur a tout suivi : pas de déconnexion
                attendu("toujours en ligne", p.r32(visite.MODE), visite.EN_LIGNE)
            attendu("épées", [x for x in s if x[:6] in ("003200", "003300")], [neuve])
        except Panne as e:
            if p.x.poll() is None:
                p.photo("panne")
            print("FAUTE panne", e, flush=True)
            fautes.append("panne")
    return bool(fautes)


if __name__ == "__main__":
    sys.exit(main())
