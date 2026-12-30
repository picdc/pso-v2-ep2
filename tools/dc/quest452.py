#!/usr/bin/env python3
"""Phase 452 (docs/dc/592-quetes-servies.md) : les quêtes GC déjà traduites, servies par newserv à la V2.5 (disque 0x2A).

  python3 -I tools/dc/quest452.py --gdi IMAGE --quests NEWSERV/system/quests --out SERVEUR_ESSAI/system/quests
        [--newserv BINAIRE] [--rom decomp/build/baserom.bin] [--seulement 421,494]

Généralise quest416.served (doc 516) à 24 quêtes (doc 590, lot 2) :
- les 23 de l'image (q201, q216, q239, q222, q494, q421 à q438) : script et placements **lus dans l'image construite**, à l'octet.
  Le contrôle de la construction (QUEST_CHECK de zone249, quest320, quest323, zone219) les a déjà relus égaux à la traduction ;
  servir les octets de l'image garantit que le serveur et le disque ont la même quête ;
- q124 « St. Valentine's Day » (épisode 1, verdict C) : script traduit par quest216 depuis chaque langue du GC, placements du GC
  à l'octet (comme quest341), classes vérifiées contre les tables de création du DC.

Sortie : <out>/<dossier GC>/q<9000+n>-dc-<l>.bind et q<9000+n>-dc.datd (non comprimés), q<9000+n>.json. Même dossier que la quête
GC : même catégorie au menu. JSON : ClientCustomizationOnly (disques d'origine exclus), Joinable et AvailableIf du GC
repris, Joinable seulement pour les quêtes mesurées (JOINABLE, doc 584). Numéro 9000 + n : celui du GC désigne déjà la version GC (doc 590 §4).

Données du disque et fichiers de quête : jamais dans un dépôt. --out est refusé dans ce dépôt, dans pso-v2-decomp, et dans
tout dossier suivi par git.
"""
import argparse
import contextlib
import hashlib
import importlib.util
import json
import pathlib
import re
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
SERVED = 9000
SOURCE_GC = "gc"                                          # quête traduite ici, pas dans l'image
SOURCE_GC2 = "gc2"                                        # phase 456 : épisode 2 traduit ici par la chaîne de l'image (quest450.Ep2)
# numéro GC -> (dossier newserv, nom dans l'image ou SOURCE_GC)
LIST = {201: ("events", "event201"), 216: ("events", "event216"), 239: ("events", "event239"),
        222: ("vr", "vr222"), 494: ("vr", "vr494"),
        **{n: ("government-console-ep2", f"labo{n}") for n in range(421, 439)},
        124: ("events", SOURCE_GC)}
# Phase 456 (doc 596, lot 5) : quêtes D que les outils seuls rendent traduisibles.
LOT5 = {**{n: ("events", SOURCE_GC) for n in (73, 125, 147, 220)}, 82: ("download", SOURCE_GC), 141: ("vr", SOURCE_GC), 237: ("vr", SOURCE_GC),
        295: ("events", SOURCE_GC2), 219: ("shops", SOURCE_GC2)}
LIST.update(LOT5)
# Phase 457 (doc 604) : PNJ du Labo sans équivalent -> PNJ du DC (type GC, salle) -> type DC ; tables seules, comme Paganini (quest416).
# Silhouettes : le rôle vient du script (talk, étiquette). 0x25 TObjNpcARM00 et 0x19 soldat existent au DC ; 0xF7 Nol -> 0x01 (comme
# quest323), 0xF8 Elly -> 0x07 (comme zone216), 0xF5 Paganini -> 0x0D (comme quest416), 0xF6 -> 0x19.
NPCS_457 = {(0x25, 30): 0x25, (0xF5, 30): 0x0D, (0x19, 70): 0x19, (0xF6, 42): 0x19, (0xF7, 42): 0x01, (0xF8, 10): 0x07,
            # phase 469 (doc 616, q504) : PNJ de la ville du DC (0x19 TObjNpcSoldierBase, 0x26 TObjNpcARW00, 0x28 TObjNpcNFM00), gardés
            (0x26, 30): 0x26, (0x19, 40): 0x19, (0x26, 80): 0x26, (0x28, 80): 0x28}
