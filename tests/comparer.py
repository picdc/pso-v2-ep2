"""Une image modifiée fait-elle autre chose que prévu ? (phase 160)

    python3 tests/run.py --image MON_EXE.bin --changements MES_CHANGEMENTS.json [-j N]
    python3 tests/run.py --extension ext/demo142/ext.json --changements tests/changements/demo142.json

MON_EXE.bin : DP_ADDRESS.JPN décodé, aux mêmes adresses que l'original. Chaque fonction du jeu est lancée sur l'original
et sur l'image, avec les essais de tests/recensement.csv. Quatre contrôles :
  1. octets changés hors du manifeste ;
  2. fonctions dont l'effet visible change sans être déclarées (ni passer par une fonction déclarée) ;
  3. invariants du jeu (tests/invariants.py) ;
  4. ce que les essais n'ont pas pu voir : fonctions touchées jamais lancées, code nouveau jamais exécuté.

Manifeste (JSON) :
  {"nom": "...", "changements": [{"quoi": "...", "octets": ["8C2F91F0-8C2F91F4", ...], "fonctions": ["sub6x75_handler"],
                                  "memoire": ["[8C4EC4E4]+44-+244"], "nouveau": true}],
   "etats": [{"quoi": "en ligne", "mots": {"8C0...": "10"}}]}
octets : plages changées (fin exclue). fonctions : celles dont l'effet change exprès. memoire (facultatif) : seules
adresses où l'écart est permis ; [X] est le mot rangé en X. nouveau : code ajouté en zone libre.
lectures (facultatif) : la fonction peut lire le matériel moins souvent (essais aux pointeurs absurdes) ; pas l'écrire autrement.
admis (facultatif, à côté de changements) : [{"fonction": "...", "variante": 13, "raison": "..."}], un essai précis dont l'écart est
expliqué ; s'il ne sert pas, c'est une faute.
etats (facultatif) : tous les essais sont refaits avec ces mots posés en mémoire (le vidage de départ est hors ligne, en ville)."""
import bisect
import collections
import csv
import json
import multiprocessing
import pathlib
import re
import struct

import essais as E
import invariants
from banc import Banc, ecrits, lib, runs
from common import BASE, REPO, exe, functions

RECENSEMENT = pathlib.Path(__file__).resolve().parent / "recensement.csv"


class Refus(Exception):
    """Entrée inutilisable : image d'une autre taille, manifeste faux."""


def plage(t):
    m = re.fullmatch(r"([0-9A-Fa-f]{8})-([0-9A-Fa-f]{8})", t)
    if not m or int(m[1], 16) >= int(m[2], 16):
        raise Refus(f"plage illisible : {t!r} (attendu 8C2F91F0-8C2F91F4, fin exclue)")
    return int(m[1], 16), int(m[2], 16)


def lire_manifeste(source):
    d = source if isinstance(source, dict) else json.loads(pathlib.Path(source).read_text())
    noms = {}
    for a, (n, _k) in functions().items():
        noms.setdefault(n, a)
    out = []
    for i, c in enumerate(d["changements"], 1):
        inconnu = set(c) - {"quoi", "octets", "fonctions", "memoire", "nouveau", "lectures"}
        if inconnu:
            raise Refus(f"changement {i} : clés inconnues {sorted(inconnu)}")
        for n in c.get("fonctions", []):
            if n not in noms:
                raise Refus(f"changement {i} : fonction inconnue {n!r}")
        for m in c.get("memoire", []):
            if not re.fullmatch(r"(\[[0-9A-F]{8}\]\+[0-9A-F]+-\+[0-9A-F]+)|([0-9A-F]{8}-[0-9A-F]{8})", m):
                raise Refus(f"changement {i} : mémoire illisible {m!r}")
        out.append(dict(quoi=c["quoi"], octets=[plage(x) for x in c["octets"]], nouveau=bool(c.get("nouveau")),
                        fonctions=[noms[n] for n in c.get("fonctions", [])], memoire=c.get("memoire"),
                        lectures=bool(c.get("lectures"))))
    etats = [{int(a, 16): int(v, 16) for a, v in e["mots"].items()} for e in d.get("etats", [])]
    return d.get("nom", "?"), out, etats


