"""Phase 500 (docs/dc/646) : chaque objet de l'ItemPMT de l'image montré dans le sac (Start, Item Pack, Items), ligne par ligne, avec sa fenêtre
d'aide. Hors ligne, Flycast strict : cherche un objet dont l'affichage arrête le jeu.

  python3 -I tests/jeu/sacs500.py IMAGE.gdi NOM [--part 0/3] [--coeurs 0] [--sortie F.json]"""
import argparse
import json
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parents[1]
sys.path[:0] = [str(ICI), str(REPO / "tools"), str(REPO / "tools" / "dc")]
import campagne as C  # noqa: E402
import gel500  # noqa: E402
import piege  # noqa: E402
from pilote import Panne, Partie  # noqa: E402


def codes(gdi):
    import gdi_build
    from convert import itempmt, prs
    m = itempmt.parse(prs.decompress(gdi_build.GdiIso(gdi).read_file("/PSO/ITEMPMT.PRS")), False)
    n = {k: [x[0] for x in v] for k, v in m.refs.items()}
    out = [bytes((0, c, i)) for c, k in enumerate(n["weapon"]) if c for i in range(k)]
    out += [bytes((1, c + 1, i)) for c, k in enumerate(n["armor"]) for i in range(k)]
    out += [bytes((1, 3, i)) for i in range(sum(n["unit"]))]
    out += [bytes((2, i, 5)) for i in range(sum(n["mag"]))]
    return out + [bytes((3, c, i)) for c, k in enumerate(n["tool"]) for i in range(k)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--part", default="0/1")
    ap.add_argument("--coeurs", default="0")
    ap.add_argument("--sortie", type=pathlib.Path)
    o = ap.parse_args()
    i, n = map(int, o.part.split("/"))
    tous = codes(o.gdi)
    sacs = [tous[k:k + 30] for k in range(0, len(tous), 30)][i::n]
    r = dict(objets=len(tous), sacs=[])
    print(len(tous), "objets ;", len(sacs), "sacs ici", flush=True)
    with Partie(o.gdi, o.nom, None, o.coeurs) as p:
        try:
            C.demarrer(p, 1)
            p.accelerer(False)
            piege.poser(p)
            for k, s in enumerate(sacs):
                f = C.fiche(p)
                C.classe(f, "HUmar")
                C.niveau_exp(p, f, 200)
                C.objets(f, [(x + bytes((0, 0, 1)) + bytes(6) if x[0] == 3 else x + bytes(9), struct.pack("<I", 0) if x[0] != 2 else b"\x14\0\0\0", False) for x in s])
                C.poser_fiche(p, f)
                C.aller(p, 1, 0, (0, 2))
                p.images(150)
                vus = struct.unpack("<B", p.lire(p.r32(gel500.PARTIE1), 1))[0]
                for b, a in (("START", 30), ("A", 30), ("DOWN", 15), ("A", 60)):
                    p.bouton(b, apres=a)
                ouvert = p.r32(p.r32(gel500.MENU) + 0x20)
                for _ in range(36):
                    p.bouton("DOWN", apres=14)
                if k % 4 == 0:
                    p.photo(f"sac-{k:02}")
                x = gel500.vivante(p)
                r["sacs"].append(dict(de=s[0].hex(), a=s[-1].hex(), menu=hex(ouvert), vus=vus, gel=x))
                print("  ", r["sacs"][-1], flush=True)
                if x:
                    raise Panne("GEL")
                for _ in range(5):
                    p.bouton("B", apres=20)
        except Panne as x:
            r["panne"] = str(x)
            print("PANNE", x, piege.lu(p) if p.p.poll() is None else "", flush=True)
        finally:
            r["fautes"] = p.fautes()
    print("fautes", r["fautes"][:6], "RÉUSSI" if "panne" not in r and not r["fautes"] else "RATÉ", flush=True)
    if o.sortie:
        o.sortie.write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str))
    return 1 if "panne" in r or r["fautes"] else 0


if __name__ == "__main__":
    sys.exit(main())