# Phase 469 (q504) : 0x33 TObjNpcEnemy aux Fonds marins, déjà dans la table de la zone 0x12 (phase 280, npc280)
SEABED_LIVE = {0x33: "TObjNpcEnemy"}
LOT6 = {0: ("download", SOURCE_GC2), 210: ("events", SOURCE_GC2), 502: ("vr", SOURCE_GC2)}
LIST.update(LOT6)
# Phase 446 (doc 612) : opcodes F8EB à F8F2 ; règles des quêtes dans tools/dc/quest446.py.
LOT446 = {87: ("retrieval", SOURCE_GC2), 203: ("vr", SOURCE_GC2), 211: ("events", SOURCE_GC2), 229: ("events", SOURCE_GC2),
          230: ("vr", SOURCE_GC2), 232: ("events", SOURCE_GC2), 235: ("extermination", SOURCE_GC2), 236: ("extermination", SOURCE_GC2),
          488: ("shops", SOURCE_GC2)}
LIST.update(LOT446)
# Phase 467 (doc 611) : quêtes du Gouvernement de l'épisode 1 sans fichier DC d'origine, rendues traduisibles par TOLERATED (classes),
# get_player_room en registre (quest216.REG_ALWAYS) et set_qt_success vers une étiquette absente (q185). q180 : phase 468, bloc abîmé
# en donnée (quest216.broken_blocks).
# Les autres de la liste du doc 596 §5 (q059 à q061, q101 à q104, q108 à q111, q119, q144 à q146, q151 à q153, q165, q238) ont un
# fichier -dc d'origine dans newserv : la V2.5 les a déjà en ligne (doc 590, verdict A). Elles ne sont pas servies en double.
LOT7 = {n: ("government-console-ep1", SOURCE_GC) for n in (180, 181, 182, 183, 184, 185, 186, 188)}
LIST.update(LOT7)
# Phase 469 (doc 616) : q504 (PNJ de la ville, PNJ 0x33 aux Fonds marins) ; q501 (arrivées de boss et étage 15, quest446).
LOT8 = {504: ("events", SOURCE_GC2), 501: ("vr", SOURCE_GC2)}
LIST.update(LOT8)
# Phase 381 (doc 608) : « Maximum Attack 4th Stage », Fonds marins bas en variante 29 (map_seabed02_02).
LOT381 = {n: ("events", SOURCE_GC2) for n in (497, 498, 499, 500)}
LIST.update(LOT381)
# Phase 448 (doc 615) : q207 (pâtissières 0xFD dans la jungle) et q127 (PNJ à modèle d'ennemi en Forêt 2), tools/dc/npc448.py.
LOT448 = {207: ("events", SOURCE_GC2), 127: ("events", SOURCE_GC)}
LIST.update(LOT448)
# 0xFE guichetier -> 0x1D, comme au Labo (zone194) ; 0xF2 (bm_n_michel_t_body, modèle du GC seul) -> 0x01, déjà en salle 30.
NPCS_381 = {(0xFE, 42): 0x1D, (0xF2, 30): 0x01}
# Phase 448 (q207) : mêmes équivalents qu'aux autres salles du Labo.
NPCS_448 = {(0x1F, 50): 0x1F, (0xFD, 10): 0x1D, (0x09, 10): 0x09, (0xF9, 10): 0x09}
LANGS = {219: "e"}                                        # q219 : « Wrap an item » des retouches de quest417, en anglais
# Dossier servi s'il diffère de celui du GC : « Download » n'est pas une catégorie du menu en ligne (essai 456).
SERVED_DIRS = {82: "retrieval", 0: "extermination"}           # phase 457 : q000 « Tower Mop Up » (Download non plus)
EP2_CHAIN = None                                          # quest450.Ep2, si --gc-files, --map et --work (main)
META = {"ClientCustomizationOnly": True, "Joinable": False}
# Joignables au GC et mesurées en arrivée tardive (phase 378, doc 584). q437 l'est au GC, pas ici : à quatre, étage 11, une arrivée ne
# laisse que 52 000 octets libres, règle 65 536 (décision de l'utilisateur). Une quête nouvelle n'entre ici qu'après mesure.
# Seules (phase 458), comme q073 au GC (« V_NumPlayers == 1 ») : q082 crée un PNJ (npc_crp) dans la place 1, et à deux newserv
# refuse le 6x69 de B et le déconnecte ; q295 dit « un joueur seulement » et sort (qexit) dès l'étage 0 à deux ou plus.
SOLO = {82, 295}
JOINABLE = {421, 422, 423, 425, 426, 428, 430, 431, 432, 433, 434, 435, 436, 438}
# Phase 483 (doc 629) : chaînes du Gouvernement ouvertes peu à peu en ligne, comme notre guichet hors ligne du Labo (zone217 à
# zone219 : 5-1 toujours, puis chacune après la fin de la précédente) et comme newserv pour le BB (government-ep1, government-ep2 :
# mêmes quêtes, mêmes drapeaux de fin). Le disque GC n'a pas de guichet hors ligne du Gouvernement (seules quest01 à quest25) ;
# newserv n'a pas de condition par drapeau pour le GC. Ep2 : q421 + k demande 0x213 + 2(k - 1), que nos scripts posent à la
# réussite (q421 : quest216.END_FIXES). Ep1 du GC : la condition de sa case dans la chaîne du BB (2-1 après 1-3 : F_01F9 ...),
# avec le « !V_V1Present » du GC. Leurs scripts GC ne posent aucune fin (relevé, doc 629 §1) : END_483 la pose à la réussite
# (décision de l'utilisateur), le drapeau de la même case au BB (q404 à q414) et chez les natives DC (q154 à q164). Les cases
# absentes du GC (1-1 à 1-3, 2-4, 3-3, 4-5) restent celles des natives DC, qui posent les mêmes drapeaux.
CHAIN_483 = {**{421 + k: f"F_{0x213 + 2 * (k - 1):04X}" for k in range(1, 18)},
             180: "F_01F9", 181: "F_01FB", 182: "F_01FD", 183: "F_0201", 184: "F_0203", 185: "F_0207", 186: "F_0209",
             187: "F_020B", 188: "F_020D"}