def lire_admis(source):
    """{(fonction, variante)} du manifeste ; chacun avec une raison."""
    d = source if isinstance(source, dict) else json.loads(pathlib.Path(source).read_text())
    noms = {n: a for a, (n, _k) in functions().items()}
    for x in d.get("admis", []):
        if set(x) != {"fonction", "variante", "raison"} or not x["raison"] or x["fonction"] not in noms:
            raise Refus(f"essai admis illisible : {x}")
    return {(noms[x["fonction"]], x["variante"]) for x in d.get("admis", [])}


def corpus(fns=None):
    """adresse -> variantes gardées par le recensement."""
    if not RECENSEMENT.exists():
        raise Refus("tests/recensement.csv absent : lancer python3 tests/recensement.py")
    with open(RECENSEMENT, newline="") as f:
        d = {int(r["adresse"], 16): [int(v) for v in r["variantes"].split()] for r in csv.DictReader(f)}
    return d if fns is None else {f: d.get(f, []) for f in fns}


def zone(banc, m):
    """Évalue « [8C4EC4E4]+44-+244 » ou « 8C4732C0-8C4732D0 » dans l'état de départ."""
    if m[0] == "[":
        p = banc.r32(int(m[1:9], 16))
        a, b = re.findall(r"\+([0-9A-F]+)", m)
        return p + int(a, 16), p + int(b, 16)
    return plage(m)


_G = {}


def _lot(paquet):
    """(état, [(fonction, variantes)]) -> [(fonction, lancés, écarts)], demi-mots neufs exécutés, changements lus."""
    etat, paquet = paquet
    (o, n), chg, code_neuf = _G["bancs"][etat], _G["changements"], _G["neuf"]
    res = {f: [0, []] for f, _v in paquet}
    par_v = collections.defaultdict(list)
    for f, vs in paquet:
        for v in vs:
            par_v[v].append(f)
    declarees = {a: i for i, c in enumerate(chg) for a in c["fonctions"]}
    touches = collections.Counter()
    for a, b in code_neuf:
        n.couverture_zero(a, b - a)
    for v in sorted(par_v, key=lambda v: (v % E.ARENES, v)):
        E.preparer(o, v), E.preparer(n, v)
        for f in par_v[v]:
            e = E.arguments(f, v)
            E.poser(n, e, v)
            for a in declarees:
                n.couverture_zero(a & ~1, 2)
            y = E.jouer(n, f, e)
            vus = n.vus()
            res[f][0] += 1
            for i in vus:
                touches[i] += 1
            if not vus:                              # aucun octet changé lu ni exécuté : même résultat, par construction
                continue
            E.poser(o, e, v)
            x = E.jouer(o, f, e)
            kx, ky = E.vu(f, x), E.vu(f, y)
            perdus = sorted(set(E.conserve(y)) - set(E.conserve(x))) if y.issue == "retour" else []
            if kx == ky and not perdus:
                continue
            passe = {i for a, i in declarees.items() if a == f or n.couverture(a, 2)[0]}
            wx, wy = ecrits(x), ecrits(y)
            mem = sorted(a for a in wx.keys() | wy.keys() if wx.get(a) != wy.get(a))
            res[f][1].append(dict(variante=v, etat=etat, perdus=perdus, vus=sorted(vus), passe=sorted(passe), issue=(x.issue, y.issue), ou=y.ou,
                                  r0=(kx[1], ky[1]), f0=(kx[2], ky[2]), materiel=kx[3] != ky[3], mem=mem[:4096],
                                  lectures=kx[3][1] == ky[3][1] and ky[3][0] < kx[3][0],
                                  zones={i: [zone(n, m) for m in chg[i]["memoire"]] for i in passe if chg[i]["memoire"] is not None}))
    fait = [(a, n.couverture(a, b - a)) for a, b in code_neuf]
    return [(f, r[0], r[1]) for f, r in res.items()], fait, touches


def juger(chg, f, d):
    """None si l'écart d est prévu, sinon la raison."""
    nom = functions()[f][0]
    if d["perdus"]:
        return f"{nom} : ne rend pas les registres {' '.join(d['perdus'])} ({decrire(d)})"
    if not d["passe"]:
        return f"{nom} : effet changé sans passer par une fonction déclarée ({decrire(d)})"
    if d["issue"] == ("limite", "limite"):           # l'original non plus ne finit pas (il attend le réseau) : rien à comparer
        return None
    if d["issue"][1] != "retour":
        return f"{nom} : ne rend plus la main ({d['issue'][1]} en {d['ou']:08X})"
    if d["zones"] and set(d["zones"]) == set(d["passe"]):
        z = [x for l in d["zones"].values() for x in l]
        hors = [a for a in d["mem"] if not any(p <= a < q for p, q in z)]
        if hors:
            return f"{nom} : écrit hors de la mémoire déclarée ({len(hors)} octets, dont {hors[0]:08X})"
        lu = d["lectures"] and all(chg[i]["lectures"] for i in d["passe"])
        if d["materiel"] and not lu or d["f0"][0] != d["f0"][1] or d["r0"][0] != d["r0"][1]:
            return f"{nom} : effet autre que la mémoire déclarée ({decrire(d)})"
    return None


