#!/usr/bin/env python3
"""Phase 381 (docs/dc/608) : une quête servie qu'on ne peut pas rejoindre en cours, à deux, trois ou quatre consoles, étage par étage.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/quatre381.py IMAGE.gdi NOM --quete 498 --etages 5,11 [--nb 4] [--depart 15] [--vraie-fin 17] [--part .7] [--ta] [--chef-part]

Tous entrent dans la partie, A prend la quête, tous passent l'introduction, puis chaque étage : arrivée ensemble, une part des monstres
vaincue avec les coups du jeu (Banc.vider), accord des consoles (deux346) et mémoire (sonde370) en route. Entre deux étages, D fait un
aller-retour en ville pendant que les autres se battent. --chef-part : A est coupé avant la fin du dernier étage. --ta : volume du TA,
toutes les consoles devant les monstres, huit directions (32 Mo de Flycast : mémoire non jugée). Compte des fichiers de /PSO/EP2 vu par le jeu."""
import argparse
import contextlib
import json
import pathlib
import re
import struct
import sys
import tempfile
import traceback
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import joindre378 as J  # noqa: E402
import multi  # noqa: E402
import piege  # noqa: E402
import pilote  # noqa: E402
import quatre370 as Q  # noqa: E402
import scenes  # noqa: E402
import ta340 as TA  # noqa: E402
import temple359 as T  # noqa: E402
import terminaux379 as X  # noqa: E402
import tour416  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from quete390 import EN_QUETE  # noqa: E402
from version import journal  # noqa: E402

VARIANTE = 0x8C45C908


def registres(p):
    """Du script des « Maximum Attack 4 » : monstres vaincus, temps (s), échec, réussite."""
    b = p.r32(tour416.REGISTRES)
    return {f"r{i}": p.r32(b + 4 * i) for i in (118, 110, 111, 253, 254)}


def vivants(p):
    """{identifiant: (classe, PV, place)} des monstres encore debout : ce que le banc n'arrive pas à vaincre."""
    return {hex(i): (hex(v["vt"]), v["pv"], [round(q) for q in v["pos"]]) for i, v in D.releve(p)["vivants"].items() if not v["mort"]}


def vider(k, t, points, part):
    """Banc.vider, puis les monstres qu'il laisse après deux coups manqués (Gi Gue : il vole, et sa barrière rend « MISS ») : on insiste,
    et la vague suivante sort. Recommence tant que la part n'est pas atteinte et que des monstres tombent."""
    k.vider(t, points, part)
    for _ in range(8):
        m, total = T.bilan(D.releve(k.ps[0]), k.etage)
        if m >= int(part * total):
            return
        for _ in range(60):
            v = list(vivants(k.ps[0]))
            if not v:
                break
            list(t.map(lambda p: D.frapper(p, int(v[0], 16), 300), k.ps))
            list(t.map(lambda p: D.tenir(p, 30), k.ps))
        k.vider(t, T.arrets(k.ps[0]), part)
        n = T.bilan(D.releve(k.ps[0]), k.etage)[0]
        print(f"     insisté : {m} puis {n} morts sur {total}", flush=True)
        if n == m:
            return