END_483 = {180: 0x1FB, 181: 0x1FD, 182: 0x1FF, 183: 0x203, 184: 0x205, 185: 0x209, 186: 0x20B, 187: 0x20D, 188: 0x20F}
NEWSERV_LANGS = "jegfs"                                   # lettre newserv de l'octet de langue 0..4 (zone144.LANGS = « JEGFS »)
DAT_DIRS = ("/PSO/EP2/", "/PSO/")


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


quest216 = _load("quest216")
zone144 = _load("zone144")


# ---------------------------------------------------------------------------------------------
# Relecture
# ---------------------------------------------------------------------------------------------

def configure_npcs():
    """Phase 457 : PNJ du Labo de remplacement, après la configuration de l'image (les entrées déjà connues restent)."""
    z216 = sys.modules.get("zone216") or _load("zone216")
    for k, v in {**NPCS_457, **NPCS_381, **NPCS_448}.items():
        z216.NPC_TYPES.setdefault(k, v)
    z199 = sys.modules.get("zone199") or _load("zone199")
    z199.QUEST_LIVE.update(SEABED_LIVE)


def served_dir(n):
    """Dossier (catégorie au menu) de la quête servie."""
    return SERVED_DIRS.get(n, LIST[n][0])


def full_formats(fmts):
    full = dict(fmts)
    for op, (_n, f, _h, _d) in quest216.NEW_OPS.items():
        full.setdefault(quest216.dc_index(op), (f, None))
    return full


def data_spans(code, labels, fmts):
    """[(offset, longueur)] des blocs de données d'un code DC sans sa traduction. Un bloc va d'une étiquette à la suivante (une
    étiquette est toujours un début d'instruction ou de donnée) : il est du code s'il se lit seul jusqu'à sa fin, sinon une donnée."""
    full = full_formats(fmts)
    starts = sorted({0} | {o for o in labels if o != 0xFFFFFFFF and o < len(code)}) + [len(code)]
    data = []
    for s, e in zip(starts, starts[1:]):
        try:
            prog = quest216.disasm(code[s:e], labels, full)
        except (SystemExit, quest216.Refus, struct.error, IndexError):
            data.append((s, e - s))
            continue
        if any(x >= len(labels) for t in jump_targets(prog) for x in t):    # phase 468 (q180) : octets abîmés, lus comme du code
            data.append((s, e - s))
    return data


def jump_targets(prog):
    """Étiquettes visées par les sauts, appels, fils et switch d'un code désassemblé (comme quest216.broken_blocks)."""
    for _at, op, args in prog:
        if 0x2C <= op <= 0x3F:
            yield [args[2]]
        elif op in (0x04, 0x28, 0x29, 0xB1, 0x2A, 0x2B):
            yield [args[0]]
        elif op in (0x40, 0x41):
            yield list(args[1])


