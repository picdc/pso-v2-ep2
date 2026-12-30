"""Phase 487 (docs/dc/633) : butin du jeu libre de l'épisode 2, monstres tués et caisses cassées pour de vrai.

  python3 -I tests/jeu/butin487.py IMAGE.gdi NOM [--etages 1,3,6,9] [--coeurs 0-1]
  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/butin487.py IMAGE.gdi NOM --en-ligne     (butin tiré par le client)

À chaque étage : zone donnée au tirage (celle du doc 310), puis au moins un monstre tué et une caisse cassée, chances forcées dans la
mémoire du banc. La vraie fonction de zone d'ItemDLL doit laisser les zones 1 à 10 telles quelles. À lancer sur le Flycast strict (par
défaut) : sur une image d'avant la phase 487, le premier tirage saute à une adresse fausse et le jeu s'arrête."""
import argparse
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import appel_local as L  # noqa: E402
import banc_gc_dc as G  # noqa: E402
import butin438 as B  # noqa: E402
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import etage440  # noqa: E402
import temple359 as T  # noqa: E402
import visite  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Partie  # noqa: E402

ZONES = {1: 1, 2: 2, 3: 3, 4: 4, 5: 8, 6: 5, 7: 6, 8: 7, 9: 8, 0xC: 9, 0xE: 3, 0x10: 5}                    # doc 310 §1
VARIANTES = {1: 9, 2: 11, 3: 13, 4: 15, 5: 3, 6: 2, 7: 4, 8: 0, 9: 5}
MOT_ZONE, ITEMDLL = 0x8C158D5C, 0x8C4EBD5C
fautes = []


def attendu(quoi, vu, prevu):
    ok = vu == prevu
    print("OK   " if ok else "FAUTE", quoi, vu, "" if ok else f"attendu {prevu}", flush=True)
    if not ok:
        fautes.append(quoi)


def resoudre(p, fn, zone):
    L.ecrire(p, L.TAMPON, zone.to_bytes(4, "little"))
    L.appeler(p, fn, L.TAMPON)
    return p.r32(L.TAMPON)


def etage(p, e, points_max, t):
    L.installer(p)
    vraie = p.r32(p.r32(p.r32(ITEMDLL) + 4) + 8)
    attendu(f"étage {e} : ItemDLL laisse les zones 1 à 10", [resoudre(p, vraie, z) for z in range(1, 11)], list(range(1, 11)))
    attendu(f"étage {e} : zone du tirage", resoudre(p, p.r32(MOT_ZONE), 0x12), ZONES[e])
    B.forcer_rares(p)
    t0 = p.r32(p.r32(B.PT) + 0x1C)                         # chance de lâcher : les 0x64 monstres, ceux de l'épisode 2 compris
    b = bytearray(p.lire(t0 & ~3, 0x68))
    b[t0 & 3:(t0 & 3) + 0x64] = bytes([100]) * 0x64
    L.ecrire(p, t0 & ~3, b)
    T.sans_mort_subite(p)
    morts = lambda: sum(1 for x in D.releve(p)["ennemis"] if x["drapeaux"] & D.MORT)
    tombes = lambda: {n: c for _a, n, c in B.au_sol(p)}
    vus, tues, caisses, d_monstres, d_caisses, faites = set(tombes()), 0, 0, [], [], set()
    for x, y, z in T.arrets(p)[:points_max]:
        if tues >= 3 and caisses >= 2:
            break
        D.aller_sur(p, x, y, z, 30)
        if tues < 3:
            m = morts()
            T.vider_ici((p,), t, 6)
            p.images(60)
            tues += morts() - m
            neufs = {n: c for n, c in tombes().items() if n not in vus}
            vus |= set(neufs)
            d_monstres += neufs.values()
        if caisses < 2:
            B.casser(p, 1, faites)                         # sa réponse ne compte que les caisses disparues à temps : on compte les frappées
            caisses = len(faites)
            p.images(60)
            neufs = {n: c for n, c in tombes().items() if n not in vus}
            vus |= set(neufs)
            d_caisses += neufs.values()
    p.photo(f"etage{e}")
    print(f"      étage {e} : {tues} monstres tués, au sol {d_monstres} ; {caisses} caisses frappées, au sol {d_caisses}", flush=True)
    attendu(f"étage {e} : un monstre tué lâche un objet", bool(tues and d_monstres), True)
    attendu(f"étage {e} : une caisse cassée lâche un objet", bool(caisses and d_caisses), True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--etages", default="1,3,6,9")
    ap.add_argument("--en-ligne", action="store_true")
    ap.add_argument("--points", type=int, default=40)
    ap.add_argument("--coeurs", default="0-1")
    o = ap.parse_args()
    with Partie(o.gdi, o.nom, None, o.coeurs, **({"serveur": True} if o.en_ligne else {})) as p, ThreadPoolExecutor(2) as t:
        try:
            if o.en_ligne:
                B.preparer(p, B.sac_de_depart(), 6000)
                creer_ep2(p)
                p.ordre("cc $dropmode client", 20)
            else:
                etage440.hors_ligne(p, False)
                f = B.C.fiche(p)
                B.C.niveau(f, 200, atp=6000, ata=1900, hp=1500, dfp=500)
                B.C.poser_fiche(p, f)
            for e in map(int, o.etages.split(",")):
                if o.en_ligne:
                    B.arriver(p, e)
                else:
                    G.dc_aller(p, visite, e, (VARIANTES[e], 0))
                    p.images(150)
                etage(p, e, o.points, t)
        except Exception as x:  # noqa: BLE001 — l'état de la console est utile
            attendu("panne", repr(x)[:400], None)
            if p.p.poll() is None and p.x.poll() is None:
                p.photo("panne")
        attendu("fautes du Flycast strict", p.fautes()[:3], [])
    print("RATÉ" if fautes else "RÉUSSI")
    return bool(fautes)


if __name__ == "__main__":
    sys.exit(main())
