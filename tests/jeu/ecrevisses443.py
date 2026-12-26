"""Phase 443 (docs/dc/575) : Barba Ray à deux, B en retard exprès pendant la sortie des écrevisses.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/ecrevisses443.py IMAGE.gdi NOM [options de barba366] [--retard IMAGES] [--diff 3]

C'est ultime442.py avec barba366, sans modifier ces bancs. Après la quatrième sortie de chaque vague, B attend --retard pas du jeu de plus (0 : aucun
retard provoqué). À la fin, les sorties sont comptées vague par vague : la même liste d'écrevisses doit naître chez A et chez B."""
import importlib.util
import json
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import ultime442 as U  # noqa: E402

PAS, COMPTE = 0xAE8, 0xAEC                              # Barba : écrevisses déjà sorties, attente avant la suivante (ext/enemy173/include/barba.h)
ANCRE = "        for id in pairs(GOL.vu) do if not la[id]"


def charger(retard):
    t = (ICI / "barba366.py").read_text()
    if t.count(ANCRE) != 1:
        raise SystemExit("barba366.py a changé : ancre absente")
    t = t.replace(ANCRE, f"""        if la[base] and {{str(p.d.name.endswith('-b')).lower()}} then
          local b = la[base]
          local ph, rg = m.read16(b + {{PHASE}}), m.read32(b + {{RANG}})
          if ph >= 0x3A and ph <= 0x3D and m.read32(b + {PAS}) == 4 and GOL.tard ~= rg then
            GOL.tard = rg
            m.write32(b + {COMPTE}, m.read32(b + {COMPTE}) + {retard})
          end
        end
""" + ANCRE)
    s = importlib.util.spec_from_file_location("barba366", ICI / "barba366.py")
    m = importlib.util.module_from_spec(s)
    sys.modules["barba366"] = m
    exec(compile(t, "barba366", "exec"), m.__dict__)


def vagues(suite):
    """Les sorties d'écrevisses, groupées : une vague finit quand 150 images passent sans sortie."""
    r, fin = [], -1000
    for x in suite:
        if x[1] > 10:
            if x[0] - fin > 150:
                r.append([])
            r[-1].append(x[1])
            fin = x[0]
    return [sorted(v) for v in r]


def main():
    v, retard = sys.argv[1:], 0
    if "--retard" in v:
        i = v.index("--retard")
        retard = int(v[i + 1])
        del v[i:i + 2]
    charger(retard)
    sys.argv = [sys.argv[0], "barba366", *v]
    faute = U.main()
    d = U.CONSOLES[0].d
    r = json.loads((d / "resultat.json").read_text())
    a, b = map(vagues, r["suites"])
    if r["cas"] != "ensemble":
        a = a[-len(b):]
    ecarts = [(k, x, y) for k, (x, y) in enumerate(zip(a, b)) if x != y]
    print("VAGUES", len(a), len(b), "écarts", ecarts, "retard", retard)
    ok = not ecarts and len(a) == len(b) and len(a) >= 8
    print("ÉCREVISSES RÉUSSI" if ok else "ÉCREVISSES RATÉ", "; banc", "RATÉ" if faute else "RÉUSSI")
    return not ok or faute


if __name__ == "__main__":
    sys.exit(main())