def designated(code, labels, fmts, data):
    """{étage: (zone DC, variante DC)} des map_designate_ex (F80D) du code DC, registres posés par leti (09)."""
    full = full_formats(fmts)
    regs, out = {}, {}
    for _at, op, args in quest216.disasm(code, labels, full, data):
        if op == 0x09:
            regs[args[0]] = args[1]
        elif op == 0xF80D and all(args[0] + k in regs for k in (0, 1, 3)):
            out[regs[args[0]]] = (regs[args[0] + 1], regs[args[0] + 3])
    return out


def reread(bin_, dat, fmts):
    """Relecture d'une quête servie : dict(numéro, titre, instructions, données, étages du .dat, étages désignés, étiquettes)."""
    q = quest216.Quest(bin_)
    code = bytes(q.code)
    data = data_spans(code, q.labels, fmts)
    k = quest216.check(code, q.labels, fmts, data)
    floors = sorted({f for _k, f, _b in zone144.parse_dat(dat)})
    des = designated(code, q.labels, fmts, data)
    defined = {i for i, o in enumerate(q.labels) if o != 0xFFFFFFFF}
    return dict(numero=q.number, titre=q.title.strip(), instructions=k, donnees=len(data), etages_dat=floors,
                etages_designes=sorted(des), zones={f: list(v) for f, v in sorted(des.items())}, fin_250=250 in defined,
                langue=q.lang)


def check_served(files, fmts):
    """Relit chaque paire .bind/.datd servie ; [(base, relecture ou None, erreurs)]."""
    out = []
    for p in sorted(x for x in files if x.endswith("-dc.datd")):
        base = p[:-len("-dc.datd")]
        errs, r = [], None
        bins = sorted(x for x in files if x.startswith(base + "-dc-") and x.endswith(".bind"))
        if not bins:
            errs.append("aucun .bind")
        for b in bins:
            try:
                x = reread(files[b], files[p], fmts)
            except (SystemExit, quest216.Refus, struct.error, ValueError) as e:
                errs.append(f"{b} : {e}")
                continue
            if NEWSERV_LANGS[x["langue"]] != b[-6]:
                errs.append(f"{b} : octet de langue {x['langue']}")
            extra = sorted(set(x["etages_dat"]) - set(x["etages_designes"]) - {0})
            if extra and any(z == EP2_ZONE for z, _v in x["zones"].values()):     # épisode 1 : zone par défaut de l'étage
                errs.append(f"{b} : étages du .dat sans désignation {extra}")
            r = r or x
        out.append((base, r, errs))
    return out


# ---------------------------------------------------------------------------------------------
# Fichiers servis
# ---------------------------------------------------------------------------------------------

# Phase 454 (doc 594) : épisode et zones GC des étages, pour newserv (clés V25Episode et V25FloorAreas, lues pour une quête
# réservée à la V2.5 seulement). Zones par défaut de l'épisode 2 : la table du jeu libre V2.5 de newserv (Labo à l'étage 0,
# Gol Dragon à 0x10, Tour à 0x11 ; étage 0xF = salon), un fait.
EP2_FLOOR_AREAS = [0x12, 0x13, 0x14, 0x15, 0x16, 0x17, 0x18, 0x19, 0x1A, 0x1B, 0x1C, 0x1D, 0x1E, 0x1F, 0x20, 0x0F, 0x21, 0x23]
EP2_ZONE, LAB = 0x12, (0x00, 1)
# variante DC de la zone 0x12 -> zone GC (inverse de quest216.GC_AREAS : une variante DC par carte GC)
DC_TO_GC_AREA = {v: a for (a, _gv), (z, v) in quest216.GC_AREAS.items() if z == EP2_ZONE}


def v25_fields(bin_, fmts):
    """(épisode, zones GC des 18 étages ou None) d'un script DC servi : épisode 2 si un étage est en zone 0x12."""
    q = quest216.Quest(bin_)
    code = bytes(q.code)
    des = designated(code, q.labels, fmts, data_spans(code, q.labels, fmts))
    if not any(z == EP2_ZONE or (z, v) == LAB for z, v in des.values()):    # phase 457 : le Labo seul (q210, q295) est de l'épisode 2
        return 1, None
    areas = list(EP2_FLOOR_AREAS)
    for f, (z, v) in sorted(des.items()):
        if f >= len(areas):
            raise SystemExit(f"étage {f:#x} hors des 18 étages")
        if z == EP2_ZONE and v in DC_TO_GC_AREA:
            areas[f] = DC_TO_GC_AREA[v]
        elif (z, v) == LAB:
            areas[f] = EP2_FLOOR_AREAS[0]
        else:
            raise SystemExit(f"étage {f:#x} : zone DC {z:#x} variante {v} sans zone GC")
    return 2, areas


