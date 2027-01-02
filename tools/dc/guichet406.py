#!/usr/bin/env python3
"""Phases 406 et 407 (docs/dc/505-guichet-pnj.md) : recruter un PNJ équipier au guichet de la guilde (ext/guichet406).

  (absente)                          le menu est dans l'image, PNJ au niveau du joueur
  --guichet off                      menu d'origine
  --guichet-niveau joueur|modele     niveau du PNJ : celui du joueur (défaut), ou base du modèle + 0, 25, 50, 150
  --quetes-servies DIR               phase 492 : quêtes DC servies (newserv system/quests) relues pour la table des places ;
                                     sans elle, tools/dc/pnj492.py SERVIES
  --guichet-noms A,B,C               phase 499 : noms des PNJ HUcaseal, RAmarl et FOmar (défaut : NOMS, provisoires)

Phase 499 (docs/dc/645-pnj-equipement.md) : avec les classes GC (tools/dc/classes372.py), trois PNJ de plus. Trois modèles de
npcplayerchar.dat qu'aucune quête n'emploie (NOUVEAUX ; vérifié à la construction, disque construit et quêtes servies) sont
réécrits : apparence par défaut de la classe GC (classes372.apparence), nom, section. Leurs tables d'objets et réglages d'IA sont
changés par des mots (ceux d'un modèle proche). Sans les classes GC : neuf PNJ, rien de réécrit.

Phase 492 (docs/dc/638-pnj-places-reservees.md) : la table ext492_places est écrite dans la copie de guichet406.cpp, avant le
code (zone154.BEFORE_CODE) : places prises par les PNJ des scripts de quête du disque construit et des quêtes servies.

tools/dc/image260.py appelle configure() : les options sont retirées de la ligne de commande avant les argparse.
"""
import importlib.util
import json
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
MANIFESTE = EP2 / "ext" / "guichet406" / "core.json"
LIGNE = "long ext407_niveau = 1;"
TABLE = "Place492 ext492_places[64] = {{0xFFFF, 0}};"
NIVEAUX = {"joueur": 1, "modele": 2}
NOMBRE = "long ext406_nombre = 12;"

# Phase 499 : noms provisoires (l'utilisateur les choisira ; --guichet-noms), en majuscules comme ceux des modèles du jeu.
NOMS = {9: "CASEAL", 11: "MARL", 10: "FOMAR"}
ORDRE = (9, 11, 10)                                       # ordre de --guichet-noms : HUcaseal, RAmarl, FOmar
MENU = {9: "Caseal", 11: "Marl", 10: "Fomar"}            # noms de la source, remplacés par NOMS
# classe GC : (modèle réécrit, modèle qui prête ses tables d'objets, section, octets changés du réglage d'IA {décalage : valeur}).
# 46 HOUND (HUcast, sans technique, au contact) ; 55 VIVIENNE (tireuse, 120) : Barta, 25 % de techniques ; 57 SHINTARO (FOnewm, Foie).
# Objets : 46 les siens (Dagger) ; 55 ceux de 58 KEN (Handgun, fluids pour Resta) ; 57 ceux de 42 KAREN (Mace). Arme, armure et
# bouclier sont de toute façon remplacés au recrutement ; mates et fluids restent ceux de ces tables.
NOUVEAUX = {9: (46, 46, 5, {}), 11: (55, 58, 2, {0x04: 0x08, 0x23: 25}), 10: (57, 42, 6, {})}
CLASSES = {9: "HUcaseal", 10: "FOmar", 11: "RAmarl"}
REGLAGES, TABLES_OBJETS = 0x8C317898, (0x8C319CF8, 0x8C31B218, 0x8C31B318, 0x8C31B418)
FICHIER = "PSO/NPCPLAYERCHAR.DAT"


def take(argv, value):
    """Retire les options de argv ; rend None (off) ou « joueur » | « modele »."""
    g, n = value(argv, "--guichet"), value(argv, "--guichet-niveau")
    if g not in (None, "off"):
        raise SystemExit("--guichet : seule valeur, off")
    if n is not None and n not in NIVEAUX:
        raise SystemExit("--guichet-niveau : joueur ou modele")
    if g == "off":
        if n:
            raise SystemExit("--guichet-niveau sans le guichet")
        return None
    return n or "joueur"


