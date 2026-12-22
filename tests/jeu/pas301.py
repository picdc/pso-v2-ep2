#!/usr/bin/env python3
"""Pas du jeu par seconde, DC et GC (docs/dc/421-recul-joueur.md §3, demande de l'utilisateur du 2026-12-22).

Pas : compteur de la boucle principale (DC 8C428D44, GC 805D15E4), celui de cadence300. Horloge : images vidéo de l'émulateur.
DC : rappel de Flycast à chaque vblank. GC : compteur de retours d'image de la bibliothèque VI (805D33D0). L'horloge murale
est notée pour vérifier que l'émulateur tourne à vitesse normale (ni avance rapide, ni ralenti).

  python3 -I tests/jeu/pas301.py --cote dc|gc --ecran N [--gdi DISC.gdi] [--dolphin DIR] [--duree 20] [--hz60] [--ville] --sortie F.json
"""
import argparse
import json
import pathlib
import struct
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import banc_gc_dc as B  # noqa: E402

GC_VI = 0x805D33D0                      # retours d'image (VI)
GC_TV = 0x800000CC                      # 0 NTSC, 1 PAL, 5 PAL 60
GC_MODE_VI, GC_EURGB60 = 0x805D3964, 0x804F5ED0      # mode vidéo courant ; mode 60 Hz du disque européen
FORET = (530.0, 14.0, -336.0)           # déclencheur de la vague de Booma (doc 380)


def dc(a, dit):
    import pilote
    import visite
    with pilote.Partie(a.gdi, "pas301", a.ecran, a.coeurs) as p:
        p.images(60)
        p.accelerer()
        B.dc_menu(p, visite, 1)

        def mesure(nom):
            p.images(120)
            p.accelerer(False)
            p.images(60)
            for _ in range(a.fois):
                n, t0 = 60 * a.duree, time.time()
                r = p.lua(f"""local m=flycast.memory; local a0, h0, der, sauts, pas = nil, os.time(), nil, {{}}, 0
                  return function(k)
                    local v = m.read32({visite.TRAMES})
                    if not a0 then a0, der, k0 = v, v, k; dv = k end
                    if v ~= der then local d = k - dv; sauts[d] = (sauts[d] or 0) + 1; dv = k; der = v end
                    if k - k0 >= {n} then local s = ''; for d, c in pairs(sauts) do s = s..d..':'..c..',' end
                      return true, (v - a0)..' '..(k - k0)..' '..s end
                    return false end""", 60 + 3 * a.duree)
                pas, im, s = (r.split() + [""])[:3]
                dit(nom, int(pas), int(im), time.time() - t0, s)
            p.accelerer()

        mesure("vaisseau")
        B.dc_aller(p, visite, 1, (0, 2), 3)
        mesure("foret")
        j = p.r32(visite.JOUEUR)
        B.dc_ecrire(p, j + B.DC["pos"], struct.pack("<3f", *FORET))
        dit.monstres = len(B.dc_attendre_monstres(p, j, 1800))
        p.lua(f"flycast.memory.write16({j + B.DC['pvmax']},9999); flycast.memory.write16({j + B.DC['pv']},9999)")
        mesure(f"foret, {dit.monstres} monstres")


def gc_60hz(c):
    """B tenu au démarrage : le jeu demande « Would you like to display in 60 » ; A sur YES."""
    c._ecrire("PRESS B")
    time.sleep(25)
    c._ecrire("RELEASE B")
    for _ in range(10):
        c.bouton("A", apres=3)
        if c.mem.u32(GC_MODE_VI) == GC_EURGB60:
            return
    raise B.dolphin.Panne("GC : mode 60 Hz non choisi")


def gc(a, dit):
    D = B.dolphin
    nom = next(n for n in dir(D) if isinstance(getattr(D, n), str) and "EmulationSpeed = 0.0" in getattr(D, n))
    setattr(D, nom, getattr(D, nom).replace("EmulationSpeed = 0.0", "EmulationSpeed = 1.0"))
    vt = B.vtables_gc()
    with D.Console("pas301", str(B.P220 / "carte-gc"), str(D.ISO), ecran=a.ecran, coeurs=a.coeurs, dossier=a.dolphin) as c:
        if a.hz60:
            gc_60hz(c)
        B.gc_ville(c, 1)
        m = c.mem

        def lire():
            t = time.time()
            r = m.lirev([(B.GC_TRAMES, 4), (GC_VI, 4)])
            return struct.unpack(">I", r[0])[0], struct.unpack(">I", r[1])[0], (t + time.time()) / 2

        def mesure(nom):
            time.sleep(5)
            for _ in range(a.fois):
                x = lire()
                time.sleep(a.duree)
                y = lire()
                dit(nom, y[0] - x[0], y[1] - x[1], y[2] - x[2], f"tv {m.u32(GC_TV)}")

        mesure("vaisseau")
        if a.ville:
            return
        m.w32(B.GC_DIFFICULTE, 3)
        B.gc_aller(c, 1, (0, 2))
        mesure("foret")
        j = m.u32(B.GC_JOUEURS)
        n = len(B.gc_attendre_monstres(c, vt, 60, j, FORET))
        m.ecrirev([(j + B.GC["pvmax"], struct.pack(">H", 9999)), (j + B.GC["pv"], struct.pack(">H", 9999))])
        mesure(f"foret, {n} monstres")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cote", choices=("dc", "gc"), required=True)
    ap.add_argument("--ecran", type=int, required=True)
    ap.add_argument("--gdi")
    ap.add_argument("--dolphin")
    ap.add_argument("--coeurs", default="4-7")
    ap.add_argument("--duree", type=int, default=20)
    ap.add_argument("--fois", type=int, default=2)
    ap.add_argument("--hz60", action="store_true", help="GC : mode 60 Hz, choisi au démarrage")
    ap.add_argument("--ville", action="store_true", help="GC : vaisseau seulement")
    ap.add_argument("--sortie", required=True)
    a = ap.parse_args()
    out = []

    def dit(nom, pas, images, mur, note=""):
        out.append(dict(lieu=nom, pas=pas, images=images, mur=round(mur, 2), note=note))
        print(f"{a.cote} {nom:22} {pas:5} pas {images:5} images {mur:6.2f} s ; images/s {images / mur:6.2f} ; "
              f"pas/image {pas / images:.4f} ; pas/s murale {pas / mur:6.2f} ; {note}", flush=True)
        pathlib.Path(a.sortie).write_text(json.dumps(out, indent=1))

    (dc if a.cote == "dc" else gc)(a, dit)


if __name__ == "__main__":
    main()
