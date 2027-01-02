#!/usr/bin/env python3
"""Phase 501 (docs/dc/647-alignement-statique.md) : fiches de PNJ (opcode F841) de deux quêtes hors ligne, sur le Flycast strict.

  python3 -I tests/jeu/fiche501.py --image DISC.gdi --sortie DIR --quete quest22|vr222 [--ecran 95] [--coeurs 6-7]

La quête est prise au guichet, ses premiers dialogues sont passés. Puis le gestionnaire que la table des opcodes de l'image donne à F841 est
appelé pour chaque étiquette de fiche du script ; la fiche copiée en 8C4E8C54 est comparée au fichier. Aucune faute du mode strict n'est admise.
Écran :93 à :99, console d'essai. Rien n'est écrit sur le disque."""
import argparse
import json
import pathlib
import re
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools"), str(ICI.parents[1] / "tools/dc")]
import appel_local  # noqa: E402
import banc_gc_dc as B  # noqa: E402
import gdi_build  # noqa: E402
import pilote  # noqa: E402
import quete341 as Q  # noqa: E402
import visite  # noqa: E402
from convert import prs  # noqa: E402
from quete390 import EN_QUETE, entites, nom, prendre  # noqa: E402

OPCODE, CODE, LABELS, FICHE = 0x8C323FD4, 0x8C4EBF00, 0x8C4EBF04, 0x8C4E8C54
QUETES = {"quest22": (1, Q.BESOINS[22]), "vr222": (2, (0x52,))}


def fiches(image, quete):
    """{étiquette: (décalage dans le script, 0x50 octets)} des fiches que vise F841."""
    d = bytes(gdi_build.open_image(image).read_file(f"PSO/QUEST/{quete.upper()}_E.BIN"))
    if struct.unpack_from("<I", d)[0] != 0x1D4:
        d = bytes(prs.decompress(d))
    a, t, s = struct.unpack_from("<3I", d)
    lab, code = struct.unpack_from(f"<{(s - t) // 4}I", d, t), d[a:t]
    num = {struct.unpack_from("<H", code, m.end())[0] for m in re.finditer(b"\xF8\x41", code[:-3])}
    return {n: (lab[n], code[lab[n]:lab[n] + 0x50]) for n in sorted(num) if n < len(lab) and lab[n] + 0x50 <= len(code)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--image", required=True)
    ap.add_argument("--sortie", required=True, type=pathlib.Path)
    ap.add_argument("--quete", required=True, choices=sorted(QUETES))
    ap.add_argument("--ecran", type=int, default=95)
    ap.add_argument("--coeurs", default="6-7")
    a = ap.parse_args()
    if not 93 <= a.ecran <= 99:
        ap.error("écran :93 à :99")
    a.sortie.mkdir(parents=True, exist_ok=True)
    pilote.F = Q.FLYCAST
    pilote.BASES = {k: Q.FLYCAST / f"base-essai{k if k > 1 else ''}" for k in (1, 2, 3)}    # jamais le dossier personnel « base »
    pilote.BASE = pilote.BASES[1]
    episode, besoins = QUETES[a.quete]
    res = dict(quete=a.quete)

    def photo(s):
        p.photo("x").replace(a.sortie / f"{a.quete}-{s}.png")

    with pilote.Partie(a.image, f"p501-{a.quete}", a.ecran, a.coeurs) as p:
        try:
            p.images(60)
            p.accelerer()
            B.dc_menu(p, visite, episode)
            p.images(200)
            for f in besoins:
                Q.pose(p, f)
            prendre(p, a.image, a.quete, photo)
            Q.dialogues(p, 60)
            photo("debut")
            res["en_quete"], res["pnj"] = p.r32(EN_QUETE), sorted({nom(p, o) for o in entites(p)})
            appel_local.installer(p)
            fn, code, lab = p.r32(OPCODE), p.r32(CODE), p.r32(LABELS)
            res["gestionnaire"], res["fiches"] = f"{fn:08X}", {}
            for n, (o, veut) in fiches(a.image, a.quete).items():
                B.dc_ecrire(p, FICHE, bytes(0x50))
                appel_local.appeler(p, fn, n)
                src = code + p.r32(lab + 4 * n)
                res["fiches"][n] = dict(reste=src % 4, juste=bytes(p.lire(FICHE, 0x50)) == veut and src == code + o)
            p.images(300)
            photo("fin")
        except (pilote.Panne, StopIteration) as e:
            res["panne"] = repr(e)[:600]
        res["fautes"] = p.fautes()[:5]
    ok = "panne" not in res and not res["fautes"] and res["fiches"] and all(f["juste"] for f in res["fiches"].values())
    res["verdict"] = "bon" if ok else "mauvais"
    (a.sortie / f"{a.quete}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps(res, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
