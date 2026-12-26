"""Phase 369 (docs/dc/567) : règles qui ne connaissaient que les zones de l'épisode 1, à deux consoles en ligne, partie « Ver.2 Episode 2 ».

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/regles369.py IMAGE.gdi NOM [--etages 1,3,5] [--arene 12] [--coeurs 4-5,6-7]

Aux étages demandés, A pose un piège de dégâts par la fonction du jeu (6x83) sur un monstre : les deux consoles doivent avoir le même piège,
les dégâts du Ver.2 (700 x facteur de la zone x 1, 3, 5, 7) et le même monstre blessé. Un coup « vol d'expérience » (sorte 3) en rapporte.
Dans l'arène : pas de piège, et le même coup sur le boss ne rapporte rien. Le coup est la vraie fonction 8C048F80, avec la sorte
écrite sur le joueur au lieu d'une arme."""
import argparse
import json
import pathlib
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import appel_local as L  # noqa: E402
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import visite  # noqa: E402
from enligne import ENTITES, NB_ENTITES  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Partie  # noqa: E402
from version import journal  # noqa: E402

POSER, ATTAQUE, PIEGES = 0x8C023628, 0x8C048F80, 0x74C      # player_place_trap_6x83, receive_player_attack, compteurs du joueur
SOUFFLE, SORTE, DOSE, STATS = 0x364, 0x302, 0x304, 0x184
FACTEUR = {1: 1.0, 2: 1.0, 3: 1.15, 4: 1.15, 5: 1.3, 6: 1.3, 7: 1.3, 8: 1.3, 9: 1.3, 10: 1.45, 11: 1.45}


def f32(p, a):
    return round(struct.unpack("<f", p.lire(a, 4))[0], 1)


def les_pieges(p):
    """[(adresse, sorte, dégâts)] des TOMineTrap de cette console : reconnus à leur nom."""
    v = p.lua(f"""local m, r, w = flycast.memory, {{}}, {{string.byte("TOMineTrap", 1, 10)}}
      for i = 0, m.read32({NB_ENTITES}) - 1 do
        local q = m.read32({ENTITES} + 4 * i)
        if q > 0x8C000000 and q < 0x8D000000 then
          local n, ok = m.read32(q), true
          if n < 0x8C010000 or n >= 0x8D000000 then ok = false end
          for k = 1, 10 do if ok and m.read8(n + k - 1) ~= w[k] then ok = false end end
          if ok and m.read8(n + 10) == 0 then r[#r + 1] = q end
        end
      end
      return table.concat(r, ",")""")
    return [(q, p.r32(q + SOUFFLE), f32(p, q + SOUFFLE + 4)) for q in map(int, filter(None, v.split(",")))]


def exp(p):
    return p.r32(p.r32(enligne.moi(p) + STATS) + 0x1C)


def w16(p, a, v):
    p.lua(f"flycast.memory.write16({a},{v})")


def vol(p, cible):
    """EXP gagnée par le coup de sorte 3, et PV perdus par la cible."""
    j = enligne.moi(p)
    n = exp(p)
    s, d = p.lire(j + SORTE, 2), p.lire(j + DOSE, 2)
    w16(p, j + SORTE, 3)
    w16(p, j + DOSE, 10)
    L.appeler(p, ATTAQUE, cible, j, 0)
    w16(p, j + SORTE, int.from_bytes(s, "little"))
    w16(p, j + DOSE, int.from_bytes(d, "little"))
    p.images(5)
    return exp(p) - n


