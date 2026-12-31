#!/usr/bin/env python3
"""Phase 495 (docs/dc/641-connexion-image-commune.md) : la connexion rapide de la phase 157 dans l'image commune.

  (absente)                 défaut : tous les écrans (frais, avis, fai, regles)
  --connexion-rapide off    rien de la phase 157 dans l'image
  --connexion-rapide LISTE  écrans choisis parmi frais, avis, fai, regles ; ou « tout »
  --connexion-fai auto      défaut (phase 497, docs/dc/643-connexion-fai-auto.md) : le premier réglage FAI complet, 1 puis 2
  --connexion-fai 1 | 2     ce réglage seulement (réglages réseau de la Dreamcast)

ext/connect157/connect157.cpp est lié dans l'extension, pas en 8C297040 comme par tools/dc/connect157.py ; un mot par écran
change, écrit par le talon avec « expect ». image260.py (donc zone249.py) appelle configure(), qui retire les options de la
ligne de commande ; le choix est écrit dans le journal et dans DOSSIER_DE_TRAVAIL/connexion.json.
"""
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
OPTION, ISP = "--connexion-rapide", "--connexion-fai"
SRC = EP2 / "ext" / "connect157" / "connect157.cpp"
SRC497 = EP2 / "ext" / "connexion497" / "connexion497.cpp"
AUTO = "auto"
LINE = 'extern "C" long conn157_connexion = 1;'


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        m = importlib.util.module_from_spec(spec)
        argv, sys.argv = sys.argv, [name]
        try:
            spec.loader.exec_module(m)
        finally:
            sys.argv = argv
        sys.modules[name] = m
    return sys.modules[name]


def take(argv):
    """Retire les options de argv ; rend (écrans, connexion)."""
    value = _load("pnj317")._value
    s, n = value(argv, OPTION), value(argv, ISP)
    if s is not None and not s.strip():
        raise SystemExit(f"{OPTION} : liste vide (pour tout couper : {OPTION} off)")
    screens = [] if s is not None and s.strip() == "off" else _load("connect157").parse_screens(s or "tout")
    if n not in (None, AUTO, "1", "2"):
        raise SystemExit(f"{ISP} : {AUTO}, 1 ou 2")
    if n and "fai" not in screens:
        raise SystemExit(f"{ISP} sans l'écran fai")
    return screens, AUTO if n in (None, AUTO) else int(n)


def manifest(screens, isp, work):
    """Écrit DOSSIER/connexion495/ext.json ; rend son chemin, ou None sans écran."""
    if not screens:
        return None
    d = pathlib.Path(work) / "connexion495"
    d.mkdir(parents=True, exist_ok=True)
    sources = [str(SRC)]
    if isp == AUTO:
        if "fai" in screens:
            sources.append(str(SRC497))
    elif isp != 1:
        t = SRC.read_text(encoding="utf-8")
        if t.count(LINE) != 1:
            raise SystemExit(f"{SRC} : ligne de la connexion introuvable")
        (d / "connect157.cpp").write_text(t.replace(LINE, LINE.replace("= 1;", f"= {isp};")), encoding="utf-8")
        sources = ["connect157.cpp"]
    hooks = [{"kind": "word", "at": f"{at:08X}", "expect": f"{orig:08X}", "target": fn.lstrip("_"), "comment": f"phase 157, {what}"}
             for at, orig, fn, _ref, _bit, what in (_load("connect157").HOOKS[k] for k in screens)]
    if len(sources) == 2:
        hooks[screens.index("fai")]["target"] = "conn497_isp_select"
    p = d / "ext.json"
    p.write_text(json.dumps({
        "name": "connexion495",
        "comment": "Phase 495 (docs/dc/641-connexion-image-commune.md) : connexion rapide de la phase 157 (docs/dc/259), écrans "
                   f"{', '.join(screens)}, connexion {isp} ; généré par tools/dc/connexion495.py.",
        "base": "8CF80000", "limit": "8CFFFC00", "stub_at": "8C296D00",
        "sources": sources, "hooks": hooks}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def configure(work, zone154, argv=None):
    """Lit les options ; ajoute l'unité à la chaîne si un écran est choisi. Rend (écrans, connexion)."""
    screens, isp = take(sys.argv if argv is None else argv)
    if work:
        p = manifest(screens, isp, work)
        if p:
            zone154.INCLUDES.append(p)
        (pathlib.Path(work) / "connexion.json").write_text(
            json.dumps({"ecrans": screens, "connexion": isp if "fai" in screens else None}) + "\n", encoding="utf-8")
    print("phase 495 : connexion rapide " + (f"{', '.join(screens)} ; connexion {isp}" if screens else f"absente ({OPTION} off)"))
    return screens, isp


if __name__ == "__main__":
    raise SystemExit(__doc__)
