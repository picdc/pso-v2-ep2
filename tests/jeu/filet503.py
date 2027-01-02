"""Phase 503 (docs/dc/649) : le filet d'alignement en jeu, sur le Flycast strict.

  python3 -I tests/jeu/filet503.py IMAGE.gdi NOM --carte DOSSIER_DE_TRAVAIL/reloc/ext/ext.map [--coeurs 12-13]
  python3 -I tests/jeu/filet503.py IMAGE.gdi NOM --temoin        image sans filet : le premier accès doit arrêter le jeu

Image construite avec --filet-alignement. En ville de l'épisode 2, hors ligne, trois fonctions d'origine du jeu sont appelées avec
une adresse impaire : une lecture dans le créneau d'un rts, une lecture à décalage, deux écritures. Le Flycast strict lève l'erreur
d'adresse comme la console. Attendu : la bonne valeur, le compteur à 1, 2 puis 4, puis le jeu continue (changement d'étage), et
le compteur ne bouge plus."""
import argparse
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import appel_local as L  # noqa: E402
import banc_gc_dc as G  # noqa: E402
import etage440  # noqa: E402
import visite  # noqa: E402
from pilote import Panne, Partie  # noqa: E402

LIRE = 0x8C374E2E          # ovLibGetLibIf : rts ; mov.l @r4,r0 (l'accès est dans le créneau de retard)
LIRE8 = 0x8C365AD4         # SJMEM_GetUuid : rts ; mov.l @(8,r4),r0
ECRIRE = 0x8C367EC4        # mpslib_SetErrFnSub : mov.l r5,@r4 ; rts ; mov.l r6,@(4,r4) (la seconde dans le créneau)
VECTEUR, MODELE = 0x8C00F500, 0x8C3797AC   # VBR + 0x100 ; syIntExpISRTop, que le jeu y copie
fautes = []


def attendu(quoi, vu, prevu):
    ok = vu == prevu
    print("OK   " if ok else "FAUTE", quoi, vu, "" if ok else f"attendu {prevu}", flush=True)
    if not ok:
        fautes.append(quoi)


def symboles(carte):
    s = {}
    for ligne in pathlib.Path(carte).read_text().splitlines():
        a, n = ligne.split()[:2]
        s[n] = int(a, 16)
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--carte")
    ap.add_argument("--temoin", action="store_true")
    ap.add_argument("--coeurs", default="12-13")
    o = ap.parse_args()
    if not o.temoin and not o.carte:
        ap.error("--carte ou --temoin")
    s = {} if o.temoin else symboles(o.carte)
    with Partie(o.gdi, o.nom, None, o.coeurs) as p:
        try:
            etage440.hors_ligne(p, False)
            # le piège des bancs (tests/jeu/piege.py) a remplacé le début du vecteur d'exception : on remet celui du jeu
            for k in range(0, 12, 4):
                p.w32(VECTEUR + k, p.r32(MODELE + k))
            attendu("vecteur d'exception du jeu", p.lire(VECTEUR, 0x28).hex(), p.lire(MODELE, 0x28).hex())
            L.installer(p)
            t = L.TAMPON
            L.ecrire(p, t, bytes(range(0x10, 0x50)))
            mot = lambda k: int.from_bytes(bytes(range(0x10 + k, 0x14 + k)), "little")
            if o.temoin:
                try:
                    L.appeler(p, LIRE, t + 1, delai=300)
                    p.images(120)
                    attendu("témoin : le jeu s'arrête au premier accès mal aligné", "continue", "arrêté")
                except Panne as x:
                    attendu("témoin : le jeu s'arrête au premier accès mal aligné", "arrêté", "arrêté")
                    print("     ", repr(x)[:200])
                attendu("témoin : faute notée par le Flycast strict", bool(p.fautes()), True)
            else:
                cpt = lambda: p.r32(s["_ext503_compteur"])
                attendu("compteur avant", cpt(), 0)
                attendu("lecture dans le créneau d'un rts", L.appeler(p, LIRE, t + 1), mot(1))
                attendu("compteur", cpt(), 1)
                attendu("instruction notée", p.r32(s["_ext503_pc"]), LIRE)
                attendu("adresse notée", p.r32(s["_ext503_adresse"]), t + 1)
                attendu("lecture à décalage 8", L.appeler(p, LIRE8, t + 2), mot(10))
                attendu("compteur", cpt(), 2)
                L.appeler(p, ECRIRE, t + 0x21, 0xA1B2C3D4, 0x55667788)
                attendu("deux écritures", p.lire(t + 0x20, 10), bytes([0x30, 0xD4, 0xC3, 0xB2, 0xA1, 0x88, 0x77, 0x66, 0x55, 0x39]))
                attendu("compteur", cpt(), 4)
                attendu("refus", p.r32(s["_ext503_refus"]), 0)
                n0 = p.r32(visite.TRAMES)
                p.images(300)
                attendu("le jeu tourne encore", p.r32(visite.TRAMES) > n0, True)
                G.dc_aller(p, visite, 1, (9, 0))              # Jungle : chargement d'un étage, monstres
                p.images(600)
                attendu("après un changement d'étage : joueur présent", p.r32(visite.JOUEUR) != 0, True)
                attendu("compteur inchangé en jeu normal", cpt(), 4)
                p.photo("apres")
                f = p.fautes()
                print(f"      Flycast strict : {len(f)} ligne(s) ; les accès provoqués y sont attendus")
                for x in f[:8]:
                    print("     ", x[:160])
                attendu("fautes hors des accès provoqués",
                        [x[:60] for x in f if not any(f"pc={a:08X}" in x or f"a=000000E0" in x or f"a=00000100" in x
                                                      for a in (LIRE, LIRE + 2, LIRE8, LIRE8 + 2, ECRIRE, ECRIRE + 2))], [])
        except Exception as x:  # noqa: BLE001 — l'état de la console est utile
            attendu("panne", repr(x)[:400], None)
    print("RATÉ" if fautes else "RÉUSSI")
    return bool(fautes)


if __name__ == "__main__":
    sys.exit(main())