def jouer(o):
    c, classes, r = o.coeurs.split(","), o.classes.split(","), dict(quete=o.quete, etages=o.etages, nb=o.nb, verif={})
    k = Q.Banc(o.etages[0], o.atp)
    k.nb = o.nb
    if o.ta:
        with tempfile.TemporaryDirectory() as d:
            Q.CODE_TA = TA.construire(pathlib.Path(d))
        pilote.CFG = pilote.CFG.replace("[config]\n", "[config]\nDreamcast.RamMod32MB = yes\n")

    def lancee(p):
        return p.r32(p.r32(tour416.REGISTRES) + 4 * o.lancee)

    def dire(quoi, bon):
        r["verif"][quoi] = bool(bon)
        print("BON  " if bon else "FAUX ", quoi, flush=True)
    with contextlib.ExitStack() as pile, ThreadPoolExecutor(4) as t:
        b = pile.enter_context(Partie(o.gdi, o.nom + "-b", None, c[min(1, o.nb - 1)], serveur=True, console=1))
        a = b if o.nb == 1 else pile.enter_context(Partie(o.gdi, o.nom + "-a", None, c[0], chez=b, console=2))
        autres = [b][:o.nb - 1] + [pile.enter_context(Partie(o.gdi, f"{o.nom}-{n}", None, c[i], chez=b, console=i + 1)) for i, n in ((2, "c"), (3, "d"))[:max(o.nb - 2, 0)]]
        k.noms, k.serveur = dict(zip([a, *autres], "ABCD")), b.d
        try:
            for p, cl in zip([a, *autres], classes):
                Q.preparer(p, cl, o.atp)
                if p is a:
                    creer_ep2(a)
                    nom_a = re.findall(r"Sending to (C-\w+) ", (b.d / "serveur/newserv.log").read_text(errors="replace"))[-1]
                else:
                    multi.rejoindre(p)
            k.ps = [a, *autres]
            if o.table:
                r["fichiers"] = [p.r32(o.table) for p in k.ps]
                print("     fichiers de /PSO/EP2 vus par le jeu", r["fichiers"], flush=True)
            b.ordre(f"on {nom_a} cc $quest {9000 + o.quete}")   # A nommé : le serveur refuse un ordre nu quand ils sont plusieurs
            for p in k.ps:
                enligne.attendre(p, lambda p=p: p.r32(EN_QUETE) and enligne.moi(p), "quête reçue")
            list(t.map(lambda p: p.images(500), k.ps))
            for p in k.ps:
                with contextlib.suppress(Panne):
                    tour416.avancer(p, 14, "intro", une_sur=14)
            for n in range(o.pnj):                            # équipiers $npc : réservés à un seul humain (règle du serveur)
                b.ordre(f"on {nom_a} cc $npc {scenes.MODELES[n]} {n + 1}", 40)
                enligne.attendre(a, lambda n=n: a.r32(D.visite.JOUEUR + 4 * n + 4), "PNJ créé", 20)
                a.images(60)
            k.releves("quête commencée")
            for i, e in enumerate(o.etages):
                k.etage = e
                list(t.map(lambda p: enligne.aller(p, e), k.ps))
                for n in range(1, o.pnj + 1):                 # modèle du PNJ chargé : la mesure vaut avec les quatre
                    enligne.attendre(a, lambda n=n: (q := a.r32(D.visite.JOUEUR + 4 * n)) and a.r32(q + 0xBC4) == 0, f"modèle du PNJ {n}", 30)
                k.releves(f"arrivée étage {e}")
                print("     étage", e, "variante", [p.r32(VARIANTE) for p in k.ps], flush=True)
                T.SANS_VAGUE.clear()
                T.SANS_VAGUE.update(T.sans_vague(a, e))
                points = T.arrets(a)
                if o.depart and i == 0:                       # terminal du départ : la mission et le chrono commencent quand tous ont dit « Yes »
                    vus = []
                    if o.un_par_un:                           # chacun son tour : rien ne part tant qu'il manque un « Yes »
                        for p in k.ps[:-1]:
                            vus.append(X.utiliser(p, o.depart, "depart", lambda m: 0))
                            list(t.map(lambda p: p.images(900), k.ps))
                            dire("il manque un « Yes » : mission pas commencée", not any(lancee(p) for p in k.ps))
                    vus += list(t.map(lambda p: X.utiliser(p, o.depart, "depart", lambda m: 0), k.ps[-1:] if o.un_par_un else k.ps))
                    list(t.map(lambda p: p.images(900), k.ps))
                    r["depart"] = vus, [registres(p) for p in k.ps]
                    print("     terminal du départ", *r["depart"], flush=True)
                    dire("mission commencée partout", all(lancee(p) for p in k.ps))
                for p in k.ps:
                    p.photo(f"etage{e:02}")
                vider(k, t, points, o.part / 2)
                if not o.ta:
                    x = k.ps[-1]                              # aller-retour en ville pendant le combat
                    k.ps.remove(x)                            # une seule main par console : x ne se bat pas pendant ce temps
                    try:
                        with k.combat(f"{k.noms[x]} en ville et retour"):
                            enligne.aller(x, 0)
                            x.images(120)
                            enligne.aller(x, e)
                    finally:
                        k.ps.append(x)
                    k.releves(f"{k.noms[x]} revenu, étage {e}")
                    D.aller_sur(x, *struct.unpack("<3f", a.lire(enligne.moi(a) + D.POS, 12)), 200)
                dire(f"accord mi-étage {e}", k.accord(f"mi-étage {e}"))
                if o.chef_part and i == len(o.etages) - 1:
                    a.p.kill()
                    a.p.wait()
                    k.ps.remove(a)
                    k.nb = 0                                  # plus de mesure du TA
                    for _ in range(90):
                        if all(sum(bool(p.r32(D.visite.JOUEUR + 4 * n)) for n in range(4)) == o.nb - 1 for p in k.ps):
                            break
                        list(t.map(lambda p: p.images(60), k.ps))
                    else:
                        raise Panne("départ du chef pas vu")
                    print("     A parti", flush=True)
                vider(k, t, points, o.part)
                for _ in range(4 if o.vraie_fin else 0):      # vraie fin : la quête compte tous les monstres de tous ses étages
                    if not T.restants(D.releve(a), e):
                        break
                    k.vider(t, T.arrets(a), 1.0)
                if o.vraie_fin:
                    print("     restants", T.restants(D.releve(a), e), "registres", [registres(p) for p in k.ps], flush=True)
                r.setdefault("bilans", {})[e] = T.bilan(D.releve(k.ps[0]), e)
                print("     bilan", r["bilans"][e], "encore debout", vivants(k.ps[0]), flush=True)
                dire(f"part voulue à l'étage {e} : {r['bilans'][e]}", r["bilans"][e][0] >= int(o.part * r["bilans"][e][1]))
                dire(f"accord étage {e}", k.accord(f"fin étage {e}"))
            if o.vraie_fin:                                   # r254 (réussite) est posé par le terminal de la fin, jamais par le banc
                print("     terminal de la fin", X.utiliser(a, o.vraie_fin, "fin", lambda m: 0), flush=True)
                for _ in range(60):
                    if all(registres(p)["r254"] == 1 for p in k.ps):
                        break
                    list(t.map(lambda p: p.bouton("A", apres=30), k.ps))
                r["fin"] = [registres(p) for p in k.ps]
                dire(f"vraie fin : r254 = 1 partout {r['fin']}", all(x["r254"] == 1 for x in r["fin"]))
                for p in k.ps:
                    p.photo("vraie-fin")
            if o.pnj:
                dire("PNJ présents", all(a.r32(D.visite.JOUEUR + 4 * n) for n in range(1, o.pnj + 1)))
            dire("tous en quête", all(p.r32(EN_QUETE) for p in k.ps))
        except Exception as x:  # noqa: BLE001 — l'état des consoles est utile
            r["panne"] = repr(x)
            print("PANNE", repr(x), traceback.format_exc()[-1000:], flush=True)
            for p, n in k.noms.items():
                if p.p.poll() is None and p.x.poll() is None:
                    with contextlib.suppress(Exception):
                        p.photo("panne")
                        if (piege.lu(p) or {}).get("spc", "ffffffff") != "ffffffff":
                            print("EXCEPTION", n, piege.lu(p), flush=True)
        r["serveur"] = journal(b, J.ERREURS)
    m = [x for x in k.memoire if x["tas"] is not None]
    pire = dict(refus=sum(x["refus"] for x in k.memoire), tas=min((x["tas"] for x in m), default=0), bloc=min((x["bloc"] for x in m), default=0),
                tampon=max((x["tampon"] for x in k.memoire), default=0))
    if m:
        print("     au plus bas :", min(m, key=lambda x: x["tas"]), min(m, key=lambda x: x["bloc"]))
    if k.ta:
        print("TA au plus", max(x["pire"] for x in k.ta), "sur", len(k.ta), "endroits")
    print(*r["serveur"][:8], sep="\n")
    print("mémoire", pire, "non jugée" if o.ta else "")
    r.update(ta=k.ta, memoire=pire, releves=k.memoire)
    (b.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str))
    ok = "panne" not in r and r["verif"] and all(r["verif"].values()) and not r["serveur"]
    ok = ok and (k.ta and max(x["pire"] for x in k.ta)[0] <= 0.9 if o.ta else not pire["refus"] and pire["tas"] >= Q.CREUX and pire["bloc"] >= Q.BLOC)
    print("RÉUSSI" if ok else "RATÉ", o.quete, f"étages {o.etages}, {o.nb} consoles", [q for q, v in r["verif"].items() if not v])
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--quete", type=int, required=True)
    ap.add_argument("--etages", type=lambda x: [int(i) for i in x.split(",")], required=True)
    ap.add_argument("--nb", type=int, default=4, choices=(1, 2, 3, 4))
    ap.add_argument("--pnj", type=int, default=0, choices=(0, 1, 2, 3), help="équipiers PNJ, avec --nb 1 : la règle des quêtes")
    ap.add_argument("--part", type=float, default=0.7, help="part des monstres vaincue à chaque étage")
    ap.add_argument("--atp", type=int, default=3000)
    ap.add_argument("--classes", default=J.CLASSES)
    ap.add_argument("--coeurs", default="6,7,8,9")
    ap.add_argument("--table", type=lambda x: int(x, 16), default=0, help="adresse de ext191_table dans l'image")
    ap.add_argument("--chef-part", action="store_true")
    ap.add_argument("--lancee", type=int, default=110, help="registre non nul une fois la mission commencée (q497 : 110 ; q502 : 251)")
    ap.add_argument("--un-par-un", action="store_true", help="au départ, un « Yes » après l'autre (phase 381)")
    ap.add_argument("--depart", type=int, default=0, help="étiquette du terminal qui lance la mission, au premier étage (q497 : 15)")
    ap.add_argument("--vraie-fin", type=int, default=0, help="tout vaincre, puis étiquette du terminal de la fin (q497 : 17)")
    ap.add_argument("--ta", action="store_true")
    return jouer(ap.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
