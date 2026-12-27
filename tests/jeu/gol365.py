"""Phase 365 (docs/dc/563) : le Gol Dragon à deux consoles en ligne.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/gol365.py IMAGE.gdi NOM [--cas ensemble|tard|part|eteint|rejoint|revient|deux|seul] [--atp 1300] [--coeurs 4-5,6-7]

ensemble : A et B entrent en même temps. tard : B entre dans la seconde moitié du combat. part : A, le chef, rentre en ville dans la
seconde moitié ; B finit seul. revient : il rentre ensuite dans l'arène. deux : les deux sortent, puis reviennent. eteint : A s'éteint sans prévenir. rejoint : B
n'entre dans la partie elle-même qu'à ce moment. seul : hors ligne, une console. Chaque console frappe le dragon le plus proche du sol et note, image par image, les actions de chaque dragon
(identifiant, rang du script, phase). Les deux suites doivent être les mêmes ; les places sont comparées au début de chaque action."""
import argparse
import json
import pathlib
import struct
import sys
import threading
import traceback
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import piege  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import BOUTONS, Panne, Partie  # noqa: E402
from version import journal  # noqa: E402

ARENE, DRAPEAU = 16, 0x4F
VARIANTE = 8                                                     # carte de l'arène, hors ligne
PHASE, OU, RANG, PV_MAX = 0x30A, 0x3E0, 0x65C, 0x198             # Gol (ext/enemy174/include/goldragon.h)
HORS = (0, 2, 23, 30)                                             # pas des actions : à la construction, en attente, mort, démo d'entrée
MORT, INTRO = 23, 30
SECONDE = 50                                                      # barba366.py reprend ce banc : arène, repères et tranche() changés, cas « meurt »