def meta(n, quests, bin_=None, fmts=None):
    """JSON servi : META, le Joinable du GC pour les quêtes mesurées (JOINABLE), l'AvailableIf du GC s'il en a un ; avec le script servi, épisode et zones GC des étages (phase 454)."""
    folder, _nm = LIST[n]
    out = dict(META)
    if bin_ is not None:
        ep, areas = v25_fields(bin_, fmts)
        out["V25Episode"] = ep
        if areas:
            out["V25FloorAreas"] = areas
    p = pathlib.Path(quests) / folder / f"q{n:03}.json"
    if p.is_file():
        gc = json.loads(re.sub(r",(\s*[}\]])", r"\1", re.sub(r"//[^\n]*", "", p.read_text())))     # virgules finales (newserv)
        out["Joinable"] = gc.get("Joinable") is True and n in JOINABLE
        if "AvailableIf" in gc:
            out["AvailableIf"] = gc["AvailableIf"]
    if n in CHAIN_483:
        out["AvailableIf"] = f"({out['AvailableIf']}) && {CHAIN_483[n]}" if "AvailableIf" in out else CHAIN_483[n]
    if n in SOLO:
        out["AvailableIf"] = f"({out['AvailableIf']}) && V_NumPlayers == 1" if "AvailableIf" in out else "V_NumPlayers == 1"
    return out


def find_dat(iso, nm):
    for d in DAT_DIRS:
        p = f"{d}{nm.upper()}_J.DAT"
        if p in iso.files:
            return p
    raise SystemExit(f"{nm} : .dat absent de l'image")


# Phase 465 (doc 608) : qexit du GC -> F8EA quest_exit (fin de quête, comme au guichet) dans les quêtes servies. L'image garde 77
# (retour au Labo, hors ligne). Servies depuis l'image avec un qexit au GC : leur script est refait par la chaîne de l'image.
IMAGE_EXIT = {201, 216, 222, 239, 438, 494}
# Phase 447 (doc 614) : quêtes déjà servies dont le joueur local se lit à l'exécution (quest216.LIVE_CLIENT) et dont les particules
# F8F3 sont rendues (F8F1). Le temps de la version servie seulement : l'image, hors ligne, garde ses scripts à l'octet.
# Clés de quest216 : q216 = 471, q222 = 477, q239 = 470, q201 = 334, q124 = 95, q182 = 156, q184 = 159, q186 = 162.
LIVE_447 = {471, 477, 494, 141, 220, 237, 470, "q219", *range(421, 439), 334, 95, "q210", 156, 159, 162, 82, 295}
IMAGE_LIVE = {201, 216, 222, 239, 494, *range(421, 439)}       # celles que l'image contient : script refait, comme IMAGE_EXIT


@contextlib.contextmanager
def served_exit(op=None):
    """Le temps d'une traduction : qexit -> op. Par défaut, la version servie : F8EA, et les règles de LIVE_447 (phase 447)."""
    old = quest216.QEXIT
    rules = (quest216.LIVE_CLIENT, quest216.LIVE_ONLY, quest216.FPARTICLE)
    saved = [set(r) for r in rules]
    veils = quest216.VEILS
    quest216.VEILS = op is None                              # phase 449 (doc 621) : voiles de couleur rendus (F8F3)
    quest216.QEXIT = quest216.QUEST_EXIT if op is None else op
    for r in rules:
        (r.update if op is None else r.difference_update)(LIVE_447)
    try:
        yield
    finally:
        quest216.QEXIT, quest216.VEILS = old, veils
        for r, was in zip(rules, saved):
            r.clear()
            r.update(was)


