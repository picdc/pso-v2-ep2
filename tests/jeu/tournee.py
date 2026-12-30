"""Phase 484 (docs/dc/630 §8) : tournée de tous les étages, monstres tués et caisses cassées, sur le Flycast strict.

  python3 -I tests/jeu/tournee.py IMAGE.gdi NOM --ep 1 --diff 0,3 [--liste 1:0,2:0] [--coeurs 0]                  hors ligne, seul
  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/tournee.py IMAGE.gdi NOM --ep 2 --diff 3 --pnj [--liste 1,2] [--carte 1]   en ligne, 3 PNJ

LISTE : étage[:carte],... Hors ligne la carte est imposée. En ligne, une seule partie passe par tous les étages ; la carte vient du serveur :
« $variations » en épisode 1 (--carte pour les étages 3 à 10), au sort en épisode 2. À chaque étage : --arrets points de la carte, --tues
monstres et --caisses caisses au moins si l'étage en a, chances de lâcher forcées en mémoire. Une faute du mode strict est notée et le jeu
continue. Arènes : chargées et regardées, sans combat. Mémoire : sonde370 (refus, tas et plus grand bloc au plus bas), chargement compris."""
import argparse
import json
import os
import pathlib
import struct
import sys
import time
from concurrent.futures import ThreadPoolExecutor

os.environ.setdefault("PSO_STRICT_SUIVRE", "1")
ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import appel_local as L  # noqa: E402
import banc_gc_dc as G  # noqa: E402
import butin438 as B  # noqa: E402
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import ep2_enligne  # noqa: E402
import etage440  # noqa: E402
import sonde370 as S  # noqa: E402
import temple359 as T  # noqa: E402
import tour383  # noqa: E402
import ultime442 as U  # noqa: E402
import visite  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from version import journal  # noqa: E402

ARENES = {1: {11, 12, 13, 14}, 2: {12, 13, 14, 16, 17}}     # 17 : la Tour, vide hors quête
LISTES = {1: "1:0,2:0,3:0,4:0,5:0,6:0,7:0,8:0,9:0,10:0,11:0,12:0,13:0,14:0",
          2: "1:9,1:10,2:11,2:12,3:13,3:14,4:15,4:16,5:3,6:2,7:4,8:0,8:1,9:5,10:19,10:20,11:21,11:22,12:6,13:18,14:7,16:8,17:17"}
PNJ = (10, 4, 20)
ERREURS = r"Error (processing|in client)|Ignored error|do not match|does not match"


def en_vie(p):
    """PV de tous les joueurs, PNJ compris, remis au plus à chaque image."""
    p.lua(f"""if VIE then return end VIE = true
      local m, avant = flycast.memory, flycast_callbacks.vblank
      flycast_callbacks.vblank = function()
        for i = 0, 3 do local j = m.read32({visite.JOUEUR} + 4 * i) & 0xFFFFFFFF
          if j >= 0x8C010000 and j < 0x8D000000 and m.read32({visite.TRAMES}) > 60 then
            local x = m.read16(j + 0x198) if x > 0 and x < 0x8000 then m.write16(j + {D.PV}, x) end end end
        avant()
      end""")


def pnj(p):
    return [o for k in range(4) if k != p.r32(enligne.EMPLACEMENT) and (o := p.r32(visite.JOUEUR + 4 * k))]


def aller_sur(p, x, y, z, n=40):
    D.aller_sur(p, x, y, z, n)
    for k, o in enumerate(pnj(p)):                         # les équipiers suivent à pied : un saut du joueur les laisserait loin des monstres
        b = struct.pack("<3f", x + 9 * k - 9, y, z + 6)
        for a in (D.POS, D.AVANT):
            G.dc_ecrire(p, o + a, b)


