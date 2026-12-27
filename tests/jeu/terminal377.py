#!/usr/bin/env python3
"""Phase 377 (docs/dc/583-suites-377.md) : q424 et q429 et leurs terminaux (capsules 0x229 du GC).

  PSO_NEWSERV=../scratch/p377b/ns429 python3 -I tests/jeu/terminal377.py DISC.gdi NOM --quete 429 [--etiquette 205 --etage 4] [--coeur 7]

Une console en ligne ; la quête, faite des fichiers de l'image, est la seule de la dernière catégorie du serveur (hors du dépôt).
Sans --etiquette : la quête est finie sans toucher un terminal : tous les monstres des deux étages, la sphère de fin (étiquette 2000), puis
le Labo ; r254 doit passer à 1. Avec --etiquette : le joueur va devant le premier terminal de l'étage qui la porte et appuie sur A deux
fois (0 : devant chaque terminal muet, une fois) ; on relève les registres avant et après, et si le joueur peut encore marcher."""
import argparse
import contextlib
import json
import math
import pathlib
import struct
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import quatre370 as Q  # noqa: E402
import quete373  # noqa: E402
import temple359 as T  # noqa: E402
import tour416  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402

ETAGES = {424: (1, 2), 429: (3, 4)}
TERMINAL, SPHERE, FIN = 0x8B, 0x15, 2000
SUIVIS = {"temps": 88, "salles": 126, "reussi": 254, "echoue": 253, "r230": 230, "r231": 231, "r98": 98, "restant": 90}


def places(p, etage, genre, etiquette):
    """Objets vivants de l'étage de ce type et de cette étiquette (param4) : l'identifiant suit le rang de la fiche."""
    no = struct.unpack("<18i", p.lire(D.OBJETS, 72))
    f = p.lire(p.r32(D.FICHES_O) + 68 * sum(no[:etage]), 68 * no[etage])
    rangs = [k for k in range(no[etage]) if struct.unpack_from("<H", f, 68 * k)[0] == genre and struct.unpack_from("<i", f, 68 * k + 0x34)[0] == etiquette]
    ids = {0x4000 + sum(no[:etage]) + k for k in rangs}
    return [o for o in tour416.taches(p, "") if struct.unpack("<H", p.lire(o + D.ID, 2))[0] in ids]


def au_bout(p, etage):
    """Le terminal muet (étiquette 0) posé sur la sphère de fin : celle-ci n'est pas un objet vivant, TQuestColCtrl la garde."""
    no = struct.unpack("<18i", p.lire(D.OBJETS, 72))
    f = p.lire(p.r32(D.FICHES_O) + 68 * sum(no[:etage]), 68 * no[etage])
    lieu = lambda k: struct.unpack_from("<H", f, 68 * k + 12) + struct.unpack_from("<f4xf", f, 68 * k + 16)
    fins = {lieu(k) for k in range(no[etage]) if struct.unpack_from("<H", f, 68 * k)[0] == SPHERE and struct.unpack_from("<i", f, 68 * k + 0x34)[0] == FIN}
    ids = {0x4000 + sum(no[:etage]) + k for k in range(no[etage]) if struct.unpack_from("<H", f, 68 * k)[0] == TERMINAL and lieu(k) in fins}
    return [o for o in tour416.taches(p, "Computer") if struct.unpack("<H", p.lire(o + D.ID, 2))[0] in ids]


def registres(p):
    return {k: tour416.registre(p, n) for k, n in SUIVIS.items()}


def libre(p):
    """Le joueur avance-t-il encore au stick ? Distance parcourue, au mieux de quatre directions."""
    pos = lambda: struct.unpack("<3f", p.lire(enligne.moi(p) + D.POS, 12))
    r = 0
    for x in "ikjl":
        a = pos()
        p.touche("keydown", x)
        p.images(40)
        p.touche("keyup", x)
        p.images(10)
        r = max(r, math.dist(a, pos()))
    return round(r, 1)


def tenir_devant(p, o, d, n):
    """Le joueur tenu à d devant l'objet o, tourné vers lui, dans sa salle ; A à l'image 90. Rend la distance à la fin."""
    x, y, z = struct.unpack("<3f", p.lire(o + D.POS, 12))
    an, j = p.r32(o + D.ANGLE) & 0xFFFF, enligne.moi(p)
    t = an * math.pi / 0x8000
    w = [struct.unpack("<I", struct.pack("<f", v))[0] for v in (x + d * math.sin(t), y, z + d * math.cos(t))]
    pose = " ".join(f"m.write32({j + q + 4 * k}, {w[k]})" for q in (D.POS, D.AVANT) for k in range(3))
    b = 1 << D.BOUTONS["A"]
    p.lua(f"""local m = flycast.memory return function(k)
        if k < 90 then {pose} m.write32({j + D.ANGLE}, {an + 0x8000 & 0xFFFF})
          m.write16({j + D.SALLE_J}, m.read16({o + D.SALLE})) m.write16({j + D.SALLE}, m.read16({o + D.SALLE})) end
        if k == 90 then flycast.input.pressButtons(1, {b}) elseif k == 96 then flycast.input.releaseButtons(1, {b}) end
        return k >= {n} end""", 60)
    return round(math.dist((x, y, z), struct.unpack("<3f", p.lire(j + D.POS, 12))), 1)