def image_script(n, raw, fmts, op):
    """(code aligné, table des étiquettes, placements) du script de l'image, refait par sa chaîne (q222 : quest323), qexit -> op.
    placements : ceux que les terminaux du Labo récrivent (phase 379), qui nomment des étiquettes ; vide ailleurs."""
    say, blocks = (lambda m: None), {}
    with served_exit(op):
        if n == 222:
            t = sys.modules["quest323"].script(fmts, say)[2]
        else:
            q = quest216.gc_quest(raw, f"q{n:03}")
            with EP2_CHAIN.quest320.patched():
                t, floors = EP2_CHAIN.zone217.script(q.number, q, fmts, say)
            if n in EP2_CHAIN.zone217.QUESTS:     # phase 447 : terminaux du GC, ajoutés au script du Labo
                z217 = EP2_CHAIN.zone217
                blocks = z217.terminaux379.attach(n, t, z217.zone216.source(n)[1], floors, fmts, z217.gc_floor, say)
    code = bytes(t.code) + bytes(-len(t.code) % 4)
    return code, b"".join(struct.pack("<I", o) for o in t.labels), blocks


def exit_from_image(n, img, quests, fmts):
    """Script de l'image avec les règles des quêtes servies (F8EA, joueur local, particules). Refus si, sans elles, la chaîne ne
    redonne pas le script de l'image à l'octet, ou si elles changent les étiquettes que nomme le .dat (celui de l'image est servi).
    En-tête de l'image gardé (textes), positions mises à jour."""
    if EP2_CHAIN is None:
        raise SystemExit(f"q{n} : script servi refait, --gc-files, --map et --work requis")
    o1, o2, o3 = struct.unpack_from("<3I", img, 0)
    folder, _nm = LIST[n]
    raw = (pathlib.Path(quests) / folder / f"q{n:03}-gc-e.bin").read_bytes()
    old = image_script(n, raw, fmts, 0x77)
    if o3 != len(img) or old[:2] != (img[o1:o2], img[o2:o3]):
        raise SystemExit(f"q{n} : la chaîne ne redonne pas le script de l'image, version servie refusée")
    code, tab, blocks = image_script(n, raw, fmts, None)
    if len(tab) != len(old[1]) or blocks != old[2]:
        raise SystemExit(f"q{n} : étiquettes changées, le .dat de l'image ne va plus avec le script")
    return struct.pack("<3I", o1, o1 + len(code), o1 + len(code) + len(tab)) + img[12:o1] + code + tab


def from_image(n, iso, quests=None, fmts=None):
    """{chemin: octets} d'une quête de l'image (anglais : l'image écrit l'anglais dans ses cinq fichiers, quest320.quest)."""
    folder, nm = LIST[n]
    base = f"{served_dir(n)}/q{SERVED + n}"
    b = f"/PSO/QUEST/{nm.upper()}_E.BIN"
    if b not in iso.files:
        raise SystemExit(f"{nm} : script absent de l'image")
    img = iso.read_file(b)
    if n in IMAGE_EXIT | IMAGE_LIVE and quests is not None:
        img = exit_from_image(n, img, quests, fmts)
    return {f"{base}-dc-e.bind": img,
            f"{base}-dc.datd": iso.read_file(find_dat(iso, nm))}


# Phase 467 (doc 611) : classes absentes du DC qu'on laisse dans le .dat. Le DC saute une classe absente de la table de sa zone
# (object_create_table_find / enemy_create_table_find rendent -1, rien n'est créé), comme le GC.
# - 0x57 TObjTradeCollision à la ville (genre 1, zone 0) : zone d'échange du GC, fonction absente de la Ver.2 ;
# - 0xA2 et 0xA3, Dark Gunner et son centre, aux Ruines 1 (genre 2, zone 8) : absents de cette zone au GC aussi (zones 9 et 10).
TOLERATED = {(1, 0, 0x57), (2, 8, 0xA2), (2, 8, 0xA3)}


def gc_classes(dat, des, rom):
    """Classes du .dat absentes des tables de création du DC, par la zone désignée de chaque étage (quest450.missing_classes),
    sans celles de TOLERATED (genre, zone, type)."""
    q450 = _load("quest450")
    blocks = q450.dat_blocks(dat)
    area = {f: z for f, (z, _v) in des.items()}
    return {(k, f, t) for k, f, t in q450.missing_classes(blocks, rom, area) if (k, area.get(f, f), t) not in TOLERATED}


def npc_models(dat):
    """Phase 448 (q127) : PNJ 0x33 de la Forêt 2 en PNJ du DC (npc448.enemies). Les blocs gardent leur taille : le reste ne bouge pas."""
    npc448, out, pos = _load("npc448"), bytearray(dat), 0
    while pos + 16 <= len(dat):
        kind, total, floor, size = struct.unpack_from("<4I", dat, pos)
        if kind == 0:
            break
        if kind == 2 and floor == npc448.FOREST2:
            out[pos + 16:pos + 16 + size] = npc448.enemies(dat[pos + 16:pos + 16 + size])
        pos += total
    return bytes(out)