def noms(argv, value):
    """--guichet-noms A,B,C retiré de argv ; rend {classe : nom}."""
    v = value(argv, "--guichet-noms")
    if v is None:
        return dict(NOMS)
    n = v.split(",")
    if len(n) != 3 or not all(1 <= len(x) <= 12 and x.isascii() and x.isprintable() and '"' not in x and "\\" not in x for x in n):
        raise SystemExit("--guichet-noms : trois noms ASCII de 1 à 12 caractères, séparés par des virgules")
    return dict(zip(ORDRE, n))


def source(niveau, table=None, classes=True, nom=None):
    """guichet406.cpp avec le niveau choisi, la table des places (dict numéro -> masque ; None : vide), 12 ou 9 PNJ, leurs noms."""
    t = (MANIFESTE.parent / "guichet406.cpp").read_text(encoding="utf-8")
    if t.count(LIGNE) != 1 or t.count(TABLE) != 1 or t.count(NOMBRE) != 1:
        raise SystemExit("guichet406.cpp : ligne du niveau, de la table ou du nombre introuvable")
    t = t.replace(LIGNE, LIGNE.replace("1;", f"{NIVEAUX[niveau]};"))
    if not classes:
        t = t.replace(NOMBRE, NOMBRE.replace("12;", "9;"))
    for c, n in (nom or NOMS).items():
        a = f'{{{NOUVEAUX[c][0]}, "{MENU[c]}", "{CLASSES[c]}",'
        if t.count(a) != 1:
            raise SystemExit(f"guichet406.cpp : ligne {a} introuvable")
        t = t.replace(a, f'{{{NOUVEAUX[c][0]}, "{n.capitalize()}", "{CLASSES[c]}",')
    if table:
        if len(table) >= 64:
            raise SystemExit(f"table des places : {len(table)} numéros, 63 au plus")
        t = t.replace(TABLE, TABLE.replace("{{0xFFFF, 0}}", "{" + _pnj().source_c(table) + "}"))
    return t


def _pnj():
    if "pnj492" not in sys.modules:
        s = importlib.util.spec_from_file_location("pnj492", HERE / "pnj492.py")
        sys.modules["pnj492"] = importlib.util.module_from_spec(s)
        s.loader.exec_module(sys.modules["pnj492"])
    return sys.modules["pnj492"]


def _exe():
    C = sys.modules.get("classes372") or _charger("classes372")
    return C.EXE.read_bytes(), C.LOAD


def mots(exe=None, load=None):
    """Phase 499 : mots des réglages d'IA et des tables d'objets des trois modèles réécrits (branchements « value »)."""
    if exe is None:
        exe, load = _exe()
    u32 = lambda a: struct.unpack_from("<I", exe, a - load)[0]                     # noqa: E731
    out = []
    for c, (m, src, _s, regl) in sorted(NOUVEAUX.items()):
        base = REGLAGES + 0x28 * m
        for w in sorted({o & ~3 for o in regl}):
            neuf = bytearray(struct.pack("<I", u32(base + w)))
            for o, v in regl.items():
                if o & ~3 == w:
                    neuf[o & 3] = v
            out.append({"kind": "word", "at": f"{base + w:08X}", "expect": f"{u32(base + w):08X}",
                        "value": f"{struct.unpack('<I', neuf)[0]:08X}", "comment": f"phase 499 : réglage d'IA du modèle {m} ({CLASSES[c]})"})
        if src != m:
            for k, tb in enumerate(TABLES_OBJETS):
                out.append({"kind": "word", "at": f"{tb + 4 * m:08X}", "expect": f"{u32(tb + 4 * m):08X}",
                            "value": f"{u32(tb + 4 * src):08X}",
                            "comment": f"phase 499 : objets du modèle {m} ({CLASSES[c]}) = ceux du {src}, difficulté {k}"})
    return out


def modeles(npc, dol, nom=None):
    """npcplayerchar.dat (64 × 0x50) avec les trois modèles réécrits : apparence par défaut de la classe GC, nom, section."""
    C = sys.modules.get("classes372") or _charger("classes372")
    b = bytearray(npc)
    if len(b) != 64 * 0x50:
        raise SystemExit(f"{FICHIER} : {len(b)} octets, 0x1400 attendus")
    for c, (m, _src, sec, _r) in NOUVEAUX.items():
        e = bytearray(C.apparence(dol, c))
        n = (nom or NOMS)[c].encode("ascii")
        e[0:0x18] = n + bytes(0x18 - len(n))
        e[0x30], e[0x32], e[0x33] = sec, 0, 0                                      # section ; ni apparence spéciale, ni marque
        b[0x50 * m:0x50 * (m + 1)] = e
    return bytes(b)


