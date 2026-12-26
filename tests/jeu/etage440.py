"""Phase 440 (docs/dc/572) : les objets posés au sol sont-ils encore là quand on revient sur l'étage, ou quand un autre y arrive ?

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/etage440.py IMAGE.gdi NOM [--ep1] [--seul] [--etages 1,7] [--coeurs 0-1,2-3]

À chaque étage, A pose deux objets et ouvre un Telepipe par la fonction du jeu. A va en ville et revient par lui ; B, qui a rejoint après
la première pose, y vient par le Telepipe de A. Puis chacun refait le tour des étages : tous les objets doivent être là, une seule fois.
Enfin B ramasse ceux du premier étage, et A n'en voit plus aucun. --seul : hors ligne, une console.
--mag : hors ligne en épisode 2, un mag porté va d'un étage au suivant puis chez le Gal Gryphon : étage retenu, et effet « boss » déclenché
(chance forcée à 100, effet n° 1) dans l'arène seulement.
Vus : objets au sol qui existent chez cette console ; liste : ceux que le jeu garde pour l'étage. Les deux doivent être égaux."""
import argparse
import json
import pathlib
import struct
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import appel_local as L  # noqa: E402
import banc_gc_dc as G  # noqa: E402
import butin438 as B  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import piege  # noqa: E402
import telepipe364 as T  # noqa: E402
import visite  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Partie  # noqa: E402
from version import journal  # noqa: E402

POSES = ("000200", "030000")


MAG_ETAGE, MAG_CHANCE, MAG_BOSS, MAG_SORTE, MAG_SYNCHRO = 0x222, 0x208, 0x20C, 0x210, 0x1E6     # TItemMag
MINUTERIE = 0x214                                          # armée à 30 par l'effet n° 1


def hors_ligne(p, ep1, sac=None):
    p.images(60)
    p.accelerer()
    visite.demarrer(p) if ep1 else G.dc_menu_ep2(p, visite)
    f = B.C.fiche(p)
    B.C.niveau_exp(p, f, 200)
    B.C.niveau(f, 200, atp=1300, ata=1900, hp=1500, dfp=500)
    B.C.objets(f, sac or B.sac_de_depart())
    B.C.poser_fiche(p, f)
    piege.poser(p)
    G.dc_aller(p, visite, 0, (0, 0))                       # relance la partie en ville : le joueur est refait avec cette fiche
    p.images(120)


class Tour:
    def __init__(self):
        self.r, self.poses = [], {}

    def voir(self, p, nom, quoi):
        """Compare, sur l'étage de p : ce que A et B y ont posé, la liste du jeu, les objets qui existent."""
        e = p.r32(enligne.ETAGE)
        for _ in range(10):                                # l'objet posé par l'autre met un moment à arriver
            liste = sorted(n for f, n in B.sol(p) if f == e)
            vus = sorted(n for _o, n, _c in B.au_sol(p))
            if liste == vus == sorted(self.poses.get(e, [])):
                break
            p.images(20)
        ok = liste == vus == sorted(self.poses.get(e, []))
        self.r.append(dict(ok=ok, qui=nom, quoi=quoi, etage=e, poses=len(self.poses.get(e, [])), liste=len(liste), vus=len(vus)))
        print("OK   " if ok else "FAUTE", self.r[-1], flush=True)


def essai(o, a, b, t):
    k = Tour()
    etages = [int(x) for x in o.etages.split(",")]
    for i, e in enumerate(etages):
        B.arriver(a, e)
        k.poses[e] = [B.poser(a, c) for c in (POSES if i == 0 else POSES[:1])]
        k.voir(a, "A", "vient de poser")
        j = enligne.moi(a)
        q = T.pos(a, j)
        L.ecrire(a, L.TAMPON, struct.pack("<8f", *q, 0, *q, 0))
        L.appeler(a, T.CREER, j, L.TAMPON, L.TAMPON + 16, 1)
        T.attendre(a, lambda: T.garde(a), "ouverture du Telepipe")
        lieu = struct.unpack("<3f", a.lire(j + T.ETAT_PIPE + 8, 12))
        if b and i == 0:
            multi.rejoindre(b)
            L.installer(b)
        T.prendre(a, lambda: lieu, 0, "A en ville")
        if b:
            T.prendre(b, lambda: T.appareil(b), e, "B par le Telepipe de A")
            k.voir(b, "B", "arrive par le Telepipe")
        T.prendre(a, lambda: T.appareil(a), e, "A de retour")
        k.voir(a, "A", "de retour de la ville")
        if i == 0:
            a.photo("retour")
        if b:
            B.arriver(b, 0)
    for e in etages:
        for p, nom in ((a, "A"), (b, "B")):
            if p:
                B.arriver(p, e)
                k.voir(p, nom, "refait le tour")
    e = etages[0]
    p, nom = (b, "B") if b else (a, "A")
    for q in (a, b):
        if q:
            B.arriver(q, e)
    for n in list(k.poses[e]):
        if B.prendre(p, n):
            k.poses[e].remove(n)
    k.r.append(dict(ok=not k.poses[e], qui=nom, quoi="a tout ramassé", etage=e, reste=len(k.poses[e])))
    print(k.r[-1], flush=True)
    k.voir(a, "A", "après le ramassage")
    B.arriver(a, etages[-1])
    B.arriver(a, e)
    k.voir(a, "A", "revient après le ramassage")
    return k.r