def decrire(d):
    t = []
    if d["issue"][0] != d["issue"][1]:
        t.append(f"issue {d['issue'][0]} -> {d['issue'][1]} en {d['ou']:08X}")
    if d["r0"][0] != d["r0"][1]:
        t.append(f"rend {d['r0'][0]:X} -> {d['r0'][1]:X}")
    if d["f0"][0] != d["f0"][1]:
        t.append("valeur flottante rendue")
    if d["materiel"]:
        t.append("écritures au matériel")
    if d["mem"]:
        t.append(f"{len(d['mem'])} octets écrits, dont {d['mem'][0]:08X}")
    return ", ".join(t) + f", variante {d['variante']}" + (f", état {d['etat']}" if d["etat"] else "")


def comparer(image, manifeste, segments=None, j=1, fns=None):
    """Rapport : dict(fautes=[...], propages=[...], voulus=[...], non_lancees=[...], neuf=(exécuté, total), ...)."""
    nom, chg, etats = lire_manifeste(manifeste)
    if len(image) != len(exe()):
        raise Refus(f"image de {len(image)} octets, attendu {len(exe())} : un jeu relié à d'autres adresses n'est pas pris en charge")
    diffs = [(BASE + a, BASE + b) for a, b in runs(exe(), image)]
    segments = segments or {}
    diffs += [(a, a + len(b)) for a, b in segments.items()]
    if len(diffs) > 4000:
        raise Refus(f"{len(diffs)} plages changées : image d'un autre jeu, ou reliée à d'autres adresses ?")
    rap = dict(nom=nom, fautes=[], voulus=collections.Counter(), propages=collections.Counter(), non_lancees=[])
    n, marques = E.regler(Banc(image, segments)), []
    for a, b in diffs:                               # 1. octets, et marques
        i = next((k for k, c in enumerate(chg, 1) if any(p <= a and b <= q for p, q in c["octets"])), None)
        if i is None:
            rap["fautes"].append(f"octets changés hors du manifeste : {a:08X}-{b:08X}" + dans(a))
            i = 255
        marques.append((a, b - a, i))
    for i, c in enumerate(chg, 1):
        for p, q in c["octets"]:
            if not any(p <= a and b <= q for a, b in diffs):
                rap["fautes"].append(f"manifeste : {c['quoi']} : rien n'a changé en {p:08X}-{q:08X}")
    neuf = [pq for c in chg if c["nouveau"] for pq in c["octets"]]
    permis = [plage(m) for c in chg for m in c["memoire"] or [] if m[0] != "["]
    inv = invariants.verifier(image, segments, neuf, permis=permis)              # 3. invariants
    admis, servis = lire_admis(manifeste), set()
    reg = invariants.registre()
    rap["fautes"] += [f"invariant {i} rompu ({reg[i]['enonce']}) : {x[0]}" for i, x in inv.items()]
    rap["invariants"] = len(reg)
    _G.clear()
    bancs = [(E.regler(Banc()), n)]
    for m in etats:
        o2, n2 = E.regler(Banc()), E.regler(Banc(image, segments))
        for a, v in m.items():
            o2.w32(a, v), n2.w32(a, v)
        bancs.append((o2, n2))
    for _o, x in bancs:
        for m in marques:
            x.marquer(*m)
    _G.update(bancs=bancs, changements=chg, neuf=neuf)
    corp = corpus(fns)
    E.vtables(), E.vivants(), E.signatures(), lib()
    for v in range(E.ARENES):
        E.arene(v)
    l = sorted(corp.items())
    paquets = [(k, l[i:i + 60]) for k in range(len(bancs)) for i in range(0, len(l), 60)]
    if j < 2:
        res = [_lot(p) for p in paquets]
    else:
        with multiprocessing.get_context("fork").Pool(j) as p:
            res = p.map(_lot, paquets, chunksize=2)
    exec_neuf, touches, lances, essais, passes = {a: bytearray((b - a) >> 1) for a, b in neuf}, collections.Counter(), set(), 0, set()
    for r, fait, t in res:
        touches += t
        for a, c in fait:
            exec_neuf[a] = bytearray(x | y for x, y in zip(exec_neuf[a], c))
        for f, k, ds in r:
            essais += k
            passes |= {i for d in ds for i in d["passe"]}
            if k:
                lances.add(f)
            fautes = []
            for d in ds:
                x = juger(chg, f, d)
                if x and (f, d["variante"]) in admis:
                    servis.add((f, d["variante"]))
                elif x:
                    fautes.append(x)
            if fautes:
                rap["fautes"].append(fautes[0] + (f" [{len(fautes)} essais]" if len(fautes) > 1 else ""))
            elif ds:
                direct = any(f in c["fonctions"] for c in chg)
                rap["voulus" if direct else "propages"][functions()[f][0]] += len(ds)
    rap["fautes"] += [f"essai admis pour rien : {functions()[f][0]}, variante {v}" for f, v in sorted(admis - servis) if fns is None or f in fns]
    touchees = {f for f in (proprio(a) for a, _b in diffs) if f} | {a for c in chg for a in c["fonctions"]}
    rap["non_lancees"] = sorted(functions()[f][0] for f in touchees - lances)
    rap["sans_effet_vu"] = [c["quoi"] for i, c in enumerate(chg, 1) if c["fonctions"] and i - 1 not in passes]
    rap["jamais_lus"] = [c["quoi"] for i, c in enumerate(chg, 1) if not touches[i]]
    img = n.peek
    tot = vu = 0
    for a, b in neuf:
        ins = {x for f in entrees(chg, n, (a, b)) for x in atteint(img, f, a, b)}
        tot += len(ins)
        vu += sum(1 for x in ins if exec_neuf[a][(x - a) >> 1])
    rap["neuf"], rap["lances"], rap["essais"] = (vu, tot), len(lances), essais
    return rap