def _charger(n):
    s = importlib.util.spec_from_file_location(n, HERE / f"{n}.py")
    sys.modules[n] = importlib.util.module_from_spec(s)
    s.loader.exec_module(sys.modules[n])
    return sys.modules[n]


def manifest(niveau, work, classes=False, nom=None):
    d = pathlib.Path(work) / "guichet406"
    d.mkdir(parents=True, exist_ok=True)
    (d / "guichet406.cpp").write_text(source(niveau, None, classes, nom), encoding="utf-8")
    m = json.loads(MANIFESTE.read_text(encoding="utf-8"))
    if classes:
        m["hooks"] += mots()
    (d / "core.json").write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return d / "core.json"


def verifier_modeles(disque, servies, ctx, say):
    """Phase 499 : aucun script (disque construit, quêtes servies) n'emploie un modèle réécrit ; sinon refus."""
    P = _pnj()
    m, floues = P.modeles_des_quetes(disque, servies, ctx)
    vus = set(m) | (set() if servies else set(P.SERVIES_MODELES))
    pris = {c: sorted(m.get(NOUVEAUX[c][0], [])) or ["quêtes servies (SERVIES_MODELES)"]
            for c in NOUVEAUX if NOUVEAUX[c][0] in vus}
    if pris or floues:
        raise SystemExit(f"phase 499 : modèles réécrits employés par des quêtes {pris}, ou quêtes au modèle illisible {floues}")
    say(f"phase 499 : modèles {sorted(v[0] for v in NOUVEAUX.values())} réécrits (HUcaseal, RAmarl, FOmar) ; employés par aucune "
        f"des {len(disque)} quêtes du disque ni des quêtes servies ({'relues' if servies else 'SERVIES_MODELES'})")


def places(niveau, work, servies, rom=None, classes=False, nom=None):
    """Fonction de zone154.BEFORE_CODE : table des places tirée des scripts, écrite dans la copie de guichet406.cpp."""
    def ecrire(add, repl, iso, _work, say):
        P = _pnj()
        ctx = P.Contexte(rom)
        norme = lambda p: "/" + p.lstrip("/")                                       # noqa: E731
        disque = {norme(p): b for p, b in P.quetes_du_disque(iso.files, iso.read_file).items()}
        for d in (repl, add):                                                       # comme l'image : remplacés, puis ajoutés
            disque.update({norme(p): b for p, b in P.quetes_du_disque(d, d.__getitem__).items()})
        if classes:
            verifier_modeles(disque, servies, ctx, say)
        td, dd = P.table_fichiers(disque, ctx)
        if servies:
            ts = P.fusion(P.table_servies(servies, ctx)[0])
            if ts != P.SERVIES:
                say(f"phase 492 : quêtes servies de {servies} différentes de pnj492.SERVIES (refaire « pnj492.py servies »)")
        else:
            ts = P.SERVIES
        t = P.fusion(td, ts)
        (pathlib.Path(work) / "guichet406" / "guichet406.cpp").write_text(source(niveau, t, classes, nom), encoding="utf-8")
        pleines = sorted(n for n, m in t.items() if m == P.TOUTES)
        say(f"phase 492 : places des PNJ de quête, {sum(1 for v in dd.values() if v[2])} scripts du disque à PNJ sur {len(dd)}, "
            f"quêtes servies {'relues dans ' + str(servies) if servies else 'de pnj492.SERVIES'} ; {len(t)} numéros, "
            f"{len(pleines)} sans place libre")
        (pathlib.Path(work) / "places492.json").write_text(json.dumps({str(n): m for n, m in t.items()}) + "\n", encoding="utf-8")
    return ecrire