def tranche(p, n, frappe=True, vulnerable=False):
    """n images de combat (vulnerable : le joueur n'a qu'un point de vie, arrêt à sa mort) ; rend [(image, identifiant, rang, phase, pv, x, z)], une ligne par changement d'action."""
    j, a = enligne.moi(p), 1 << BOUTONS["A"]
    r = p.lua(f"""local m = flycast.memory
      local function f32(a) return string.unpack('<f', string.pack('<I4', m.read32(a) & 0xFFFFFFFF)) end
      local function w32f(a, x) m.write32(a, string.unpack('<I4', string.pack('<f', x))) end
      GOL = GOL or {{ t = 0, vu = {{}} }}
      local out = {{}}
      return function(k)
        GOL.t = GOL.t + 1
        local base, cible, la = nil, nil, {{}}
        for i = 0, math.min(m.read32({D.NB_ENTITES}), 396) - 1 do
          local o = m.read32({D.ENTITES} + 4 * i)
          if o >= 0x8C010000 and o < 0x8D000000 and o % 4 == 0 then
            local id = m.read16(o + {D.ID})
            if id >= 0x1000 and id < 0x4000 then la[id] = o if not base or id < base then base = id end end
          end
        end
        for id, o in pairs(la) do
          local ph, rang = m.read16(o + {PHASE}), m.read32(o + {RANG})
          local s = rang * 256 + ph
          if GOL.vu[id] ~= s then
            GOL.vu[id] = s
            out[#out + 1] = string.format("%d %d %d %d %d %.1f %.1f", GOL.t, id - base, rang, ph, m.read16(o + {D.PV}), f32(o + {D.POS}), f32(o + {D.POS + 8}))
          end
          if m.read32(o + {OU}) == 0 and ph ~= {MORT} and ph ~= {INTRO} and (not cible or id > cible) then cible = id end
        end
        for id in pairs(GOL.vu) do if not la[id] then GOL.vu[id] = nil end end
        if m.read32({j + D.DRAPEAUX}) & {D.MORT} == 0 then
          m.write16({j + D.PV}, {1 if vulnerable else f"m.read16({j + PV_MAX})"}) m.write16({j + D.EDK}, 100) m.write16({j + D.EDK_BONUS}, 100)
        elseif {str(vulnerable).lower()} then return true, table.concat(out, ";") end
        if {str(frappe).lower()} and cible then
          local o = la[cible]
          local x, z = f32(o + {D.POS}), f32(o + {D.POS + 8}) + 14
          m.write16({j + D.SALLE_J}, m.read16(o + {D.SALLE})) m.write16({j + D.SALLE}, m.read16(o + {D.SALLE}))
          if (x - f32({j + D.POS})) ^ 2 + (z - f32({j + D.POS + 8})) ^ 2 > 36 then
            for _, b in ipairs({{{j + D.POS}, {j + D.AVANT}}}) do w32f(b, x) w32f(b + 4, 0) w32f(b + 8, z) end
          end
          m.write32({j + D.ANGLE}, 0x8000)
          if k % 24 == 0 then flycast.input.pressButtons(1, {a}) elseif k % 24 == 6 then flycast.input.releaseButtons(1, {a}) end
        end
        if k >= {n} then flycast.input.releaseButtons(1, {a}) return true, table.concat(out, ";") end
        return false
      end""", 60 + n // 10)
    if piege.lu(p):
        raise Panne(f"exception : {piege.lu(p)}")
    return [tuple(float(x) if "." in x else int(x) for x in q.replace(",", ".").split()) for q in filter(None, r.split(";"))]


def dragons(p):
    """{rang de l'enfant: (phase, pv, pv max, drapeaux)} des dragons présents."""
    v = D.releve(p)["vivants"]
    if not v:
        return {}
    b, u = min(v), lambda a: struct.unpack("<H", p.lire(a, 2))[0]
    return {i - b: (u(x["o"] + PHASE), x["pv"], u(x["o"] + PV_MAX)) for i, x in v.items()}


def drapeaux(p):
    """Drapeaux de quête du jeu en cours (quest_flags, 8C4EC1E0), toutes difficultés confondues."""
    b = p.lire(0x8C4EC1E0, 0x200)
    return {i for d in range(4) for i in range(0x400) if b[d * 0x80 + (i >> 3)] >> (7 - (i & 7)) & 1}


def suite(s, garde=lambda x: True):
    """Actions sans la phase d'attente d'une copie neuve, ni les morts, que chaque console date à sa façon."""
    return [x[1:4] for x in s if x[3] not in HORS and garde(x)]


BREF = 6                                                         # images : deux paquets lus à la même image cachent une action plus courte


def comparer(sa, sb):
    """(actions communes, premier écart ou None, plus grande distance entre les deux dragons au début d'une même action, actions brèves vues
    d'un seul côté)."""
    n, pire, qui, breves = 0, 0, None, []
    for i in sorted({x[1] for x in sa + sb}):                       # dragon par dragon : l'ordre entre deux dragons n'est pas garanti
        u, v = ([x for x in s if x[1] == i and x[3] not in HORS] for s in (sa, sb))
        k = 0
        while k < max(len(u), len(v)):
            if k < len(u) and k < len(v) and u[k][2:4] == v[k][2:4]:
                n += 1
                d = abs(u[k][5] - v[k][5]) + abs(u[k][6] - v[k][6])
                if d > pire:
                    pire, qui = d, (u[k], v[k])
                k += 1
                continue
            for w in (u, v):
                if k + 1 < len(w) and w[k + 1][0] - w[k][0] <= BREF:
                    breves.append(w.pop(k))
                    break
            else:
                return n, [i, k, u[max(k - 1, 0):k + 3], v[max(k - 1, 0):k + 3]], round(pire, 1), qui, breves
    return n, None, round(pire, 1), qui, breves


def juger(cas, r, sa, sb):
    """part, eteint : le début commun. tard, rejoint, revient : la fin commune, pour le boss lui-même."""
    if cas == "deux":                                                # les deux boss sont neufs : le combat recommence
        i, k = ([k for k in range(1, len(s)) if s[k][1] == 0 and s[k][3] == INTRO] for s in (sa, sb))
        return comparer(sa[i[-1]:], sb[k[-1]:]) if i and k else (0, "pas de nouvelle démo d'entrée", 0, None, [])
    if cas == "revient":                                             # A, le chef de la partie, a un boss neuf : c'est B qui sait
        i = [k for k in range(1, len(sa)) if sa[k][1] == 0 and sa[k][3] == INTRO]
        if not i:
            return 0, "A n'a pas revu la démo d'entrée", 0, None, []
        return juger("tard", r, sb, sa[i[-1]:])
    if cas in ("part", "eteint"):
        return comparer(sa, sb[:r.get("avant", [0, 0])[1]])
    if cas in ("tard", "rejoint"):
        u, v = ([x for x in s if x[1] == 0 and x[3] not in HORS] for s in (sa, sb))
        n = [len(v) + k for k in (0, 1, 2, 3, -1, -2) if len(v) + k > 0]                 # A peut avoir vu quelques actions brèves de plus, ou de moins
        x = [comparer(u[-k:], v) for k in n] or [comparer([], v)]
        return next((y for y in x if y[1] is None), x[0])
    return comparer(sa, sb)


def mi_combat(sa):
    """Le boss a commencé son second script (gryphon367.py : ses points sont passés sous la moitié)."""
    return max((y[2] for y in sa if y[1] == 0), default=0) >= SECONDE + 4


def ecart_pv(a, b):
    """Plus grand écart de points entre les deux consoles, boss et copies ; -1 si l'une a un dragon de plus."""
    a, b = ({k: x[1:3] for k, x in y.items() if k != "e"} for y in (a, b))
    return -1 if set(a) != set(b) else max((abs(max(0, u) - max(0, v)) for k in a for u, v in zip(a[k], b[k])), default=0)


def jouer(o):
    c, r = o.coeurs.split(","), dict(cas=o.cas)
    with Partie(o.gdi, o.nom + "-a", None, c[0], serveur=True) as un, Partie(o.gdi, o.nom + "-b", None, c[1], chez=un, console=2) as deux, \
            ThreadPoolExecutor(2) as t:
        a, b = (deux, un) if o.cas == "eteint" else (un, deux)      # le serveur vit avec la première console : ce n'est pas elle qui s'éteint
        sa, sb = [], []
        try:
            tot = o.cas != "rejoint"
            list(t.map(lambda p: D.preparer(p, True, o.atp), (a, b) if tot else (a,)))
            creer_ep2(a)
            if tot:
                multi.rejoindre(b)
            ps = [a, b] if o.cas not in ("tard", "rejoint") else [a]
            list(t.map(lambda p: enligne.aller(p, ARENE, 0), ps))
            etape, vide, ecarts = 0, 0, []
            r["ecarts_pv"] = ecarts
            for n in range(o.tours):
                x = list(t.map(lambda p: tranche(p, 300), ps))
                for p, y in zip(ps, x):
                    (sa if p is a else sb).extend(y)
                d = [dragons(p) for p in ps]
                if len(d) == 2:
                    ecarts.append(ecart_pv(*d))
                print(f"  {n:3}", d, flush=True)
                moitie = mi_combat(sa)
                if n in (1, 6, 9, 14) or etape == 0 and o.cas not in ("ensemble", "meurt") and moitie:
                    for p in ps:
                        p.photo(f"tour-{n}")
                if etape == 0 and moitie and o.cas not in ("ensemble", "meurt"):
                    etape = 1
                    print("  ", {"tard": "B entre", "rejoint": "B rejoint la partie", "part": "A rentre en ville", "revient": "A rentre en ville", "deux": "A et B rentrent en ville", "eteint": "A s'éteint"}[o.cas], flush=True)
                    if o.cas == "tard":
                        with ThreadPoolExecutor(1) as u:             # A se bat pendant que B charge
                            f = u.submit(tranche, a, 900)
                            enligne.aller(b, ARENE, 0)
                            sa.extend(f.result())
                        ps = [a, b]
                    elif o.cas == "rejoint":
                        fin = threading.Event()

                        def attend():                                # A reste dans l'arène sans frapper : le combat continue
                            y = []
                            while not fin.is_set():
                                y += tranche(a, 120, False)
                            return y
                        with ThreadPoolExecutor(1) as u:
                            f = u.submit(attend)
                            try:
                                D.preparer(b, True, o.atp)
                                multi.rejoindre(b)
                                enligne.aller(b, ARENE, 0)
                            finally:
                                fin.set()
                            sa.extend(f.result())
                        ps = [a, b]
                    elif o.cas == "deux":
                        list(t.map(lambda p: enligne.aller(p, 0, 0), ps))
                        list(t.map(lambda p: p.images(300), ps))
                        list(t.map(lambda p: enligne.aller(p, ARENE, 0), ps))
                        print("   A et B revenus dans l'arène", [dragons(p) for p in ps], flush=True)
                    elif o.cas == "eteint":
                        r["avant"] = [len(sa), len(sb)]
                        a.p.kill()
                        a.p.wait()
                        ps = [b]
                    else:
                        r["avant"] = [len(sa), len(sb)]
                        fin = threading.Event()

                        def seul_un_temps():                         # B note tout pendant le trajet de A
                            y = tranche(b, 900)
                            while o.cas == "revient" and not fin.is_set():
                                y += tranche(b, 120, False)
                            return y
                        with ThreadPoolExecutor(1) as u:
                            f = u.submit(seul_un_temps)
                            try:
                                enligne.aller(a, 0, 0)
                                if o.cas == "revient":
                                    a.images(300)
                                    enligne.aller(a, ARENE, 0)
                                    print("   A revenu dans l'arène", flush=True)
                            finally:
                                fin.set()
                            sb.extend(f.result())
                        ps = [a, b] if o.cas == "revient" else [b]
                vide = vide + 1 if not any(d) else 0
                if n > 1 and vide >= 2:
                    break
            r["fini"], r["tours"] = vide >= 2, n
            r["drapeau"] = [DRAPEAU in drapeaux(p) for p in (a, b) if p.p.poll() is None]
            for p in ps:
                p.photo("fin")
            list(t.map(lambda p: enligne.aller(p, 0), ps))
        except Exception as x:  # noqa: BLE001 — l'état des deux consoles est utile
            r["panne"] = repr(x)
            print("PANNE", repr(x), traceback.format_exc()[-700:], flush=True)
            for p, q in ((a, "A"), (b, "B")):
                if p.p.poll() is None and p.x.poll() is None:
                    p.photo("panne")
                    if piege.lu(p):
                        print("EXCEPTION", q, piege.lu(p), flush=True)
                        piege.memoire(p, p.d / "memoire.bin")
        r["serveur"] = journal(un, r"Error (processing|in client)|Ignored error")[:40]
        r["suites"] = [sa, sb]
        (un.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    r["comparaison"] = juger(o.cas, r, sa, sb)
    r["soins"] = [max((y[4] - x[4] for x, y in zip(u, u[1:])), default=0) for u in ([x for x in s if x[1] == 0 and x[3] != INTRO] for s in (sa, sb))]
    print("comparaison", r.get("comparaison"))
    print("PV rendus au boss, au plus", r["soins"])
    e = r["ecarts_pv"]                                               # relevés à quelques images près : seul un écart qui dure compte
    r["pv_faux"] = [k for k in range(2, len(e)) if all(x < 0 or x > 600 for x in e[k - 2:k + 1])]
    print("écart de PV entre consoles, au plus", max(e, default=0), "; écarts qui durent, aux tours", r["pv_faux"])
    print(*r["serveur"][:10], sep="\n")
    ok = "panne" not in r and r["fini"] and not r["serveur"] and all(r["drapeau"]) and r["comparaison"][1] is None and not r["pv_faux"] and (o.cas == "deux" or max(r["soins"]) < 250)
    print("RÉUSSI" if ok else "RATÉ", o.cas, "tours", r.get("tours"), "drapeau", r.get("drapeau"))
    return not ok


def seul(o):
    """Hors ligne, en Ultimate (--diff 3) : le même combat avec un seul joueur. Rien ne part sur le réseau."""
    import banc_gc_dc as G
    import visite
    with Partie(o.gdi, o.nom, None, o.coeurs.split(",")[0]) as p:
        p.images(60)
        p.accelerer()
        G.dc_menu_ep2(p, visite)
        f = D.C.fiche(p)
        D.C.niveau_exp(p, f, 200)
        D.C.niveau(f, 200, atp=o.atp, ata=1900, hp=1500, dfp=500)
        D.C.objets(f, [(D.objet("000100"), b"", True)])
        D.C.poser_fiche(p, f)
        piege.poser(p)
        G.dc_aller(p, visite, ARENE, (VARIANTE, 0), o.diff)
        s, vide = [], 0
        for n in range(o.tours):
            s += tranche(p, 300)
            d = dragons(p)
            print(f"  {n:3}", d, flush=True)
            vide = vide + 1 if not d else 0
            if n > 1 and vide >= 2:
                break
        p.photo("fin")
        print(suite(s))
        ok = vide >= 2 and DRAPEAU in drapeaux(p)
    print("RÉUSSI" if ok else "RATÉ", "seul, tours", n)
    return not ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--cas", choices=("ensemble", "tard", "part", "eteint", "rejoint", "revient", "deux", "meurt", "seul"), default="ensemble")
    ap.add_argument("--atp", type=int, default=1300)
    ap.add_argument("--tours", type=int, default=90)
    ap.add_argument("--diff", type=int, default=3, help="cas seul : 0 Normal, 3 Ultimate")
    ap.add_argument("--coeurs", default="4-5,6-7")
    o = ap.parse_args()
    return (seul if o.cas == "seul" else jouer)(o)


if __name__ == "__main__":
    sys.exit(main())