def chances(p):
    """Rares au plus probable, et chaque monstre lâche quelque chose, ceux de l'épisode 2 compris (butin487)."""
    B.forcer_rares(p)
    t = p.r32(p.r32(B.PT) + 0x1C)
    b = bytearray(p.lire(t & ~3, 0x68))
    b[t & 3:(t & 3) + 0x64] = bytes([100]) * 0x64
    L.ecrire(p, t & ~3, b)


def casser(p, n):
    """Frappe n caisses au plus, réparties sur l'étage, d'un côté puis des autres si elle résiste (mur, caisse voisine). Rend (frappées, cassées).
    Cassée : la marque 0x20 (ou 1, objet à détruire) à +4, ou l'objet déjà remplacé. La caisse peut rester en mémoire un moment après.
    La paralysie (pièges des Ruines, bit 2 à +0x34 du joueur, type à +0x2C0) interdit d'attaquer : elle est levée."""
    toutes, a, j, frappees, cassees = B.taches(p, "Container"), 1 << B.BOUTONS["A"], enligne.moi(p), 0, 0
    for o in toutes[::max(1, len(toutes) // n)][:n]:
        classe = p.r32(o)
        x, y, z = struct.unpack("<3f", p.lire(o + D.POS, 12))
        if not -1e5 < x < 1e5 or p.r32(o + 4) & 0x21:
            continue
        frappees += 1
        salle = struct.unpack("<H", p.lire(o + D.SALLE, 2))[0]
        for dx, dz, angle in ((0, 12, 0x8000), (0, -12, 0), (12, 0, 0xC000), (-12, 0, 0x4000)):
            if not D.aller_sur(p, x + dx, y + 1, z + dz, 20):
                continue
            k = p.lua(f"""local m = flycast.memory
              local function w32f(a, x) m.write32(a, string.unpack('<I4', string.pack('<f', x))) end
              return function(k)
                local la = m.read32({o}) & 0xFFFFFFFF == {classe} and m.read32({o + D.POS}) & 0xFFFFFFFF == {p.r32(o + D.POS)} and m.read16({o + 4}) & 0x21 == 0
                if not la or k >= 130 then flycast.input.releaseButtons(1, {a}); return true, la and "0" or "1" end
                local s = m.read32({j + 0x34}) if s & 2 ~= 0 then m.write32({j + 0x34}, s & ~2) m.write32({j + 0x2C0}, 0) end
                m.write16({j + D.SALLE_J}, {salle}) m.write16({j + D.SALLE}, {salle})
                w32f({j + D.POS}, {x + dx}) w32f({j + D.POS + 8}, {z + dz}) w32f({j + D.AVANT}, {x + dx}) w32f({j + D.AVANT + 8}, {z + dz})
                m.write32({j + D.ANGLE}, {angle})
                if k % 24 == 0 then flycast.input.pressButtons(1, {a}) elseif k % 24 == 6 then flycast.input.releaseButtons(1, {a}) end
                return false end""", 60)
            if k == "1":
                cassees += 1
                break
        D.tenir(p, 40)
    return frappees, cassees


def sac(p):
    moi = p.r32(enligne.EMPLACEMENT)
    return sum(1 for _o, _n, e, q, _c, _v in B.titems(p) if q == moi and e in (1, 2))


def pire(r, x):
    r["refus"] += x["refus"]
    for c in ("tas", "bloc"):
        if x[c] is not None:
            r[c] = min(r[c] or x[c], x[c])


def etage(p, o, e, t, r):
    pire(r, S.creux(p))                                    # le chargement
    r["tas_charge"] = r["tas"]
    p.images(120)
    if e in ARENES[o.ep]:
        p.images(600)
        p.photo(r["photo"])
        pire(r, S.creux(p))
        return
    chances(p)
    T.sans_mort_subite(p)
    T.SANS_VAGUE.clear()
    T.VUS.clear()
    morts = lambda: sum(1 for x in D.releve(p)["ennemis"] if x["drapeaux"] & D.MORT)
    sol, m0, s0 = set(), morts(), sac(p)                    # en ligne, les morts des étages d'avant comptent encore

    def ramasse():
        sol.update((n, c) for _o, n, c in B.au_sol(p))
    pts = T.arrets(p)
    r["points"] = len(pts)
    pas = pts[::max(1, len(pts) // o.arrets)]
    suite = pas[:o.arrets] + [q for q in pts if q not in pas[:o.arrets]]   # d'abord répartis sur la carte, puis le reste tant qu'il manque des morts
    for k, q in enumerate(suite):
        if k >= o.arrets and (r["tues"] >= o.tues or k >= 4 * o.arrets):
            break
        aller_sur(p, *q)
        r["arrets"] = k + 1
        if r["tues"] < o.tues:
            T.vider_ici((p,), t, 6)
            p.images(30)
            r["tues"] = morts() - m0
            ramasse()
    r["vivants_vus"] = len(T.VUS)
    p.photo(r["photo"])
    r["butin_monstres"] = len(sol)
    r["frappees"], r["cassees"] = casser(p, o.caisses)
    p.images(60)
    ramasse()
    r["objets"] = len(sol)
    n = next((n for _o, n, _c in B.au_sol(p)), None)
    if n is not None and sac(p) < 30:                      # un ramassage : l'objet quitte le sol, son modèle est libéré
        B.prendre(p, n, 4)
    r["sac"] = [s0, sac(p)]
    r["pnj"] = len(pnj(p))
    pire(r, S.creux(p))


def hors_ligne(p, o):
    etage440.hors_ligne(p, o.ep == 1)
    f = B.C.fiche(p)
    B.C.niveau(f, 200, atp=6000, ata=1900, hp=1500, dfp=500)
    B.C.poser_fiche(p, f)


def en_ligne(p, o, d):
    """Partie de cet épisode et de cette difficulté, trois PNJ, butin tiré par la console."""
    U.DIFF, ep2_enligne.boutons = d, U.boutons
    B.preparer(p, B.sac_de_depart(), 6000)
    p.accelerer()
    if o.ep == 1:
        enligne.attendre(p, lambda: enligne.moi(p), "salon", avant=lambda: p.bouton("A"))
        for _ in range(20):
            p.ordre("cc $variations " + "".join(f"{o.carte if 3 <= k <= 10 else 0}0" for k in range(16)), 60)
            if journal(p, "Override variations set"):
                break
        else:
            raise Panne("variations pas posées")
    ep2_enligne.creer_ep2(p, 3 if o.ep == 2 else 2)
    if p.r32(visite.DIFF) != d or (p.r32(D.ACTIF) == 3) != (o.ep == 2):
        raise Panne(f"partie : difficulté {p.r32(visite.DIFF)}, étages {p.r32(D.ACTIF)}")
    p.ordre("cc $dropmode client", 20)
    for k, m in enumerate(PNJ):
        p.ordre(f"cc $npc {m} {k + 1}", 10)
        enligne.attendre(p, lambda k=k: p.r32(visite.JOUEUR + 4 * (k + 1)), f"PNJ {k + 1} créé", 20)
        p.images(120)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ep", type=int, choices=(1, 2), required=True)
    ap.add_argument("--diff", default="0,3")
    ap.add_argument("--liste")
    ap.add_argument("--pnj", action="store_true", help="en ligne, un joueur et trois PNJ")
    ap.add_argument("--carte", type=int, default=0)
    ap.add_argument("--arrets", type=int, default=12)
    ap.add_argument("--tues", type=int, default=10)
    ap.add_argument("--caisses", type=int, default=8)
    ap.add_argument("--coeurs", default="0")
    ap.add_argument("--sortie", type=pathlib.Path, help="résultats, une ligne JSON par passage")
    o = ap.parse_args()
    liste = [tuple(int(x) for x in (z + ":0").split(":")[:2]) for z in (o.liste or LISTES[o.ep]).split(",")]
    if o.pnj:
        liste = [(e, 0) for e in dict.fromkeys(e for e, _v in liste) if e != 17]
    reste = [(int(d), e, v, 0) for d in o.diff.split(",") for e, v in liste]
    faits, lancement, t0 = [], 0, time.time()
    with ThreadPoolExecutor(1) as t:
        while reste and lancement < 12:
            lancement += 1
            d0 = reste[0][0]
            with Partie(o.gdi, f"{o.nom}-{lancement}", None, o.coeurs, serveur=o.pnj) as p:
                nf = 0
                try:
                    en_ligne(p, o, d0) if o.pnj else hors_ligne(p, o)
                    L.installer(p)
                    S.poser(p)
                    en_vie(p)
                except Exception as x:  # noqa: BLE001 — on relance
                    print("PANNE au départ", repr(x)[:300], flush=True)
                    if p.p.poll() is None and p.x.poll() is None:
                        p.photo("depart")
                    continue
                while reste and (not o.pnj or reste[0][0] == d0):
                    d, e, v, essai = reste.pop(0)
                    r = dict(ep=o.ep, diff=d, etage=e, carte=v, pnj=0, points=0, arrets=0, tues=0, frappees=0, cassees=0, objets=0, refus=0, tas=None, bloc=None,
                             photo=f"{d}-{e:02}-{v}", essai=essai)
                    t1 = time.time()
                    try:
                        S.creux(p)
                        if o.pnj:
                            B.arriver(p, e)
                            r["carte"] = p.r32(D.VARIANTES + 8 * e)
                        else:
                            (tour383.dc_aller(p, visite, e, (v, 0), d) if e == 17 else G.dc_aller(p, visite, e, (v, 0), d))
                        etage(p, o, e, t, r)
                    except Exception as x:  # noqa: BLE001 — l'état de la console est utile
                        r["panne"] = repr(x)[:400]
                        if p.p.poll() is None and p.x.poll() is None:
                            p.photo("panne-" + r["photo"])
                    f = p.fautes()
                    r["fautes"], nf = f[nf:], len(f)
                    if o.pnj:
                        r["serveur"] = journal(p, ERREURS)[-3:]
                    r["duree"], r["partie"] = round(time.time() - t1), p.d.name
                    faits.append(r)
                    if o.sortie:
                        with open(o.sortie, "a") as s:
                            s.write(json.dumps(r, ensure_ascii=False) + "\n")
                    print(f"{time.time() - t0:6.0f}", json.dumps({k: x for k, x in r.items() if x not in ([], None) and k not in ("photo", "partie")}, ensure_ascii=False), flush=True)
                    if o.pnj and e in ARENES[o.ep] and "panne" not in r:
                        try:
                            B.arriver(p, 0)                # comme en jeu : retour en ville après un boss
                        except Exception as x:  # noqa: BLE001
                            print("PANNE au retour en ville", repr(x)[:300], flush=True)
                            break
                    if "panne" in r:
                        if not essai:
                            reste.append((d, e, v, 1)) if not o.pnj else reste.insert(0, (d, e, v, 1))
                        break
    dernier = {(r["diff"], r["etage"], r["carte"] if not o.pnj else 0): r for r in faits}
    mauvais = [k for k, r in dernier.items() if "panne" in r or r["refus"]]
    fautes = sum(len(r["fautes"]) for r in faits)
    print(f"{'RÉUSSI' if not (mauvais or fautes or reste) else 'RATÉ'} : {len(dernier)} passages, {fautes} faute(s), {len(mauvais)} mauvais {mauvais},",
          f"{len(reste)} non faits, tas {min((r['tas'] for r in faits if r['tas']), default=None)}, bloc {min((r['bloc'] for r in faits if r['bloc']), default=None)}")
    return bool(mauvais or fautes or reste)


if __name__ == "__main__":
    sys.exit(main())
