"""Phase 463 : deux consoles frappent le même monstre, ensemble puis chacune à son tour. Les totaux de dégâts restent-ils d'accord ?

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/croises463.py IMAGE.gdi NOM [--ep2] [--etage 1] [--tours 12] [--atp 330] [--coeurs 12-13,14-15]

Marche aussi sur le disque d'origine (épisode 1). Les coups sont ceux du jeu, les PV des monstres ne sont jamais écrits.
Après chaque tour : total des dégâts chez A et chez B, et les 6x0A que chacune a envoyés (journal du serveur).
Modèle vérifié : chaque console garde le dernier total appliqué ; deux messages qui se croisent laissent chacune avec celui de l'autre."""
import argparse
import json
import pathlib
import re
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Partie  # noqa: E402


def messages(f, debut):
    """[(console, identifiant, total)] des 6x0A reçus par le serveur depuis l'octet « debut » du journal, et la fin lue."""
    with open(f, "rb") as h:
        h.seek(debut)
        s = h.read().decode(errors="replace")
    r = []
    for t in re.split(r"(?m)^(?=[A-Z] \d+ 20)", s):
        m = re.match(r".*\[Commands\] Received from C-(\d+).*command=(?:60|62|6C|6D|C9|CB) ", t)
        if not m:
            continue
        b = b"".join(bytes.fromhex(x.replace(" ", "")) for x in re.findall(r"(?m)^[0-9A-F]{4,8} \| ((?:[0-9A-F]{2} ){1,16})", t))
        i = 4
        while i + 4 <= len(b) and b[i + 1]:
            if b[i] == 0x0A and i + 12 <= len(b):
                e, _n, d = struct.unpack_from("<HHH", b, i + 2)
                r.append((int(m[1]), e, d))
            i += 4 * b[i + 1]
    return r, debut + len(s.encode())


def croises(valeurs, envois):
    """Vrai si ces totaux d'un monstre, un par console, viennent de deux 6x0A croisés. « envois » : [(console, total)] dans l'ordre du serveur.
    Toutes les consoles ont le dernier total envoyé, sauf une, qui a l'avant-dernier : celle qui a envoyé le dernier a reçu l'autre après."""
    if len(envois) < 2 or len(set(valeurs)) != 2:
        return False
    (x, avant), (y, dernier) = envois[-2:]
    return x != y and avant != dernier and set(valeurs) == {avant, dernier} and list(valeurs).count(avant) == 1


def etat(ps, t, i):
    """(total, PV, mort) du monstre i sur chaque console."""
    r = []
    for x in t.map(D.releve, ps):
        v = x["vivants"].get(i)
        r.append((x["ennemis"][i - 0x1000]["degats"], v and v["pv"], not v or v["mort"]))
    return r


def jouer(o):
    c, lignes, r = o.coeurs.split(","), [], {}
    with Partie(o.gdi, o.nom + "-a", None, c[0], serveur=True) as a, Partie(o.gdi, o.nom + "-b", None, c[1], chez=a, console=2) as b, \
            ThreadPoolExecutor(2) as t:
        ps = (a, b)
        try:
            for x in [t.submit(D.preparer, p, False, o.atp) for p in ps]:
                x.result()
            (creer_ep2 if o.ep2 else enligne.creer_partie)(a)
            multi.rejoindre(b)
            for p in ps:
                enligne.aller(p, o.etage)
            f = next((a.d / "serveur").glob("newserv.log"))
            for n in range(o.tours * 3):
                if sum(x["mode"] == "ensemble" and not x["mort"] for x in lignes) >= o.tours:
                    break
                if not D.chercher(a):
                    break
                D.aller_sur(b, *struct.unpack("<3f", a.lire(enligne.moi(a) + D.POS, 12)), 120)
                ra, rb = t.map(D.releve, ps)
                viv = [(ra["vivants"][i]["pv"], i) for i in ra["vivants"].keys() & rb["vivants"].keys()
                       if not ra["vivants"][i]["mort"] and not rb["vivants"][i]["mort"] and ra["vivants"][i]["vt"] not in (D.MOTHMANT, D.RAPPY)]
                if not viv:
                    a.images(120)
                    continue
                i = max(viv)[1]
                for mode in ("ensemble", "tour à tour"):
                    avant = etat(ps, t, i)
                    if any(x[2] for x in avant):
                        break
                    pos = f.stat().st_size
                    if mode == "ensemble":
                        list(t.map(lambda p: D.frapper(p, i, 300), ps))
                    else:
                        for p in ps:
                            D.frapper(p, i, 300)
                            list(t.map(lambda q: q.images(60), ps))
                    list(t.map(lambda p: p.images(240), ps))
                    apres = etat(ps, t, i)
                    env = [(x, d) for x, e, d in messages(f, pos)[0] if e == i]
                    x = dict(mode=mode, id=hex(i), avant=[y[0] for y in avant], apres=[y[0] for y in apres], pv=[y[1] for y in apres],
                             mort=any(y[2] for y in apres), envois=env, ecart=apres[0][0] != apres[1][0])
                    lignes.append(x)
                    print("     ", x, flush=True)
        except Exception as x:  # noqa: BLE001
            r["panne"] = repr(x)
            print("PANNE", repr(x), flush=True)
            for p in ps:
                if p.p.poll() is None and p.x.poll() is None:
                    p.photo("panne")
        r["lignes"] = lignes
        (a.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    for m in ("ensemble", "tour à tour"):
        v = [x for x in lignes if x["mode"] == m and not x["mort"]]
        print(f"{m} : {len(v)} tours, {sum(x['ecart'] for x in v)} écarts entre les consoles")
    # le serveur numérote les consoles dans l'ordre des connexions : au tour à tour, la première à envoyer est A
    un = [x["envois"][0][0] for x in lignes if x["mode"] != "ensemble" and len(x["envois"]) == 2]
    ca = max(set(un), key=un.count, default=1)
    faux = [x for x in lignes if x["ecart"] and not x["mort"] and not (len({y[0] for y in x["envois"][-2:]}) == 2
            and all(x["apres"][int(n == ca)] == d for n, d in x["envois"][-2:]))]
    print(f"A est C-{ca} ; écarts non expliqués par deux envois croisés : {len(faux)}")
    return "panne" in r or not lignes or bool(faux)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ep2", action="store_true")
    ap.add_argument("--etage", type=int, default=1)
    ap.add_argument("--tours", type=int, default=12)
    ap.add_argument("--atp", type=int, default=330)
    ap.add_argument("--coeurs", default="12-13,14-15")
    return jouer(ap.parse_args())


if __name__ == "__main__":
    sys.exit(main())