def from_gc(n, quests, rom, fmts):
    """{chemin: octets} d'une quête traduite ici : une langue par fichier GC, placements du GC décomprimés."""
    folder, _nm = LIST[n]
    src = pathlib.Path(quests) / folder
    base = f"{served_dir(n)}/q{SERVED + n}"
    q450 = _load("quest450")
    out = {}
    raw = (src / f"q{n:03}-gc.dat").read_bytes()
    try:
        dat = q450.unprs(raw)
    except Exception:                                     # noqa: BLE001 : .dat non comprimé (données non fiables)
        dat = raw
    zone144.parse_dat(dat)
    if n == 127:
        dat = npc_models(dat)
    for lang in NEWSERV_LANGS:
        f = src / f"q{n:03}-gc-{lang}.bin"
        if not f.is_file():
            continue
        q = quest216.gc_quest(f.read_bytes(), f"q{n:03}")
        t = quest216.translate(q, fmts, END_483.get(n))
        quest216.check(bytes(t.code), t.labels, fmts, t.data)
        out[f"{base}-dc-{lang}.bind"] = quest216.dc_bin(bytes(t.code), t.labels, NEWSERV_LANGS.index(lang), q)
        des = designated(bytes(t.code) + bytes(-len(t.code) % 4), t.labels, fmts, t.data)
        bad = gc_classes(dat, des, rom)
        if bad:
            raise SystemExit(f"q{n} : classes sans équivalent au DC {sorted(bad)}")
    if not out:
        raise SystemExit(f"q{n} : aucun script GC")
    out[f"{base}-dc.datd"] = dat
    return out


def kill_goal(ins):
    """Monstres à vaincre selon le script : chk_ene_num r, puis jmpi_>= r, N ; 0 si la quête ne les compte pas."""
    return max((a[1] for (_x, op, k), (_y, op2, a) in zip(ins, ins[1:]) if op == 0x89 and op2 == 0x3B and a[0] == k[0]), default=0)