def brancher(zone154, gc_dir, nom):
    """Phase 499 : npcplayerchar.dat réécrit, par zone154.PATCH_FILES (après les fichiers des autres phases)."""
    avant = zone154.PATCH_FILES
    dol = (pathlib.Path(gc_dir) / "PsoV3.dol").read_bytes()

    def patchs(iso, say):
        out = dict(avant(iso, say)) if avant else {}
        if FICHIER in out:
            raise SystemExit(f"phase 499 : {FICHIER} déjà changé par la chaîne")
        out[FICHIER] = modeles(iso.read_file("/" + FICHIER), dol, nom)
        say(f"phase 499 : {FICHIER}, modèles " + ", ".join(f"{NOUVEAUX[c][0]} {CLASSES[c]} « {nom[c]} »" for c in ORDRE))
        return out
    zone154.PATCH_FILES = patchs


def configure(work, zone154, value, argv=None, classes=False, gc_dir=None):
    argv = sys.argv if argv is None else argv
    servies = value(argv, "--quetes-servies")
    nom = noms(argv, value)
    niveau = take(argv, value)
    classes = bool(classes and niveau and gc_dir)
    if niveau and work:
        zone154.INCLUDES.append(manifest(niveau, work, classes, nom))
        zone154.BEFORE_CODE.append(places(niveau, work, servies, classes=classes, nom=nom))
        if classes:
            brancher(zone154, gc_dir, nom)
    elif servies:
        raise SystemExit("--quetes-servies sans le guichet")
    print("phase 406 : guichet, " + (f"recrutement de PNJ, niveau du {niveau}" if niveau else "menu d'origine")
          + (f" ; phase 499 : 12 PNJ, dont {', '.join(nom[c] for c in ORDRE)}" if classes else " ; 9 PNJ" if niveau else ""))
    if work:
        (pathlib.Path(work) / "guichet.json").write_text(
            json.dumps({"niveau": niveau, "pnj": 12 if classes else 9 if niveau else 0,
                        "noms": {CLASSES[c]: nom[c] for c in ORDRE} if classes else {}}, ensure_ascii=False) + "\n", encoding="utf-8")
    return niveau


# ---- phase 499 : le choix de l'équipement, en Python (référence des tests et des bancs ; même règle que ext407_modele) --------
FAMILLES = {10: 1, 11: 3, 12: 2, 13: 6, 14: 9, 37: 9, 16: 10, 17: 6, 42: 10, 46: 4, 55: 7, 57: 11}   # modèle : groupe d'armes


def portable(c, f):
    """8C163760 player_matches_equip_flags : drapeaux de classe c, drapeaux d'usage f de l'ItemPMT."""
    if not f & (1 if c & 0x20 else 2 if c & 0x40 else 4):
        return False
    if (c & 0x10 and not f & 0x10) or (not c & 0x10 and c & 8 and not f & 0x20) or (not c & 0x18 and c & 4 and not f & 8):
        return False
    return not ((c & 1 and not f & 0x40) or (not c & 1 and c & 2 and not f & 0x80))


def technique(cflags, lv):
    """Niveau interne des techniques d'une recrue au niveau interne lv (affiché : + 1)."""
    t = (lv + 6) // 6 if cflags & 0x80 else (lv + 12) // 12
    m = 30 if cflags & 0x80 else 15
    return max(1, min(m, t)) - 1


def meilleur(pmt, actuel, type_, groupe, cflags, lv, st):
    """Code (type, groupe, cran) choisi. pmt : fonctions armes(groupe) -> [entrée], armures(groupe) -> [entrée], rare(code),
    force(code) ; une entrée : dict(equip, atp_max, atp_req, mst_req, ata_req) ou dict(equip, dfp, evp, niveau) ; st : (atp, mst, ata)."""
    best, choix = -1, None
    liste = pmt.armes(groupe)[:5] if type_ == 0 else pmt.armures(groupe)
    for k, e in enumerate(liste):
        c = (type_, groupe, k)
        if pmt.rare(c) or not portable(cflags, e["equip"]):
            continue
        if type_ == 0 and (st[0] < e["atp_req"] or st[1] < e["mst_req"] or st[2] < e["ata_req"]):
            continue
        if type_ == 1 and e["niveau"] > lv:
            continue
        f = pmt.force(c)
        if f >= best:
            best, choix = f, c
    if choix is None or (pmt.rare(actuel) and pmt.force(actuel) >= best):
        return actuel
    return choix


if __name__ == "__main__":
    raise SystemExit(__doc__)