def etage(a, b, e, r):
    for p in (a, b):
        enligne.aller(p, e)
    x = dict(etage=e)
    r.append(x)
    if not D.chercher(a):
        x["faute"] = "aucun monstre"
        return
    for _ in range(40):                                     # le jeu ignore tout coup sur une cible protégée (elle apparaît, par exemple)
        viv = [(i, v) for i, v in D.releve(a)["vivants"].items() if not v["mort"]]
        libres = [x for x in viv if not a.r32(x[1]["o"] + D.DRAPEAUX) & 0x4000000]
        if libres:
            break
        D.aller_sur(a, *viv[0][1]["pos"])
        a.images(30)
    x["proteges"] = [len(viv) - len(libres), len(viv)]
    i, m = (libres or viv)[0]
    D.aller_sur(b, *m["pos"])
    x["vol"] = vol(a, m["o"])
    D.aller_sur(a, *m["pos"])
    j = enligne.moi(a)
    a.w32(j + PIEGES, 0x05050505)
    pv = {q: D.releve(p)["vivants"].get(i, {}).get("pv") for p, q in ((a, "a"), (b, "b"))}
    L.appeler(a, POSER, j, 0)
    vus = {"a": None, "b": None}
    for _ in range(40):
        for p, q in ((a, "a"), (b, "b")):
            t = les_pieges(p)
            if t and not vus[q]:
                vus[q] = t[0][1:]
                p.photo(f"piege{e}-{q}")
        if all(vus.values()):
            break
        a.images(3)
    x["pieges"] = vus
    for _ in range(40):                                     # il attend un monstre, puis explose
        a.images(20)
        if not les_pieges(a) and not les_pieges(b):
            break
    apres = {q: D.releve(p)["vivants"].get(i, {}).get("pv") for p, q in ((a, "a"), (b, "b"))}
    x["pv"] = [pv, apres]
    x["voulu"] = round(700 * FACTEUR[e] * 3, 1)              # Hard
    print(x, flush=True)


def arene(a, b, e, r):
    for p in (a, b):
        enligne.aller(p, e)
    x = dict(arene=e)
    r.append(x)
    boss = None
    for _ in range(60):
        a.images(60)
        v = [m for m in D.releve(a)["vivants"].values() if not m["mort"] and m["pv"] > 100]
        if v:
            boss = max(v, key=lambda m: m["pv"])
            break
    if not boss:
        x["faute"] = "boss absent"
        return
    x["pv"] = boss["pv"]
    x["vol"] = vol(a, boss["o"])
    j = enligne.moi(a)
    a.w32(j + PIEGES, 0x05050505)
    L.appeler(a, POSER, j, 0)
    x["pieges"] = 0
    for _ in range(10):
        a.images(3)
        x["pieges"] = max(x["pieges"], len(les_pieges(a)), len(les_pieges(b)))
    a.photo("arene")
    print(x, flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--etages", type=lambda s: [int(x) for x in s.split(",")], default=[1, 3, 5])
    ap.add_argument("--arene", type=int, default=12)
    ap.add_argument("--coeurs", default="4-5,6-7")
    o = ap.parse_args()
    c, r = o.coeurs.split(","), []
    with Partie(o.gdi, o.nom + "-a", None, c[0], serveur=True) as a, Partie(o.gdi, o.nom + "-b", None, c[1], chez=a, console=2) as b, \
            ThreadPoolExecutor(2) as t:
        try:
            for x in [t.submit(D.preparer, a, False), t.submit(D.preparer, b, False)]:
                x.result()
            creer_ep2(a)
            multi.rejoindre(b)
            L.installer(a)
            for e in o.etages:
                etage(a, b, e, r)
            arene(a, b, o.arene, r)
        except Exception as x:  # noqa: BLE001
            r.append(dict(faute=repr(x)))
            for p in (a, b):
                if p.p.poll() is None and p.x.poll() is None:
                    p.photo("panne")
        s = journal(a, r"Error (processing|in client)|Ignored error|not updated")[:30]
        (a.d / "resultat.json").write_text(json.dumps(dict(r=r, serveur=s), indent=1, ensure_ascii=False))
    ok = not s
    for x in r:
        if "faute" in x:
            ok = False
        elif "arene" in x:
            ok &= x["vol"] == 0 and x["pieges"] == 0
        else:
            p = x["pieges"]
            ok &= x["vol"] > 0 and p["a"] == p["b"] == (1, x["voulu"])
        print(x)
    print(*s, sep="\n")
    print("RÉUSSI" if ok else "RATÉ", len(s), "erreurs du serveur")
    return not ok


if __name__ == "__main__":
    sys.exit(main())