def entrees(chg, n, ab):
    """Entrées du code nouveau : mots changés qui y pointent, puis les fonctions appelées par littéral."""
    a, b = ab
    ent = set()
    for c in chg:
        for p, q in c["octets"]:
            for x in range(p & ~3, q, 4):
                w = n.r32(x)
                if a <= w < b and w % 2 == 0:
                    ent.add(w)
    return ent


def atteint(peek, f, a, b):
    img = bytes(a - BASE) + peek(a, b - a) if a < 0x8C600000 else None
    if img is None:                                  # extension, loin de l'exécutable : mêmes règles, base déplacée
        dec = a - BASE
        return {x + dec for x in E.atteignables(f - dec, peek(a, b - a), b - a) if x + dec < b}
    return {x for x in E.atteignables(f, img, b - a) if a <= x < b}


def proprio(a):
    s = _debuts()
    i = bisect.bisect_right(s, a) - 1
    return s[i] if i >= 0 and E.TEXTE[0] <= a < E.TEXTE[1] else None


def _debuts(_c=[]):
    if not _c:
        _c.extend(sorted(functions()))
    return _c


def dans(a):
    f = proprio(a)
    return f" ({functions()[f][0]})" if f else ""


def afficher(r):
    print(f"Comparaison « {r['nom']} » : {r['lances']} fonctions, {r['essais']} essais, {r['invariants']} invariants")
    for k, t in (("voulus", "Effets voulus"), ("propages", "Effets hérités d'une fonction déclarée")):
        if r[k]:
            print(f"{t} : " + ", ".join(list(r[k])[:12]) + (f"… ({len(r[k])})" if len(r[k]) > 12 else ""))
    if r["neuf"][1]:
        print(f"Code nouveau exécuté : {r['neuf'][0]} instructions sur {r['neuf'][1]}")
    for k, t in (("non_lancees", "JAMAIS LANCÉES (touchées, mais aucun essai ne les atteint)"),
                 ("sans_effet_vu", "Changements déclarés, mais aucun effet vu"), ("jamais_lus", "Changements jamais lus par les essais")):
        if r[k]:
            print(f"{t} : " + ", ".join(r[k]))
    for x in r["fautes"][:60]:
        print("FAUTE : " + x)
    if len(r["fautes"]) > 60:
        print(f"… {len(r['fautes']) - 60} autres fautes")