def mag(p, etages=(1, 2, 12)):
    """À chaque étage : celui que le mag retient en arrivant ; puis un faux changement d'étage, chance à 100 : l'effet part-il ?"""
    r = []
    s16 = lambda o, c: struct.unpack("<h", p.lire(o + c, 2))[0]
    for e in etages:
        B.arriver(p, e)
        m = next((o for o, _n, etat, _q, c, _v in B.titems(p) if c.startswith("02") and etat in (1, 2)), None)
        if not m:
            raise T.Panne("pas de mag dans le sac")
        retenu = s16(m, MAG_ETAGE)
        p.lua(f"flycast.memory.write16({m + MAG_SYNCHRO},120)")
        for _ in range(60):                                # une synchro qui passe 100 a son propre effet, une fois : le laisser finir
            p.images(30)
            if not p.r32(m + MINUTERIE) and p.r32(m + 0x1D8) & 1:
                break
        p.lua(f"""local w = flycast.memory
          w.write8({m + MAG_CHANCE},100); w.write8({m + MAG_BOSS},1); w.write8({m + MAG_SORTE},0);
          w.write32({m + MINUTERIE},0); w.write16({m + MAG_ETAGE},99)""")
        p.images(6)
        parti = p.r32(m + MINUTERIE) != 0
        r.append(dict(ok=retenu == s16(m, MAG_ETAGE) == e and parti == (e == 12), etage=e, retenu=retenu, ensuite=s16(m, MAG_ETAGE), effet=parti))
        print("OK   " if r[-1]["ok"] else "FAUTE", r[-1], flush=True)
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ep1", action="store_true")
    ap.add_argument("--seul", action="store_true")
    ap.add_argument("--mag", action="store_true")
    ap.add_argument("--etages", default="1,7")
    ap.add_argument("--coeurs", default="0-1,2-3")
    o = ap.parse_args()
    o.seul |= o.mag
    c, r, panne, serveur = o.coeurs.split(","), [], None, []
    with Partie(o.gdi, o.nom + "-a", None, c[0], serveur=not o.seul) as a, \
            (nullcontext() if o.seul else Partie(o.gdi, o.nom + "-b", None, c[-1], chez=a, console=2)) as b, ThreadPoolExecutor(2) as t:
        try:
            if o.seul:
                hors_ligne(a, o.ep1, [(B.D.objet("000100"), b"", True), (bytes.fromhex("02000500f401000000000000"), bytes.fromhex("78640000"), True)] if o.mag else None)
            else:
                sac = B.sac_de_depart()
                list(t.map(lambda x: B.preparer(x[0], x[1], 1300), ((a, sac), (b, sac[:-1]))))    # B sans Monomates : sa pile de 10 serait pleine
                (enligne.creer_partie if o.ep1 else creer_ep2)(a)
            L.installer(a)
            r = mag(a) if o.mag else essai(o, a, b, t)
        except Exception as x:  # noqa: BLE001 — l'état des consoles est utile
            panne = repr(x)
            print("PANNE", panne, traceback.format_exc()[-900:], flush=True)
            for p in (a, b):
                if p and p.p.poll() is None and p.x.poll() is None:
                    p.photo("panne")
        if not o.seul:
            serveur = journal(a, r"Error (processing|in client)|Ignored error|too far away")
        (a.d / "resultat.json").write_text(json.dumps(dict(pas=r, panne=panne, serveur=serveur), indent=1, ensure_ascii=False))
    print(*serveur[:10], sep="\n")
    ok = not panne and r and all(x["ok"] for x in r) and not serveur
    print("RÉUSSI" if ok else "RATÉ", sum(x["ok"] for x in r), "sur", len(r))
    return not ok


if __name__ == "__main__":
    sys.exit(main())
