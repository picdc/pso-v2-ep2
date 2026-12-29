#!/usr/bin/env python3
"""Phase 382 (docs/dc/617-validation-dc-gc.md) : écrans de la création de personnage, une photo après chaque bouton.

  python3 -I tests/jeu/creation382.py gc|dc --sortie DIR [--gdi DISC.gdi] [--ecran N] BOUTON[:secondes] ...

Part de l'écran titre des deux côtés. Les boutons sont ceux de dolphin.py et de pilote.py. Rien n'est enregistré
sur un disque du dépôt ; les cartes mémoire sont des copies d'essai."""
import argparse
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tour382 as V  # noqa: E402

T, U, B, dolphin = V.T, V.U, V.U.B, V.U.dolphin


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cote", choices=("gc", "dc"))
    ap.add_argument("--sortie", required=True, type=pathlib.Path)
    ap.add_argument("--gdi")
    ap.add_argument("--ecran", type=int, default=154)
    ap.add_argument("boutons", nargs="*")
    a = ap.parse_args()
    a.sortie.mkdir(parents=True, exist_ok=True)
    pas = [(b.split(":")[0], float(b.split(":")[1]) if ":" in b else 3.0) for b in a.boutons]
    if a.cote == "gc":
        with dolphin.Console("creation382", V.P382 / "carte-gc", dolphin.ISO, coeurs=U.COEURS, dossier=V.P382 / "dolphin") as c:
            fin = time.time() + 240
            while c.mem.u32(B.GC_MODE) != B.GC_TITRE:
                c.verifier()
                if time.time() > fin:
                    raise dolphin.Panne("écran titre non atteint")
                if c.mem.u32(B.GC_MODE) == B.GC_DEMO:
                    c.bouton("START", apres=1)
                time.sleep(1)
            time.sleep(10)
            for i, (b, s) in enumerate(pas):
                c.bouton(b, apres=s)
                c.photo(a.sortie / f"gc-{i:02}-{b}.png")
        return 0
    import pilote
    import visite
    pilote.F, pilote.BASE = V.P382 / "flycast", V.P382 / "console"
    pilote.BASES = {1: pilote.BASE}
    with pilote.Partie(a.gdi, "creation382", a.ecran, U.COEURS) as p:
        while p.r32(visite.MODE) != 2 or p.r32(visite.ECRAN_MENU):      # écran titre ; ensuite, seuls les boutons demandés
            p.images(30)
        p.images(240)
        for i, (b, s) in enumerate(pas):
            p.bouton(b, apres=int(s * 60))
            p.photo("c").replace(a.sortie / f"dc-{i:02}-{b}.png")
            print(i, b, "écran", p.r32(visite.ECRAN_MENU), "mode", p.r32(visite.MODE), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