def terminal(p, o, r):
    e = o.etage
    enligne.aller(p, e)
    T.sans_mort_subite(p)
    for _ in range(40):                                    # la scène d'entrée de l'étage
        r["libre_avant"] = libre(p)
        if r["libre_avant"] >= 5:
            break
        p.bouton("A", apres=60)
    fin = au_bout(p, e)                                    # posé sur la sphère de fin : s'en approcher lance la scène de fin
    c = [x for x in places(p, e, TERMINAL, o.etiquette) if x not in fin]
    print("terminaux", [hex(x) for x in c], "registres", registres(p), "libre", r["libre_avant"], flush=True)
    if not c:
        raise Panne("terminal introuvable")
    r["essais"] = []
    for n, q in enumerate(c if o.etiquette == 0 else c[:1] * 2):    # 0 : tous les terminaux muets de l'étage, un appui chacun
        p.lua(f"return function(k) flycast.memory.write16({enligne.moi(p) + D.PV}, 1500) return k >= 2 end")
        x, y, z = struct.unpack("<3f", p.lire(q + D.POS, 12))
        D.aller_sur(p, x, y + 2, z + 14, 30)
        a = registres(p)
        p.photo(f"t{n}-0")
        d = tenir_devant(p, q, 12, 150)
        print("     terminal en", [round(v) for v in (x, y, z)], "distance au terminal", d, "drapeaux", hex(p.r32(q + D.DRAPEAUX)), flush=True)
        if d > 25:
            raise Panne(f"le joueur n'est pas devant le terminal : {d}")
        for k in range(1, 4):
            p.images(40)
            p.photo(f"t{n}-{k}")
        for _ in range(o.appuis):                          # les fenêtres
            p.bouton("A", apres=45)
        p.images(300)
        p.photo(f"t{n}-5")
        x = dict(avant=a, apres=registres(p), libre=libre(p), etage=p.r32(enligne.ETAGE))
        r["essais"].append(x)
        print("     essai", n, {k: (a[k], v) for k, v in x["apres"].items() if v != a[k]}, "libre", x["libre"], "étage", x["etage"], flush=True)
        if x["libre"] < 5:
            p.images(3600)                                 # deux minutes de plus : l'attente finit-elle ?
            x["libre_ensuite"] = libre(p)
            p.photo(f"t{n}-6")
            print("     deux minutes plus tard : libre", x["libre_ensuite"], registres(p), flush=True)
            return


def finir(p, k, t, o, r):
    for e in ETAGES[o.quete]:
        enligne.aller(p, e)
        k.etage = e
        k.ps = [p]
        T.SANS_VAGUE.clear()
        T.VUS.clear()
        T.SANS_VAGUE.update(T.sans_vague(p, e))
        for _ in range(4):
            k.vider(t, T.arrets(p), 1.0)
            if not T.restants(D.releve(p), e):
                break
        r.setdefault("etages", {})[e] = dict(bilan=T.bilan(D.releve(p), e), restants=T.restants(D.releve(p), e), registres=registres(p))
        print("étage", e, r["etages"][e], flush=True)
        p.photo(f"vide-{e}")
    c = au_bout(p, ETAGES[o.quete][1])
    print("terminal du bout, à la place de la sphère de fin :", len(c), flush=True)
    drapeaux = [w for w in D.releve(p)["interrupteurs"]]
    r["interrupteurs"] = drapeaux
    if not c:
        raise Panne("sphère de fin introuvable")
    x, y, z = struct.unpack("<3f", p.lire(c[0] + D.POS, 12))
    D.aller_sur(p, x + 30, y, z, 30)
    D.aller_sur(p, x, y, z, 60)
    for n in range(40):
        p.bouton("A", apres=45)
        if n % 6 == 0:
            p.photo(f"fin-{n:02}")
        if tour416.registre(p, 254):
            break
    p.images(400)
    r["reussi"], r["libre_fin"] = registres(p), libre(p)
    print("fin", r["reussi"], "libre", r["libre_fin"], flush=True)
    enligne.aller(p, 0)
    p.images(400)
    p.photo("labo")
    r["labo"] = registres(p)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--quete", type=int, choices=sorted(ETAGES), required=True)
    ap.add_argument("--etiquette", type=int)
    ap.add_argument("--etage", type=int)
    ap.add_argument("--coeur", default="7")
    ap.add_argument("--atp", type=int, default=30000)
    ap.add_argument("--appuis", type=int, default=16, help="nombre de A après l'usage du terminal")
    o = ap.parse_args()
    k, r = Q.Banc(ETAGES[o.quete][0], o.atp), dict(quete=o.quete, etiquette=o.etiquette)
    with contextlib.ExitStack() as pile, ThreadPoolExecutor(4) as t:
        p = pile.enter_context(Partie(o.gdi, o.nom, None, o.coeur, serveur=True, console=1))
        k.noms, k.nb = {p: "A"}, 1
        try:
            Q.preparer(p, "HUcast", o.atp)
            creer_ep2(p)
            quete373.prendre(k, p, [], t)
            r["debut"] = registres(p)
            if o.etiquette is not None:
                terminal(p, o, r)
            else:
                finir(p, k, t, o, r)
        except Exception as x:  # noqa: BLE001
            r["panne"] = repr(x)
            print("PANNE", repr(x), traceback.format_exc()[-900:], flush=True)
            if p.p.poll() is None:
                with contextlib.suppress(Exception):
                    p.photo("panne")
        (p.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    ok = "panne" not in r and (all(x["libre"] >= 5 for x in r["essais"]) if o.etiquette is not None else r["reussi"]["reussi"] == 1)
    print("RÉUSSI" if ok else "RATÉ", o.quete, "finie sans terminal" if o.etiquette is None else f"étiquette {o.etiquette}")
    return not ok


if __name__ == "__main__":
    sys.exit(main())
