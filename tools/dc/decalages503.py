#!/usr/bin/env python3
"""Phase 503 (docs/dc/649-garde-fous-alignement.md) : les décalages écrits dans les structures de ext/ sont-ils les vrais ?

Une structure de ext/ qui calque un objet du jeu écrit ses décalages deux fois : dans le commentaire du champ (« // +0x18 ») et dans le
nom du bourrage (« _pad_0006 »). Le compilateur ne les lit pas. Un bourrage faux décale tous les champs suivants sans un message.
Ici, chaque décalage écrit est comparé à offsetof(), calculé par g++ -m32 (mêmes tailles et mêmes alignements que mwshc pour
char, short, long, float et les pointeurs).

Conventions lues :
  type champ;            // +0x18 …        le champ est en 0x18
  type a, b, c;          // +0x18 …        le premier champ de la ligne est en 0x18
  type a, b, c;          // +0x04, +0x06   les deux derniers champs de la ligne sont en 4 et en 6
  type a, _1, b;         // +0x04, +0x06   un champ de bourrage nommé _… n'est pas compté
  char _pad_0006[…];                       le bourrage est en 6
Un commentaire « GC +0x… » ou « // 0x18 » sans « + » n'est pas lu. Les structures qui contiennent une structure ou une union
anonyme ne sont pas lues. Ce contrôle prouve que la structure dit ce qu'elle écrit, pas qu'elle est celle du jeu.

  python3 -I tools/dc/decalages503.py [DOSSIER_EXT]         # liste les écarts ; code 1 s'il y en a
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

EP2 = pathlib.Path(__file__).resolve().parents[2]
CXX = ["g++", "-m32", "-fsyntax-only", "-fpermissive", "-w", "-Wno-invalid-offsetof"]
STRUCT = re.compile(r"\bstruct\s+(\w+)\s*(?::\s*\w+\s*)?\{(.*?)\n\};", re.S)
CHAMP = re.compile(r"\s*(?!//)([^;/(]*?\b\w+\s*(?:\[[^\]]*\])*)\s*;\s*//\s*((?:\+0x[0-9A-Fa-f]+\s*,\s*)*\+0x[0-9A-Fa-f]+)\b")
PAD = re.compile(r"\s*(?:unsigned\s+)?char\s+(_pad_([0-9A-Fa-f]{3,4}))\s*\[")


def disponible():
    """g++ -m32 sait-il compiler ? (paquets 32 bits absents sur certaines machines)"""
    if not shutil.which("g++"):
        return False
    r = subprocess.run(CXX + ["-x", "c++", "-"], input="#include <cstddef>\nint x;\n", capture_output=True, text=True)
    return r.returncode == 0


def releve(texte):
    """[(structure, champ, décalage écrit)] d'une source ou d'un en-tête."""
    res = []
    for m in STRUCT.finditer(texte):
        s, corps = m.group(1), m.group(2)
        if re.search(r"\b(struct|union)\s*\w*\s*\{", corps):
            continue
        for ligne in corps.split("\n"):
            f = CHAMP.match(ligne)
            if f:
                noms = [re.search(r"(\w+)\s*(?:\[[^\]]*\])*\s*$", x).group(1) for x in f.group(1).split(",")]
                offs = [int(x, 16) for x in re.findall(r"\+0x([0-9A-Fa-f]+)", f.group(2))]
                noms = [n for n in noms if not n.startswith("_")] or noms      # « a, _1, b; // +0x10, +0x12 » : _1 est du bourrage
                cibles = noms[:1] if len(offs) == 1 else noms[-len(offs):]
                res += [(s, n, o) for n, o in zip(cibles, offs)]
            p = PAD.match(ligne)
            if p:
                res.append((s, p.group(1), int(p.group(2), 16)))
    return res


def _essai(h, avant, lignes):
    tete = "#include <cstddef>\n" + "".join(f'#include "{x}"\n' for x in avant) + f'#include "{h.name}"\nint main() {{\n'
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / "c.cpp").write_text(tete + "".join(lignes) + "}\n")
        r = subprocess.run(CXX + ["-I", str(h.parent), "-I", str(h.parent.parent), "c.cpp"], cwd=d, capture_output=True, text=True,
                           env={"LC_ALL": "C", "PATH": "/usr/bin:/bin:/usr/local/bin"})
    err = [e for e in r.stderr.split("\n") if "error" in e]
    faux = sorted({int(x) - tete.count("\n") - 1 for x in re.findall(r"c\.cpp:(\d+):\d+: error: [^\n]*(?:negative|size of array)", r.stderr)})
    return faux, [e for e in err if not re.search(r"negative|size of array", e)]


def controler(ext=EP2 / "ext"):
    """(décalages contrôlés, [(fichier, structure, champ, écrit)] des écarts, [(fichier, message)] des fichiers non compilés)."""
    total, ecarts, illisibles = 0, [], []
    for h in sorted(ext.glob("*/include/*.h")) + sorted(ext.glob("*/*.cpp")):
        rel = releve(h.read_text(errors="replace"))
        if not rel:
            continue
        lignes = [f"  {{ char c{i}[offsetof({s}, {f}) == 0x{o:X} ? 1 : -1]; (void)c{i}; }}\n" for i, (s, f, o) in enumerate(rel)]
        # un en-tête peut dépendre d'un autre du même dossier (Vec3f…) : on les essaie un par un devant lui
        freres = [[]] + [[x.name] for x in sorted(h.parent.glob("*.h")) if x != h] if h.suffix == ".h" else [[]]
        for avant in freres:
            faux, autres = _essai(h, avant, lignes)
            if not autres:
                break
        if autres:
            illisibles.append((str(h.relative_to(ext)), autres[0][:160]))
            continue
        total += len(rel)
        ecarts += [(str(h.relative_to(ext)), *rel[k]) for k in faux if 0 <= k < len(rel)]
    return total, ecarts, illisibles


def main():
    ext = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else EP2 / "ext"
    if not disponible():
        sys.exit("g++ -m32 absent : contrôle impossible")
    total, ecarts, illisibles = controler(ext)
    for f, s, c, o in ecarts:
        print(f"ÉCART {f} : {s}.{c} n'est pas en +0x{o:X}")
    for f, m in illisibles:
        print(f"NON COMPILÉ {f} : {m}")
    print(f"{total} décalages contrôlés, {len(ecarts)} écarts, {len(illisibles)} fichiers non compilés")
    sys.exit(1 if ecarts or illisibles else 0)


if __name__ == "__main__":
    main()