def check_goal(n, ins, dat):
    """Phase 381 : « Maximum Attack 4 » compte ses monstres ; un seul retiré par nos règles, et « Terminated all enemies! » ne vient jamais."""
    goal = kill_goal(ins)
    total = sum(len(d) // 0x48 for kind, floor, d in zone144.parse_dat(dat) if kind == 2 and floor)
    if goal > total:
        m = f"q{n} : {goal} monstres à vaincre, {total} dans le .dat servi ; ils ne pourraient pas tous être vaincus"
        if n in LOT381:
            raise SystemExit(m)
        print("ALERTE", m)                                 # q211 (phase 446) : deux Gi Gue de l'étage 6 retirés, à trancher (doc 608 §7)


def from_gc2(n, quests, fmts):
    """{chemin: octets} d'une quête de l'épisode 2 traduite par la chaîne de l'image : une langue par fichier GC ; .dat de la
    première langue, les autres doivent donner le même."""
    if EP2_CHAIN is None:
        raise SystemExit(f"q{n} : épisode 2 hors de l'image, --gc-files, --map et --work requis")
    folder, _nm = LIST[n]
    src = pathlib.Path(quests) / folder
    base = f"{served_dir(n)}/q{SERVED + n}"
    raw_dat = (src / f"q{n:03}-gc.dat").read_bytes()
    out, dat = {}, None
    for lang in LANGS.get(n, NEWSERV_LANGS):
        f = src / f"q{n:03}-gc-{lang}.bin"
        if not f.is_file():
            continue
        q, t, d = EP2_CHAIN.build(quest216.gc_quest(f.read_bytes()).number, f.read_bytes(), raw_dat, fmts, lambda m: None,
                                  f"q{n:03}")
        if dat is not None and d != dat:
            raise SystemExit(f"q{n} : .dat différent selon la langue ({lang})")
        dat = d
        check_goal(n, quest216.disasm(bytes(t.code), t.labels, _load("terminaux379")._formats(fmts), t.data), d)
        out[f"{base}-dc-{lang}.bind"] = quest216.dc_bin(bytes(t.code), t.labels, NEWSERV_LANGS.index(lang), q)
    if not out:
        raise SystemExit(f"q{n} : aucun script GC")
    out[f"{base}-dc.datd"] = dat
    return out


def served(n, iso, quests, rom, fmts):
    src = LIST[n][1]
    with served_exit():
        files = (from_gc(n, quests, rom, fmts) if src == SOURCE_GC else from_gc2(n, quests, fmts) if src == SOURCE_GC2
                 else from_image(n, iso, quests, fmts))
    e = next(b for p, b in sorted(files.items()) if p.endswith("-dc-e.bind") or p.endswith(".bind"))
    files[f"{served_dir(n)}/q{SERVED + n}.json"] = (json.dumps(meta(n, quests, e, fmts)) + "\n").encode()
    return files


# ---------------------------------------------------------------------------------------------
# Sortie
# ---------------------------------------------------------------------------------------------

def tracked(p):
    """Vrai si p est dans un dépôt git (sous un dossier qui a .git)."""
    p = pathlib.Path(p).resolve()
    return any((d / ".git").exists() for d in (p, *p.parents))


def check_out(out):
    out = pathlib.Path(out).resolve()
    for root in (EP2, (EP2 / "decomp").resolve()):
        if out == root or root in out.parents:
            raise SystemExit(f"--out : dans {root.name}, refusé (fichiers de quête)")
    if tracked(out):
        raise SystemExit("--out : dans un dépôt git, refusé (fichiers de quête jamais suivis)")
    return out


def newserv_reads(newserv, path):
    """newserv relit le .bind (désassemblage --dc-v2) : message vide si oui."""
    r = subprocess.run([str(newserv), "disassemble-quest-script", "--dc-v2", "--decompressed", str(path), "-"], capture_output=True, timeout=120)
    return "" if r.returncode == 0 else (r.stderr.decode(errors="replace").strip().splitlines() or ["?"])[-1]


def write(files, out, say=print):
    for p, b in sorted(files.items()):
        f = out / p
        f.parent.mkdir(parents=True, exist_ok=True)
        if f.is_symlink():
            f.unlink()
        f.write_bytes(b)
        say(f"  {p} : {len(b)} octets, sha1 {hashlib.sha1(b).hexdigest()[:12]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gdi", required=True, help="disc.gdi construit")
    ap.add_argument("--quests", required=True, help="system/quests de newserv (sources GC, lues seulement)")
    ap.add_argument("--out", required=True, help="system/quests du serveur d'essai, hors dépôt")
    ap.add_argument("--newserv", help="binaire newserv : relit chaque .bind")
    ap.add_argument("--rom", default=str(EP2 / "decomp" / "build" / "baserom.bin"))
    ap.add_argument("--seulement", help="numéros GC, séparés par des virgules")
    ap.add_argument("--gc-files", help="fichiers du disque GC (phase 456 : chaîne de l'épisode 2, récompenses)")
    ap.add_argument("--map", help="IMAGE/work/map (phase 456)")
    ap.add_argument("--work", help="dossier de travail hors dépôt (phase 456)")
    a = ap.parse_args()
    out = check_out(a.out)
    rom = pathlib.Path(a.rom).read_bytes()
    if a.gc_files and a.map and a.work:                   # phase 456 : configuration de l'image (objets GC -> DC, chaîne)
        global EP2_CHAIN
        work = check_out(a.work)
        EP2_CHAIN = _load("quest450").Ep2(pathlib.Path(a.gc_files), pathlib.Path(a.map), work)
        configure_npcs()
    fmts = zone144.op_formats(rom)
    iso = _load("gdi_build").GdiIso(str(a.gdi))
    todo = [int(x) for x in a.seulement.split(",")] if a.seulement else list(LIST)
    bad = 0
    for n in todo:
        files = served(n, iso, a.quests, rom, fmts)
        write(files, out)
        for base, r, errs in check_served(files, fmts):
            if a.newserv:
                errs += [f"newserv : {m}" for p in files if p.startswith(base + "-dc-") and (m := newserv_reads(a.newserv, out / p))]
            bad += bool(errs)
            print(f"q{n} -> {base} : " + (f"« {r['titre']} », {r['instructions']} instructions, étages {r['etages_dat']}, "
                                         f"fin 250 {'oui' if r['fin_250'] else 'non'}" if r else "illisible")
                  + (" ; ERREURS " + " ; ".join(errs) if errs else " ; relue"))
    print(f"{len(todo)} quêtes servies dans {out}, {bad} en erreur")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.modules["quest452"] = sys.modules[__name__]
    sys.exit(main())
