#!/usr/bin/env python3
"""Phase 176 (docs/dc/292-objets-temple.md) : objets rares du Temple ajoutés à l'image de la phase 175.

  python3 -I tools/dc/items176.py build --cdi CDI --gc-files DIR --gdi DIR [--work DIR]
  python3 -I tools/dc/items176.py data --cdi CDI --gc-files DIR --work DIR      # fichiers d'objets seuls, relus

Neuf armes et cinq boucliers du GC prennent des variantes libres de groupes du DC. Les fiches, textes, modèles et textures
sont tirés des deux disques à la construction ; rien n'en est gardé dans le dépôt. DARK BRIDGE (phase 146) en fait partie :
ext/items176 remplace ext/weapon146, dont il reprend les adresses. Reprend tools/dc/weapon146.py et tools/dc/zone184.py.
"""
import importlib.util
import os
import pathlib
import re
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


w146 = _load("weapon146")
EXT = EP2 / "ext" / "items176"
SECTOR = 2048
FIRST_ID = w146.NEW_ID
# (classe GC, variante GC, groupe DC, variante DC) ; l'id DC suit l'ordre, d'abord les armes
WEAPONS = [(0x9F, 0, 0x0B, 7),                                              # DARK BRIDGE
           (0x8F, 0, 0x02, 8), (0x8F, 2, 0x02, 9), (0x8F, 5, 0x02, 10), (0x8F, 7, 0x02, 11),   # FLOWEN'S SWORD
           (0x90, 1, 0x01, 8), (0x90, 8, 0x01, 9),                          # DB's SWORD
           (0x8A, 1, 0x10, 7), (0x8A, 2, 0x10, 8),                          # YASHA, KAMUI
           (0x89, 1, 0x03, 8), (0x89, 2, 0x03, 9),                          # YAMATO, ASUKA (phase 178)
           (0x8B, 2, 0x07, 8), (0x8C, 1, 0x05, 8),                          # RED SCORPIO, MAHU
           (0x8B, 1, 0x07, 9), (0x90, 6, 0x01, 10),                         # GUILTY LIGHT, DB's SWORD (phase 186)
           (0x93, 1, 0x05, 9), (0x93, 6, 0x05, 10),                         # GREENILL CARD, REDRIA CARD
           (0x93, 3, 0x05, 11), (0x93, 5, 0x05, 12), (0x93, 8, 0x05, 13),   # BLUEFULL, PINKAL, YELLOWBOZE CARD (phase 187)
           (0x8F, 4, 0x02, 12), (0x90, 3, 0x01, 11),                        # FLOWEN'S SWORD, DB's SWORD
           (0x89, 0, 0x03, 10), (0x8A, 0, 0x10, 9), (0x97, 0, 0x02, 13),    # MUSASHI, SANGE, ZANBA (phase 188)
           (0x8C, 2, 0x05, 14), (0x8C, 3, 0x05, 15),                        # HITOGATA, DANCING HITOGATA
           (0x95, 0, 0x0E, 3), (0x98, 0, 0x0D, 3), (0x9B, 0, 0x0D, 4),      # PARTISAN of LIGHTNING, RIKA'S CLAW, NEI'S CLAW
           (0x99, 0, 0x07, 10),                                             # ANGEL HARP
           (0x89, 3, 0x03, 11),                                             # SANGE & YASHA (phase 189)
           (0x8F, 1, 0x02, 14), (0x8F, 6, 0x02, 15), (0x8F, 8, 0x02, 16),   # FLOWEN'S SWORD (phase 200)
           (0x9C, 0, 0x05, 16),                                             # RAINBOW BATON
           (0x8F, 3, 0x02, 17),                                             # FLOWEN'S SWORD (phase 201)
           (0x90, 0, 0x01, 12), (0x90, 2, 0x01, 13), (0x90, 4, 0x01, 14), (0x90, 5, 0x01, 15), (0x90, 7, 0x01, 16),   # DB's SWORD
           (0x8C, 0, 0x05, 17), (0x92, 0, 0x05, 18),                        # TALIS, GUARDIANNA
           (0x93, 0, 0x05, 19), (0x93, 2, 0x05, 20), (0x93, 4, 0x05, 21), (0x93, 7, 0x05, 22), (0x93, 9, 0x05, 23),   # VIRIDIA, SKYLY, PURPLENUM, ORAN, WHITILL CARD
           (0x8B, 0, 0x07, 11), (0x8D, 0, 0x07, 12),                        # PHOTON LAUNCHER, NUG2000-BAZOOKA
           (0x94, 0, 0x0D, 5), (0x9A, 0, 0x0E, 4), (0xA3, 0, 0x06, 8)]     # MORNING GLORY, DEMOLITION COMET, RUBY BULLET
OLD_WEAPONS_200 = 36                                                         # armes d'avant la phase 201
OLD_WEAPONS = (9, 13, 17, 22, 31)                                           # armes d'avant les phases 178, 186, 187, 188 et 189 : ids gardés
SHIELDS = [(v, 0x3A + k) for k, v in enumerate(range(0x4A, 0x4F))]          # les cinq BARRIER : (variante GC, variante DC)
RINGS = [(0x53 + k, 0x4F + k) for k in range(48)]                          # anneaux de couleur du GC, 6 × 8 (phase 203)
# boucliers hors zone à modèle GC (phase 207) : WEAPONS GOLD SHIELD, BLACK GEAR, WORKS GUARD, RAGOL RING, WEAPONS SILVER, COPPER SHIELD
MODELED = [(0x4F, 0x7F), (0x50, 0x80), (0x51, 0x81), (0x52, 0x82), (0x83, 0x83), (0x84, 0x84)]
MODELED_POSE = {0x52: (34, 1)}                                              # GC 801181C4 : comme les anneaux ; les autres nœud 36, sans mélange
RING_LOOK = 39                                                               # modèle de bouclier n : celui du bouclier DC 39 + n
MERGES = [(0x3A, 0x3F), (0x42, 0x40), (0x46, 0x41),                          # RESTA, BARTA, ZONDE MERGE (phase 183)
          (0x3B, 0x42), (0x3C, 0x43), (0x3E, 0x44), (0x43, 0x45),           # ANTI, SHIFTA, FOIE, GIBARTA MERGE (phase 186)
          (0x3D, 0x46), (0x3F, 0x47), (0x40, 0x48), (0x41, 0x49),           # DEBAND, GIFOIE, RAFOIE, RED MERGE (phase 187)
          (0x44, 0x4A), (0x45, 0x4B), (0x47, 0x4C), (0x48, 0x4D), (0x49, 0x4E)]   # RABARTA, BLUE, GIZONDE, RAZONDE, YELLOW MERGE
OLD_MERGES = (3, 7)
GC_SHIELD_MODELS, GC_SHIELD_TEXTURES = 0x10A, 0x11F                         # premières entrées des boucliers dans les archives du GC
# genres GC absents de la Ver.2 -> genre du groupe choisi : sabre (comme AGITO), dague, fusil, slicer
KINDS = {0x8A: (16, 1), 0x89: (15, 3), 0x8B: (17, 7), 0x8C: (18, 5), 0x93: (18, 5), 0x8D: (17, 7), 0x92: (18, 5)}
THROWN = {175, 177, 178, 195}                                                              # modèles GC repris comme objet lancé (second NJCM)
UNITS = [(0x42 + k, 0x44 + k) for k in range(6)]                             # Cure/… (phase 177) : (variante GC, variante DC)
CURES = [22, 23, 25, 26, 27, 24]                                            # poison, paralysie, lenteur, confusion, gel, choc
UNKNOWN_UNIT_STAT = 28
TOOLS = [(0x08, 0x25), (0x0C, 0x26),                                        # Moola, Parts of EGG BLASTER (phase 179) : variantes GC, DC
         (0x16, 0x27), (0x1D, 0x28), (0x20, 0x29)]                          # Amplifier of Resta, Barta, Zonde (phase 183)
GIFTS = [(0x0F, 0, 0x2A), (0x15, 1, 0x2B), (0x15, 2, 0x2C)]                 # AddSlot, Easter Egg, Jack-O'-Lantern (phase 185) : groupe, variante GC, variante DC
AMPS = [(0x17, 0x2D), (0x18, 0x2E), (0x1A, 0x2F), (0x1E, 0x30),             # Amplifier of Anti, Shifta, Foie, Gibarta (phase 186)
        (0x19, 0x31), (0x1B, 0x32), (0x1C, 0x33), (0x23, 0x34),             # Deband, Gifoie, Rafoie, Red (phase 187)
        (0x1F, 0x35), (0x24, 0x36), (0x21, 0x37), (0x22, 0x38), (0x25, 0x39),   # Rabarta, Blue, Gizonde, Razonde, Yellow
        (0x0A, 0x3A)]                                                     # Book of HITOGATA (phase 188) : pas un amplificateur, même liste
OLD_AMPS = (4, 13)
TOOLS200 = [(0x02, 0x3B), (0x04, 0x3C), (0x09, 0x3D)]                     # Iritista, Syncesta, Star Amplifier (phase 200)
TOOLS205 = [(0x27, 0x3E), (0x03, 0x3F), (0x05, 0x40), (0x06, 0x41)]       # Photon Booster, Blue-black stone, Magic Water, Parasitic cell Type D (205)
# armes données par ces outils (phase 205) : variante 1 d'un groupe du DC, même genre ; le jeu prend le modèle du groupe
SAME_LOOK = [(g, 1, g, 1) for g in (0x15, 0x2F, 0x45, 0x4E, 0x6D)]           # BURNING VISIT, BLACK KING BAR, SNOW QUEEN, IRON FAUST, POWER MASER
# objets de collection du GC, sans usage (phase 206) : (groupe GC, variante GC, variante DC) ; Cake (031402) existe déjà en Ver.2
KEEPSAKES = [(g, v, 0x42 + k) for k, (g, v) in enumerate(
    [(0x10, v) for v in range(3)] + [(0x14, v) for v in (0, 1, *range(3, 12))] + [(0x16, v) for v in range(7)] + [(0x17, v) for v in range(5)])]
PHOTONS, PHOTON_GROUP = 3, 0x10                                             # phase 415 : les trois premiers, au code du GC (17e table d'outils)
PHOTON_DROP_CLASS = 0x1A                                                    # classe d'outil du butin GC remplacée par Photon Drop
COMBI_LATER = set()                                                          # pièces de combinaison pas encore portées (aucune depuis la phase 212)
PARTS, PARTS_GROUP = [(0x0C + k, 0x09 + k) for k in range(8)], 0x0D        # Gi Gue's body … Rappy's Wing (phase 200), sans usage
PMT_SIZE, PMT_AT = 0x9800, "8C15840C"                                       # tampon de l'ItemPMT : 0x6800 à l'origine, 0x7800 (187), 0x9800 (204)
# cellules de mag du GC (phase 208) : combinaisons sur le mag équipé ; puis le Christmas Present (groupe GC, variante GC, variante DC)
CELLS = [(0x0B, 0x5C), (0x0D, 0x5D), (0x0E, 0x5E), (0x0F, 0x5F), (0x10, 0x60), (0x11, 0x61), (0x12, 0x62), (0x13, 0x63),
         (0x14, 0x64), (0x15, 0x65), (0x26, 0x66)]
XMAS = (0x15, 0, 0x67)
TOOLS211 = [(0x01, 0x68)]                                                   # Parasitic gene "Flow" (phase 211) : variante GC, variante DC
COMBI_RENAMED = {(2, 0x38, 0)}                                               # DAVIL'S TAIL (faute du GC), DEVIL'S TAIL (DC) : même mag
GIFTS_ABSENT = set()                                                        # donnés sur GC, inconnus du DC, retirés du tirage : plus aucun (412)
TOOL_GROUP, TOOL_USE = 0x0E, 1                                              # bit « Use » : sur GC, l'essai de combinaison le remplace
SHIELD_SE_LIKE = 1                                                          # sons d'un bouclier ordinaire du DC
# mags du niveau 100 du GC (phase 209) : types 0x39 à 0x41, mêmes numéros en Ver.2 ; « ???? » passe de 0x39 à 0x42
MAGS = list(range(0x39, 0x42))
MAG_FALLBACK, MAG_FALLBACK_GC = 0x39, 0x42                                  # rang de l'entrée « ???? » : DC d'origine, GC (et DC patché)
GC_MAG_MODELS, GC_MAG_TEXTURES = 0xC7, 0xDC                                 # GC 8043E0B8 / 8043E0C0 : premières entrées des mags dans les archives
MAG_LEVEL100_AT = 0x8043E138                                                # GC : table de 18 types (FUN_80111b5c), lue dans PsoV3.dol
# armes ajoutées après la phase 209 (en fin d'ids et d'archives) : FATSIA (phase 210), variante 1 de PLANTAIN LEAF
LATE_WEAPONS = [(0x56, 1, 0x56, 1),
                (0x9D, 0, 0x02, 18), (0x9E, 0, 0x09, 8)]                     # DARK FLOW (épée), DARK METEOR (Shot) : phase 212
LATE_BEFORE_FLOW = 1                                                        # ids : FATSIA, puis la Flow (211), puis les autres
SHOP_WEAPONS = 54                                                           # armes de la table vendues en boutique (avant LATE_WEAPONS)
MST_BOOST = 5                                                               # bonus de MST : champ « mst » du GC, entrée stat_boost (5, 0, n, 0) du DC
SRANK = _load("srank276").WEAPONS                                           # armes de rang S du GC (phase 276), ids à la fin
KINDS.update(_load("srank276").KINDS)
# armes des quêtes de Montague (phase 327), ids et archives à la fin : GI GUE BAZOOKA, S-BERILL'S HANDS #0, G-ASSASSIN'S SABERS,
# BOOMA'S, GOBOOMA'S, GIGOBOOMA'S CLAW, RAPPY'S FAN, GAL WIND
MONTAGUE = [(0x91, 0, 0x07, 13), (0x8E, 0, 0x03, 12), (0xA0, 0, 0x03, 13), (0xA2, 0, 0x0D, 6), (0xA2, 1, 0x0D, 7), (0xA2, 2, 0x0D, 8),
            (0xA1, 0, 0x05, 24), (0x96, 0, 0x05, 25)]
KINDS.update({0x91: (17, 7), 0xA0: (15, 3), 0x96: (18, 5)})
# phase 409 (docs/dc/509) : S-BERILL'S HANDS #1, au modèle de #0, puis Berill Photon (variante GC, variante DC) ; ids à la fin
BERILL = [(0x8E, 1, 0x03, 14)]
TOOLS409 = [(0x00, 0x69)]
# phase 412 (docs/dc/512) : AMORE ROSE, puis magic rock "Heart Key" ; ids à la fin
ROSE = [(0xA4, 0, 0x05, 26)]
TOOLS412 = [(0x07, 0x6A)]
KINDS.update({0xA4: (18, 5)})
EXTRA = {179: 785591}                                                        # modèle GC : image d'effet ajoutée à ses textures (420)
SECOND = {138, 139, 140, 141, 173, 174, 191, 194, 196, 198}                 # modèles GJ dont le second objet est gardé : autre main, objets lancés, projectiles (420)
LAST_ID = len(ROSE) + len(TOOLS412) + len(BERILL) + len(TOOLS409) + len(MONTAGUE) + len(SRANK) + FIRST_ID + len(WEAPONS) + len(SHIELDS) + len(UNITS) + len(TOOLS) + len(MERGES) + len(GIFTS) + len(AMPS) + len(TOOLS200) + len(PARTS) + len(RINGS) + len(SAME_LOOK) + len(TOOLS205) + len(KEEPSAKES) + len(MODELED) + len(CELLS) + 1 + len(MAGS) + len(LATE_WEAPONS) + len(TOOLS211) - 1
FILES = ["PSO/ITEMPMT.PRS", "PSO/ITEMMODEL.AFS", "PSO/ITEMTEXTURE.AFS"] + [
    f"PSO/TEXT{lang}.PR{k}" for lang, _ in w146.LANGS for k in (2, 3)] + ["PSO/ITEMPT.AFS", "PSO/ITEMRT.AFS", "PSO/ITEMMAGEDIT.PRS"]
# butin de l'épisode 2 (phase 202) : tables GC ItemPTl* et ItemRTl*, au format V2, en entrées 40 à 79 des deux AFS du DC
LOOT_EP2 = 40
PT_SIZES = [12, 12, 12, 36, 5, 5, 0x64 * 4, 0x64, 0x64, 10 * 4, None, 30, 60, 10, 10, 28 * 10 * 2, 190, 380, None, 10, 70]
PT_U16 = {6, 9, 15}                                                         # tables de mots : octets permutés
PT_KEEP_DC = 10                                                             # valeurs des bonus : même table GC en Ep1 et Ep2, gardée du DC
RT_MONSTERS, RT_BOXES = 0x65, 30
LOOT_RENAMED = {(0, 0x6C, 0),                                                # YASMINKOV 9000M (GC), 9200M (DC) : même arme (doc 17)
                (1, 2, 0x32), (3, 0x0D, 4), (3, 0x0D, 5)}                    # RICO'S EARRINGS, C-bringer's Right Arm, Delsabre's Left Arm (DC) : 411


def fail(msg):
    raise SystemExit("items176: " + msg)


def gc_weapon(gc, cls, var):
    n, s = gc.refs["weapon"][cls]
    if var >= n:
        fail(f"GC : arme {cls:#x}/{var} absente")
    return gc.pools["weapon"][s + var]


def gc_shield(gc, var):
    n, s = gc.refs["armor"][1]
    if var >= n:
        fail(f"GC : bouclier {var:#x} absent")
    return gc.pools["armor"][s + var]


def gc_unit(gc, var):
    n, s = gc.refs["unit"][0]
    if var >= n:
        fail(f"GC : unité {var:#x} absente")
    return gc.pools["unit"][s + var]


def gc_mag(gc, t):
    n, s = gc.refs["mag"][0]
    if t >= n:
        fail(f"GC : mag {t:#x} absent")
    return gc.pools["mag"][s + t]


def gc_tool(gc, var, group=TOOL_GROUP, use=True):
    """Fiche GC, avec le bit « Use » que la Ver.2 demande pour proposer l'usage. use faux : bit du GC gardé ; None : bit ôté."""
    n, s = gc.refs["tool"][group]
    if var >= n:
        fail(f"GC : outil {var:#x} absent")
    r = dict(gc.pools["tool"][s + var])
    if use:
        r["flags"] |= TOOL_USE
    elif use is None:
        r["flags"] &= ~TOOL_USE
    return r


def items():
    """(code DC, lecteur de fiche, classe ou variante GC…) dans l'ordre des ids : une phase de plus s'ajoute à la fin."""
    w = [((0, g, k), gc_weapon, (c, v)) for c, v, g, k in WEAPONS]
    (a, b, c, f, i), (d, e), (g, h) = OLD_WEAPONS, OLD_MERGES, OLD_AMPS
    amps = [((3, TOOL_GROUP, k), gc_tool, (v,)) for v, k in AMPS]
    merges = [((1, 2, k), gc_shield, (v,)) for v, k in MERGES]
    return (w[:a] + [((1, 2, k), gc_shield, (v,)) for v, k in SHIELDS]
            + [((1, 3, k), gc_unit, (v,)) for v, k in UNITS] + w[a:b]
            + [((3, TOOL_GROUP, k), gc_tool, (v,)) for v, k in TOOLS]
            + merges[:d]
            + [((3, TOOL_GROUP, k), gc_tool, (v, g)) for g, v, k in GIFTS]
            + w[b:c] + amps[:g] + merges[d:e] + w[c:f] + amps[g:h] + merges[e:] + w[f:i] + amps[h:] + w[i:OLD_WEAPONS_200]
            + [((3, PARTS_GROUP, k), gc_tool, (v, PARTS_GROUP, False)) for v, k in PARTS]
            + [((3, TOOL_GROUP, k), gc_tool, (v,)) for v, k in TOOLS200] + w[OLD_WEAPONS_200:]
            + [((1, 2, k), gc_shield, (v,)) for v, k in RINGS]
            + [((0, g, k), gc_weapon, (c, v)) for c, v, g, k in SAME_LOOK]
            + [((3, TOOL_GROUP, k), gc_tool, (v,)) for v, k in TOOLS205]
            + [((3, TOOL_GROUP, k), gc_tool, (v, g, None)) for g, v, k in KEEPSAKES]
            + [((1, 2, k), gc_shield, (v,)) for v, k in MODELED]
            + [((3, TOOL_GROUP, k), gc_tool, (v,)) for v, k in CELLS]
            + [((3, TOOL_GROUP, XMAS[2]), gc_tool, (XMAS[1], XMAS[0]))]
            + [((2, t, 0), gc_mag, (t,)) for t in MAGS]
            + [((0, g, k), gc_weapon, (c, v)) for c, v, g, k in LATE_WEAPONS[:LATE_BEFORE_FLOW]]
            + [((3, TOOL_GROUP, k), gc_tool, (v,)) for v, k in TOOLS211]
            + [((0, g, k), gc_weapon, (c, v)) for c, v, g, k in LATE_WEAPONS[LATE_BEFORE_FLOW:]]
            + [((0, g, k), gc_weapon, (c, v)) for c, v, g, k in SRANK]
            + [((0, g, k), gc_weapon, (c, v)) for c, v, g, k in MONTAGUE + BERILL]
            + [((3, TOOL_GROUP, k), gc_tool, (v,)) for v, k in TOOLS409]
            + [((0, g, k), gc_weapon, (c, v)) for c, v, g, k in ROSE]
            + [((3, TOOL_GROUP, k), gc_tool, (v,)) for v, k in TOOLS412])


def ids():
    """{code DC : id}"""
    return {code: FIRST_ID + i for i, (code, _f, _a) in enumerate(items())}


def gc_records(gc):
    """Fiches GC dans l'ordre des ids DC."""
    return [f(gc, *a) for _c, f, a in items()]


def model_list(gc):
    """Couples (modèle, texture) distincts des armes GC, dans l'ordre des entrées ajoutées aux deux archives."""
    out = []
    for c, v, _g, _k in WEAPONS:
        r = gc_weapon(gc, c, v)
        if (r["model"], r["texture"]) not in out:
            out.append((r["model"], r["texture"]))
    return out


NO_MODEL = 0xFFFF                                                           # KNUCKLE du GC : poings, pas de modèle


def srank_drawn(gc):
    """Armes de rang S à modèle GC (phase 277) ; KNUCKLE garde le modèle du genre (table 8C309138)."""
    return [w for w in SRANK if gc_weapon(gc, w[0], w[1])["model"] != NO_MODEL]


def srank_models(gc):
    """Modèles GC du rang S absents des archives portées, ajoutés à la fin (phase 277) : AXE (31, celui du groupe 0x20)."""
    m, out = model_list(gc), []
    for c, v, _g, _k in srank_drawn(gc):
        r = gc_weapon(gc, c, v)
        if (r["model"], r["texture"]) not in m + out:
            out.append((r["model"], r["texture"]))
    return out


def late_at(gc):
    """Première entrée des armes tardives (LATE_WEAPONS) dans la liste des archives ajoutées."""
    return len(archive_list(gc)) - len(LATE_WEAPONS) - len(srank_models(gc)) - len(MONTAGUE) - len(ROSE)


def archive_list(gc):
    """(modèle, texture) : entrées des archives du GC à ajouter, les MERGE, les armes, les boucliers de la phase 207, les
    mags, les armes tardives, le rang S (277), les armes de Montague (327), puis AMORE ROSE (412)."""
    shield = lambda vs: [(GC_SHIELD_MODELS + x["model"], GC_SHIELD_TEXTURES + x["texture"]) for x in (gc_shield(gc, v) for v in vs)]
    mag = [(GC_MAG_MODELS + gc_mag(gc, t)["model"], GC_MAG_TEXTURES + gc_mag(gc, t)["texture"]) for t in MAGS]
    late = [(gc_weapon(gc, c, v)["model"], gc_weapon(gc, c, v)["texture"]) for c, v, _g, _k in LATE_WEAPONS]
    last = [(gc_weapon(gc, c, v)["model"], gc_weapon(gc, c, v)["texture"]) for c, v, _g, _k in MONTAGUE + ROSE]
    return shield(v for v, _k in MERGES) + model_list(gc) + shield(v for v, _k in MODELED) + mag + late + srank_models(gc) + last


def mag_table(gc):
    """Table attendue dans mag209.cpp : entrées de modèle et de texture des neuf mags."""
    i = late_at(gc) - len(MAGS)
    return [(w146.DC_MODELS + i + j, w146.DC_TEXTURES + i + j) for j in range(len(MAGS))]


def dol_read(dol, addr, n):
    """Octets d'un exécutable GC à l'adresse donnée (sections texte et données)."""
    off, at, size = (struct.unpack_from(">18I", dol, k) for k in (0, 0x48, 0x90))
    for o, a, z in zip(off, at, size):
        if z and a <= addr and addr + n <= a + z:
            return dol[o + addr - a:o + addr - a + n]
    fail(f"PsoV3.dol : {addr:#x} hors des sections")


def check_mags(gc, dol):
    """mag209.cpp : modèles, table du niveau 100 lue dans le DOL du GC, bornes."""
    src = (EXT / "mag209.cpp").read_text(encoding="utf-8")
    got = [tuple(int(x, 0) for x in m) for m in re.findall(r"^    \{ (0x\w+), (0x\w+) \},", src, re.M)]
    if got != mag_table(gc):
        fail(f"{EXT}/mag209.cpp : modèles {got}, attendus {mag_table(gc)}")
    t = dol_read(dol, MAG_LEVEL100_AT, 18)
    if "level100[18] = { " + ", ".join(f"0x{x:02X}" for x in t) + " };" not in src or not set(t) <= set(MAGS):
        fail(f"{EXT}/mag209.cpp : table du niveau 100, attendue {t.hex()}")
    if f"FIRST = 0x{MAGS[0]:X}, MAGS = {len(MAGS)}, FALLBACK = 0x{MAG_FALLBACK_GC:X}, DC_FALLBACK = 0x{MAG_FALLBACK:X}," not in src:
        fail(f"{EXT}/mag209.cpp : bornes inattendues")


def build_mag_edit(C, dc_prs, gc_prs):
    """ItemMagEdit : lignes par type du DC (0 à 0x38), puis celles des neuf mags du GC, puis la ligne « ???? » du DC.
    Couleurs et palettes : celles du DC (palettes identiques au GC, au boutisme près)."""
    from convert import rel                                                  # noqa: E402
    d, g = C["prs"].decompress(dc_prs), C["prs"].decompress(gc_prs)
    rd, rg = rel.read_relocs(d, False)[0], rel.read_relocs(g, True)[0]
    ad, ag = struct.unpack_from("<6I", d, rd), struct.unpack_from(">6I", g, rg)
    td, tg = struct.unpack_from("<2I", d, ad[0]), struct.unpack_from(">2I", g, ag[0])
    n = MAG_FALLBACK + 1
    if ad[1] - ad[0] != 8 or td[1] - td[0] != 12 * n or ad[0] - td[1] != 12 * n or ad[2] - ad[1] != (2 * n + 3) // 4 * 4:
        fail("ItemMagEdit du DC : disposition inattendue")
    pal_d, pal_g = d[ad[2]:ad[3]], g[ag[2]:ag[3]]
    if len(pal_d) != len(pal_g) or any(struct.unpack_from("<BBhhh", pal_d, k) != struct.unpack_from(">BBhhh", pal_g, k)
                                       for k in range(0, len(pal_d), 8)):
        fail("ItemMagEdit : palettes du GC différentes")

    def rows(dt, gt, size):
        out = dt[:size * MAG_FALLBACK]
        if out != gt[:size * MAG_FALLBACK]:
            fail(f"ItemMagEdit : lignes 0 à 0x38 différentes du GC ({size} octets)")
        return out + gt[size * MAGS[0]:size * (MAGS[-1] + 1)] + dt[size * MAG_FALLBACK:size * n]

    sub0 = rows(d[td[0]:], g[tg[0]:], 12)
    sub1 = d[td[1]:td[1] + 12 * MAG_FALLBACK] + g[tg[0] + 12 * MAGS[0]:tg[0] + 12 * (MAGS[-1] + 1)] + d[td[1] + 12 * MAG_FALLBACK:td[1] + 12 * n]
    pairs, f0c, stages = rows(d[ad[1]:], g[ag[1]:], 2), rows(d[ad[3]:], g[ag[3]:], 1), rows(d[ad[5]:], g[ag[5]:], 1)
    if any(g[ag[5] + t] != 4 for t in MAGS) or any(x != 0xFF and x >= len(pal_d) // 8 for x in pairs):
        fail("ItemMagEdit : stade ou palette inattendus")
    pad = lambda b: b + bytes(-len(b) % 4)
    body = bytearray(d[:td[0]])
    a0 = len(body); body += sub0
    a1 = len(body); body += sub1
    ptr = len(body); body += struct.pack("<2I", a0, a1)
    places = []
    for blob in (pairs, pal_d, f0c, d[ad[4]:ad[5]], stages):
        places.append(len(body)); body += pad(blob)
    root = len(body); body += struct.pack("<6I", ptr, *places)
    out = rel.build(bytes(body), [ptr, ptr + 4] + [root + 4 * k for k in range(6)], root, False)
    if len(out) > 0x1000:
        fail(f"ItemMagEdit : {len(out)} octets, tampon 0x1000")
    return C["prs"].compress(out), f"ItemMagEdit : {len(d)} -> {len(out)} octets, {n + len(MAGS)} types"


def modeled_table(gc):
    """Table attendue dans shield207.cpp : variante DC, entrées de modèle et de texture, nœud, mélange additif."""
    i = late_at(gc) - len(MAGS) - len(MODELED)
    return [(k, w146.DC_MODELS + i + j, w146.DC_TEXTURES + i + j, *MODELED_POSE.get(v, (36, 0))) for j, (v, k) in enumerate(MODELED)]


def check_merges(gc, gc_raw):
    """Table de merge183.cpp : modèle, texture, techniques et gain du GC (ItemPMT, racine +0x4C : trois couples de 8 octets)."""
    u = lambda a: struct.unpack_from(">I", gc_raw, a)[0]
    boosts, rows = u(u(len(gc_raw) - 16) + 0x4C), []
    for i, (v, _k) in enumerate(MERGES):
        at = boosts + 24 * gc_shield(gc, v)["tech_boost"]
        b = [(gc_raw[at + 8 * j], round(struct.unpack_from(">f", gc_raw, at + 8 * j + 4)[0], 4)) for j in range(3)]
        b = [x for x in b if x[0] != 0xFF]
        if not b or [t for t, _g in b] != list(range(b[0][0], b[0][0] + len(b))) or len({g for _t, g in b}) != 1:
            fail(f"bouclier GC {v:#x} : techniques renforcées {b}")
        rows.append((w146.DC_MODELS + i, w146.DC_TEXTURES + i, b[0][0], len(b), b[0][1]))
    src = (EXT / "merge183.cpp").read_text(encoding="utf-8")
    body = src[src.index("merges[MERGES] = {"):]
    got = [(int(a, 0), int(b, 0), int(t), int(n), float(g)) for a, b, t, n, g in
           re.findall(r"^    \{ (\w+), (\w+), (\d+), (\d+), ([\d.]+)f \},", body[:body.index("\n};")], re.M)]
    if got != rows or f"MERGES = {len(rows)}, MERGE_FIRST = 0x{MERGES[0][1]:X}," not in src:
        fail(f"{EXT}/merge183.cpp : table {got}, attendue {rows}")


def weapon_table(gc):
    """Table attendue dans items176.cpp : groupe, variante, modèle, texture, nœuds photon, traînées, nœud du canon."""
    s8 = lambda x: x - 256 if x > 127 else x
    m, out, late, sm = model_list(gc), [], late_at(gc), srank_models(gc)
    n = len(WEAPONS) + len(LATE_WEAPONS)
    for j, (c, v, g, k) in enumerate(WEAPONS + LATE_WEAPONS + srank_drawn(gc) + MONTAGUE + BERILL + ROSE):
        r = gc_weapon(gc, c, v)
        p = (r["model"], r["texture"])
        if j >= n + len(srank_drawn(gc)):
            a = archive_list(gc)
            i = a.index(p, len(a) - len(MONTAGUE) - len(ROSE))              # 409 : S-BERILL'S HANDS #1 reprend l'entrée de #0
        elif j < len(WEAPONS) or (j >= n and p in m):
            i = len(MERGES) + m.index(p)                        # MERGE devant ; rang S à modèle déjà porté (277)
        elif j < n:
            i = late + j - len(WEAPONS)
        else:
            i = late + len(LATE_WEAPONS) + sm.index(p)
        node = s8(r["a1_0"]) if r["photon"] != 255 else -1      # sans photon, le jeu peindrait ce nœud en noir
        out.append((g, k, w146.DC_MODELS + i, w146.DC_TEXTURES + i, node, s8(r["a1_1"]), r["trail1_x"], r["trail1_y"],
                    r["trail2_x"], r["trail2_y"], r["projectile"]))
    return out


def gc_combis(C, gc_raw):
    """Combinaisons du GC pour TOOLS et AMPS, sous la forme de combi179.cpp. Aucune n'a de condition de mag ni de section."""
    u = lambda a: struct.unpack_from(">I", gc_raw, a)[0]
    n, at = struct.unpack_from(">II", gc_raw, u(u(len(gc_raw) - 16) + 0x44))
    dc, out, var = dict(TOOLS + AMPS + TOOLS200 + TOOLS205 + CELLS + TOOLS211 + TOOLS409 + TOOLS412), [], dict(SHIELDS + MERGES + RINGS + MODELED)
    arms = {(c, v): (g, k) for c, v, g, k in WEAPONS + SAME_LOOK + LATE_WEAPONS + MONTAGUE + BERILL + ROSE}

    def code(c):
        """Code DC d'un code GC : les boucliers repris changent de variante, les armes reprises de groupe et de variante."""
        if c[0] == 0 and (c[1], c[2]) in arms:
            return (0, *arms[(c[1], c[2])])
        if tuple(c[:2]) == (1, 2):
            if c[2] not in var and c[2] < SHIELDS[-1][1] - len(SHIELDS) + 1:
                return tuple(c)                                 # bouclier d'origine du DC (INVISIBLE GUARD, 412) ; nom contrôlé plus bas
            if c[2] not in var:
                fail(f"combinaison : bouclier GC {c[2]:#x} non repris")
            return (1, 2, var[c[2]])
        return tuple(c)
    for k in range(n):
        b = gc_raw[at + 16 * k:at + 16 * k + 16]
        if b[0] == 3 and b[1] == TOOL_GROUP and b[2] in dc:
            mag = b[3] == 2                                         # mag équipé : le seuil est son niveau, jamais un grind
            if b[12] != 0xFF or (b[9] != 0xFF and not mag) or (mag and b[10] != 0xFF):
                fail(f"combinaison {k} : condition de mag, de grind ou de classe non reprise")
            if {tuple(b[3:6]), tuple(b[6:9])} & COMBI_LATER:
                continue
            out.append((dc[b[2]], *code(b[3:6]), *code(b[6:9]), b[9] if mag else b[10], b[11]))
    return out


def check_combis(C, gc_raw):
    src = (EXT / "combi179.cpp").read_text(encoding="utf-8")
    body = src[src.index("combis[COMBIS] = {"):]
    rows = [tuple(int(x, 0) for x in re.findall(r"\w+", m)) for m in re.findall(r"^    \{ (.+) \},", body[:body.index("\n};")], re.M)]
    if rows != gc_combis(C, gc_raw):
        fail(f"{EXT}/combi179.cpp : table {rows}, attendue {gc_combis(C, gc_raw)}")
    if f"COMBIS = {len(rows)}, TOOLS = {len(TOOLS) + len(GIFTS) + len(AMPS) + len(TOOLS200) + len(TOOLS205)}, TOOL_FIRST = 0x{TOOLS[0][1]:X}, GIFT_FIRST = 0x{GIFTS[0][2]:X}, GIFT_LAST = 0x{GIFTS[-1][2]:X}," not in src or \
            f"TOOLS2_FIRST = 0x{CELLS[0][1]:X}, TOOLS2 = {len(CELLS) + 1 + len(TOOLS211) + len(TOOLS409) + len(TOOLS412)}, XMAS = 0x{XMAS[2]:X}, SOLD2 = {len(TOOLS409 + TOOLS412)}, SOLD2_FIRST = 0x{TOOLS409[0][1]:X}," not in src:
        fail(f"{EXT}/combi179.cpp : nombres inattendus")


def check_combi_names(C, gc_raw, gc, dc_raw, pr, gc_pr2):
    """Combinaisons d'outils : une pièce ou un résultat d'origine Ver.2 doit y porter le nom qu'il a sur GC (même code)."""
    P, text = C["itempmt"], C["text"]
    theirs, mine = P._code_index(gc), P._code_index(P.parse(C["prs"].decompress(dc_raw), False))
    gnames, ts = text.gc_collections(text.load(gc_pr2, True))[0], text.read_pair(*pr)[0]
    u = lambda a: struct.unpack_from(">I", gc_raw, a)[0]
    n, at = struct.unpack_from(">II", gc_raw, u(u(len(gc_raw) - 16) + 0x44))
    ported = {(0, c, v) for c, v, _g, _k in WEAPONS + SAME_LOOK + LATE_WEAPONS + MONTAGUE + BERILL + ROSE} | {(1, 2, v) for v, _k in SHIELDS + MERGES + RINGS + MODELED} | COMBI_LATER
    dc = dict(TOOLS + AMPS + TOOLS200 + TOOLS205 + CELLS + TOOLS211 + TOOLS409 + TOOLS412)
    for k in range(n):
        b = gc_raw[at + 16 * k:at + 16 * k + 16]
        if b[0] == 3 and b[1] == TOOL_GROUP and b[2] in dc:
            for c in (tuple(b[3:6]), tuple(b[6:9])):
                if c in ported:
                    continue
                if c[0] == 2 and c[2] == 0xFF:
                    c = (2, c[1], 0)
                if c in COMBI_RENAMED:
                    continue
                r = mine.get(c)
                if not r or ts.get_bytes(3, r["id"]) != gnames[theirs[c]["id"]]:
                    fail(f"combinaison {k} : {bytes(c).hex()} n'est pas le même objet en Ver.2")


def check_weapon_combis(C, gc_raw, gc, dc_raw, pr, gc_pr2):
    """Table de combi189.cpp : combinaisons du GC où l'objet utilisé est une arme (racine +0x44, type 0). Les armes reprises
    changent de code ; les autres doivent exister en Ver.2 sous le même code et le même nom. Pas de condition de mag ni de section."""
    u = lambda a: struct.unpack_from(">I", gc_raw, a)[0]
    n, at = struct.unpack_from(">II", gc_raw, u(u(len(gc_raw) - 16) + 0x44))
    arms = {(c, v): (g, k) for c, v, g, k in WEAPONS + SAME_LOOK + LATE_WEAPONS + MONTAGUE + BERILL + ROSE}
    P, text = C["itempmt"], C["text"]
    theirs, mine = P._code_index(gc), P._code_index(P.parse(C["prs"].decompress(dc_raw), False))
    gnames, ts = text.gc_collections(text.load(gc_pr2, True))[0], text.read_pair(*pr)[0]

    def code(c):
        if (c[1], c[2]) in arms:
            return arms[(c[1], c[2])]
        r = mine.get(tuple(c))
        if not r or ts.get_bytes(3, r["id"]) != gnames[theirs[tuple(c)]["id"]]:
            fail(f"combinaison d'armes : {bytes(c).hex()} absente de la Ver.2")
        return tuple(c[1:])
    rows = []
    for k in range(n):
        b = gc_raw[at + 16 * k:at + 16 * k + 16]
        if b[0] == 0:
            if b[3] != 0 or b[6] != 0 or b[9] != 0xFF or b[12] != 0xFF:
                fail(f"combinaison {k} : pièce non arme, ou condition de mag ou de section")
            rows.append((*code(b[0:3]), *code(b[3:6]), *code(b[6:9]), b[10], b[11]))
    src = (EXT / "combi189.cpp").read_text(encoding="utf-8")
    body = src[src.index("combis[COMBIS] = {"):]
    got = [tuple(int(x, 0) for x in re.findall(r"\w+", m)) for m in re.findall(r"^    \{ (.+) \},", body[:body.index("\n};")], re.M)]
    if got != rows:
        fail(f"{EXT}/combi189.cpp : table {got}, attendue {rows}")
    if f"COMBIS = {len(rows)}," not in src:
        fail(f"{EXT}/combi189.cpp : nombre inattendu")


def check_gifts(C, gc_raw, gc, dc_raw, pr, gc_pr2):
    """Table de gift185.cpp : celle du GC (ItemPMT, racine +0x50), sans les objets que la Ver.2 n'a pas. Un code n'a pas toujours
    le même sens (030E0B : Heart of Chu Chu sur GC, badge sur DC) : l'objet doit aussi avoir le même nom."""
    u = lambda a: struct.unpack_from(">I", gc_raw, a)[0]
    n, at = struct.unpack_from(">II", gc_raw, u(u(len(gc_raw) - 16) + 0x50))
    P, text = C["itempmt"], C["text"]
    theirs, mine = P._code_index(gc), P._code_index(P.parse(C["prs"].decompress(dc_raw), False))
    gnames, ts = text.gc_collections(text.load(gc_pr2, True))[0], text.read_pair(*pr)[0]
    rows, absent = [], set()
    cells = {(3, TOOL_GROUP, v): (3, TOOL_GROUP, k) for v, k in CELLS}       # cellules reprises (phase 208) : code DC
    cells.update({(0, c, v): (0, g, k) for c, v, g, k in ROSE})              # AMORE ROSE (412)
    for i, dc in [(v, k) for g, v, k in GIFTS + [XMAS] if g == 0x15]:
        m, p = struct.unpack_from(">II", gc_raw, at + 8 * i)
        for j in range(m):
            *code, w = gc_raw[p + 4 * j:p + 4 * j + 4]
            name = gnames[theirs[tuple(code)]["id"]]
            if tuple(code) in cells:
                rows.append((dc, *cells[tuple(code)], w))
                continue
            r = mine.get(tuple(code))
            if r and ts.get_bytes(3, r["id"]) == name:
                rows.append((dc, *code, w))
            else:
                absent.add(name.decode("latin-1"))
    src = (EXT / "gift185.cpp").read_text(encoding="utf-8")
    body = src[src.index("gifts[GIFTS] = {"):]
    got = [tuple(int(x, 0) for x in m.split(",")) for m in re.findall(r"^    \{ (.+?) \},", body[:body.index("\n};")], re.M)]
    if got != rows or absent != GIFTS_ABSENT or f"GIFTS = {len(rows)}, ADDSLOT = 0x{GIFTS[0][2]:X}," not in src:
        fail(f"{EXT}/gift185.cpp : table {got}, attendue {rows} ; absents {absent}")


def check_source(gc):
    """La table et les nombres de l'extension sont ceux des fiches GC."""
    src = (EXT / "items176.cpp").read_text(encoding="utf-8")
    body = src[src.index("weapons[WEAPONS] = {"):]
    rows = [tuple(int(x, 0) for x in m.split(",")) for m in re.findall(r"^    \{ (.+?) \},", body[:body.index("};")], re.M)]
    if rows != weapon_table(gc):
        fail(f"{EXT}/items176.cpp : table {rows}, attendue {weapon_table(gc)}")
    if f"WEAPONS = {len(WEAPONS) + len(LATE_WEAPONS) + len(srank_drawn(gc)) + len(MONTAGUE) + len(BERILL) + len(ROSE)}, SHOP_WEAPONS = {SHOP_WEAPONS}, SHIELDS = {len(SHIELDS)}, SHIELD_FIRST = 0x{SHIELDS[0][1]:X}," not in src:
        fail(f"{EXT}/items176.cpp : nombres inattendus")
    if f"UNITS = {len(UNITS)}, UNIT_FIRST = 0x{UNITS[0][1]:X} " not in src or \
            [gc_unit(gc, v)["stat"] for v, _k in UNITS] != CURES:
        fail(f"{EXT} : unités inattendues")
    keep = (EXT / "keep206.cpp").read_text(encoding="utf-8")
    pd = ids()[(3, TOOL_GROUP, KEEPSAKES[0][2])]
    if KEEPSAKES[0][:2] != (0x10, 0) or f"GC_PHOTON_DROP_CLASS = 0x{PHOTON_DROP_CLASS:X}, PHOTON_DROP_ID = 0x{pd:X}," not in keep:
        fail(f"{EXT}/keep206.cpp : Photon Drop, id 0x{pd:X} attendu")
    ring = (EXT / "ring203.cpp").read_text(encoding="utf-8")
    looks = [RING_LOOK + gc_shield(gc, v)["model"] for v, _k in RINGS]
    want = looks[::8]
    if looks != [x for x in want for _ in range(8)] or f"RING_FIRST = 0x{RINGS[0][1]:X}, RINGS = {len(RINGS)}," not in ring or \
            "ring_look[RING_COLOURS] = { " + ", ".join(map(str, want)) + " };" not in ring:
        fail(f"{EXT}/ring203.cpp : modèles des anneaux, attendus {want}")
    src = (EXT / "shield207.cpp").read_text(encoding="utf-8")
    got = [tuple(int(x, 0) for x in m) for m in re.findall(r"^    \{ (\w+), (\w+), (\w+), (\d+), (\d) \},", src, re.M)]
    if got != modeled_table(gc) or f"SHIELDS = {len(MODELED)}," not in src:
        fail(f"{EXT}/shield207.cpp : table {got}, attendue {modeled_table(gc)}")
    n, man = len(archive_list(gc)), (EXT / "core.json").read_text(encoding="utf-8")
    for at, v in (("8C15894C", LAST_ID), ("8C1941F8", w146.DC_TEXTURES + n), ("8C194214", w146.DC_MODELS + n),
                  (PMT_AT, PMT_SIZE), ("8C194224", 12 * w146.SLOT_NEW), ("8C194548", w146.SLOT_NEW)):
        if not re.search(rf'"at": "{at}",\s+"expect": "\w+",\s+"value": "{v:08X}"', man):
            fail(f"{EXT}/core.json : mot {at}, {v:08X} attendu")


def gc_stars(gc, r):
    """Étoiles d'une fiche GC ; les outils n'en ont pas (ids avant la table), ni les mags du niveau 100 (ids après)."""
    k = r["id"] - w146.GC_V3_FIRST_ID
    return gc.blobs["star_value"][k] if 0 <= k < len(gc.blobs["star_value"]) else 0


# ---- ItemPMT ---------------------------------------------------------------------------------
# ---- phase 259 : lignes communes de l'ItemPMT (équilibrage GC, docs/dc/379) ---------------------------------------
COMMON_FIELDS = {                                                      # champs d'équilibrage repris du GC, par famille
    "weapon": ["usability", "atp_min", "atp_max", "atp_req", "mst_req", "ata_req", "max_grind", "special", "ata",
               "stat_boost"],
    "armor": ["dfp", "evp", "usability", "level", "efr", "eth", "eic", "edk", "elt", "dfp_range", "evp_range",
              "stat_boost"],
    "unit": ["amount", "modifier"],
    "mag": ["feed_table", "photon_blast", "activation", "on_pb_full", "on_low_hp", "on_death", "on_boss", "f_pb_full",
            "f_low_hp", "f_death", "f_boss", "usability"],
    "tool": ["amount", "cost"],
}


def common_kind(code):
    return {0: "weapon", 2: "mag", 3: "tool"}.get(code[0]) or ("unit" if code[1] == 3 else "armor")


def common_fields(code):
    return COMMON_FIELDS[common_kind(code)]


def common_codes(C, gc, dc_raw, pr, gc_pr2):
    """Codes présents des deux côtés pour le même objet (même nom anglais ; « - » et « ° » confondus) : {code: nom}."""
    P, text = C["itempmt"], C["text"]
    dc = P.parse(C["prs"].decompress(dc_raw), False)
    theirs, mine = P._code_index(gc), P._code_index(dc)
    gnames, ts = text.gc_collections(text.load(gc_pr2, True))[0], text.read_pair(*pr)[0]
    norm = lambda b: b.replace(b"\xb0", b"-")
    out = {}
    for c, r in mine.items():
        if c in theirs and (norm(ts.get_bytes(3, r["id"])) == norm(gnames[theirs[c]["id"]]) or c in LOOT_RENAMED):
            out[c] = ts.get_bytes(3, r["id"]).decode("latin-1")
    return out


def boost_with_mst(gb, mst):
    """Entrée de bonus DC d'une arme GC : son bonus gb (stat_a, stat_b, a, b) et sa MST. Sans autre bonus, la MST est le
    bonus (MST_BOOST, 0, mst, 0) ; avec un autre bonus (phase 271), elle va dans la seconde case, lue par
    ext271_mst (ext/equilibrage271) : le jeu ne lit que la première."""
    gb = tuple(gb)
    if not mst:
        return gb
    if not gb[0]:
        return (MST_BOOST, 0, mst, 0)
    if gb[1] or gb[3]:
        fail(f"arme GC : bonus {gb} à deux cases et MST {mst}")
    return (gb[0], MST_BOOST, gb[2], mst)


def gc_common_lines(P, dc, gc, common, boost, boosts):
    """Recopie les champs d'équilibrage du GC dans les fiches DC des codes communs (en place, avant les ajouts).
    MST d'une arme GC : un bonus de stat (MST_BOOST), comme pour les armes ajoutées ; si l'arme a déjà un bonus, dans la
    seconde case de son entrée (phase 271, boost_with_mst)."""
    mine, theirs = P._code_index(dc), P._code_index(gc)
    gboosts = P.blob_elements(gc, "stat_boost")
    owners = {}
    for c, r in mine.items():
        owners.setdefault(id(r), []).append(c)
    changed, shared, mst_both, plan = 0, [], [], {}
    for c in sorted(common):
        d, g = mine[c], theirs[c]
        new = {f: g[f] for f in common_fields(c)}
        if "stat_boost" in new:
            new["stat_boost"] = boost(g["stat_boost"])
            if g.get("mst"):
                if g["stat_boost"]:
                    mst_both.append(c)
                b = struct.pack("<BBHH", *boost_with_mst(gboosts[g["stat_boost"]], g["mst"]))
                if b not in boosts:
                    boosts.append(b)
                new["stat_boost"] = boosts.index(b)
        plan.setdefault(id(d), (d, []))[1].append((c, new))
    for d, todo in plan.values():
        own = owners[id(d)]
        if len(own) > 1 and (len(todo) != len(own) or any(n != todo[0][1] for _c, n in todo)):
            shared += [c for c, _n in todo]                  # fiche DC partagée, valeurs GC différentes : gardée
            continue
        if any(d[f] != v for f, v in todo[0][1].items()):
            changed += 1
        d.update(todo[0][1])
    for c in shared:
        common.pop(c)
    return (f"ItemPMT, équilibrage GC (phase 259) : {len(common)} codes communs repris, {changed} fiches changées ; "
            f"fiches DC partagées gardées : {[bytes(c).hex() for c in sorted(shared)]} ; "
            f"MST en seconde case (arme à deux bonus, phase 271) : {[bytes(c).hex() for c in mst_both]}")


def aims(P, gc):
    """Phase 420 : portées de visée du GC des armes portées. (lignes distinctes, [groupe, de, à, ligne] comme portees420.cpp)."""
    g, rows, at = P.blob_elements(gc, "weapon_range"), [], {}
    for c, _v, group, k in WEAPONS + LATE_WEAPONS + MONTAGUE + ROSE + BERILL:
        if c < 0x89:
            continue
        if g[c] not in rows:
            rows.append(g[c])
        at[group, k] = rows.index(g[c])
    table = []
    for (group, k), n in sorted(at.items()):
        if table and [table[-1][0], table[-1][2], table[-1][3]] == [group, k - 1, n]:
            table[-1][2] = k
        else:
            table.append([group, k, k, n])
    return rows, table


def add_aims(P, dc, gc):
    rows, table = aims(P, gc)
    d = P.blob_elements(dc, "weapon_range")
    src = (EP2 / "ext/srank276/portees420.cpp").read_text(encoding="utf-8")
    if [[int(x) for x in m] for m in re.findall(r"\{ (\d+), (\d+), (\d+), (\d+) \}", src)] != table or f"FIRST_ROW = {len(d)}," not in src:
        fail(f"portees420.cpp : attendu {table}, première ligne {len(d)}")
    dc.blobs["weapon_range"] = P.blob_v2("weapon_range", d + rows)
    return f"phase 420 : {len(rows)} portées de visée du GC en {len(d)}..{len(d) + len(rows) - 1}"


def build_pmt(C, dc_raw, gc, common=None, say=print):
    P = C["itempmt"]
    dc = P.parse(C["prs"].decompress(dc_raw), False)
    say(_load("srank275").add_groups(P, dc))                                  # phase 275 : groupes 0x89..0x8D
    say(_load("srank276").add_ranges(P, dc, gc))                              # phase 276 : leurs portées
    say(add_aims(P, dc, gc))
    used = {r["id"] for t in P.ITEM_TABLES for r in dc.pools[t]}
    if max(used) != FIRST_ID - 1:
        fail(f"ItemPMT : dernier id {max(used):#x}")
    gkind, dkind = P.blob_elements(gc, "weapon_kind"), P.blob_elements(dc, "weapon_kind")
    sb = dc.blobs["stat_boost"]
    boosts, gboosts = [sb[6 * i:6 * i + 6] for i in range(len(sb) // 6)], P.blob_elements(gc, "stat_boost")
    if any(sb[6 * len(boosts):]):
        fail("ItemPMT : fin de la table des bonus non nulle")

    def boost(i):
        """Index DC du bonus GC : le même s'il a le même contenu, sinon une entrée de plus."""
        if not i:
            return 0
        b = struct.pack("<BBHH", *gboosts[i])
        if i < len(boosts) and boosts[i] == b:
            return i
        if b not in boosts:
            boosts.append(b)
        return boosts.index(b)

    if common is not None:                                                     # phase 259 : lignes communes du GC
        say(gc_common_lines(P, dc, gc, common, boost, boosts))

    # armes : insérées à la suite de leur groupe, les groupes suivants descendent
    pool, num = dc.pools["weapon"], ids()
    refs = dc.refs["weapon"]
    for c, v, g, k in WEAPONS + SAME_LOOK + LATE_WEAPONS + SRANK + MONTAGUE + BERILL + ROSE:
        n, s = refs[g]
        if k != n:
            fail(f"groupe {g:#x} : variante {k} attendue, {n} trouvées")
        gk, dk = gkind[c][0], dkind[g][0]
        if (gk, dk) != KINDS.get(c, (dk, dk)):
            fail(f"arme GC {c:#x} : genre {gk}, genre {dk} du groupe {g:#x}")
        r = gc_weapon(gc, c, v)
        if r["mst"] and r["stat_boost"]:
            fail(f"arme GC {c:#x}/{v} : bonus de MST et autre bonus")
        new = {f: r.get(f, 0) for f, _ in P.KINDS["weapon"][0]}
        new.update(id=num[(0, g, k)], stat_boost=boost(r["stat_boost"]))
        if common is None and (c, v, g, k) in SRANK:                         # phase 279 : en ep, stats du Ver.2
            new.update(_load("srank279").ep_stats(P, dc, g))
        if r["mst"]:                                                         # Ver.2 : la MST d'une arme est un bonus de stat
            b = struct.pack("<BBHH", MST_BOOST, 0, r["mst"], 0)
            if b not in boosts:
                boosts.append(b)
            new["stat_boost"] = boosts.index(b)
        if any(t < s + n < t + m for h, (m, t) in enumerate(refs) if h != g):
            fail(f"groupe {g:#x} : sa fin est à l'intérieur d'un autre groupe")
        pool.insert(s + n, new)
        dc.refs["weapon"] = refs = [(m + 1, t) if h == g else (m, t + (t >= s + n)) for h, (m, t) in enumerate(refs)]
    # boucliers : insérés avant l'entrée « ???? », que le jeu prend au rang « nombre de boucliers »
    (fn, fs), (n, s) = dc.refs["armor"]
    if n != SHIELDS[0][1] or s != 0 or fs <= n:
        fail(f"ItemPMT : boucliers {n} au rang {s}, armures au rang {fs}")
    effects = {r["block_effect"] for r in dc.pools["armor"][s:s + n]}
    new = []
    for v, k in SHIELDS + MERGES + RINGS + MODELED:
        r = gc_shield(gc, v)
        if r["stat_boost"] or bool(r["tech_boost"]) != ((v, k) in MERGES) or r["block_effect"] not in effects:
            fail(f"bouclier GC {v:#x} : champ inconnu du DC {r}")
        rec = {f: r.get(f, 0) for f, _ in P.KINDS["armor"][0]}
        rec["id"] = num[(1, 2, k)]
        new.append(rec)
    dc.pools["armor"][n:n] = new
    dc.refs["armor"] = [(fn, fs + len(new)), (n + len(new), s)]
    se = dc.blobs["shield_effect"]
    if len(se) != 8 * (n + 1):
        fail(f"ItemPMT : sons des boucliers, {len(se)} octets")
    dc.blobs["shield_effect"] = se[:8 * n] + se[8 * SHIELD_SE_LIKE:8 * SHIELD_SE_LIKE + 8] * len(new) + se[8 * n:]
    # unités : insérées avant « ???? », qui prend l'effet 28 comme sur GC (le 22 est maintenant Cure/Poison)
    (n, s), = dc.refs["unit"]
    last = dc.pools["unit"][s + n]
    if n != UNITS[0][1] or s != 0 or last["stat"] != CURES[0]:
        fail(f"ItemPMT : {n} unités, dernière {last}")
    last["stat"] = UNKNOWN_UNIT_STAT
    new = [{f: gc_unit(gc, v).get(f, 0) for f, _ in P.KINDS["unit"][0]} for v, _k in UNITS]
    for i, rec in enumerate(new):
        rec["id"] = num[(1, 3, UNITS[i][1])]
    dc.pools["unit"][n:n] = new
    dc.refs["unit"] = [(n + len(new), s)]
    # outils : à la fin de leur groupe ; l'entrée « ???? » du groupe suivant descend
    n, s = dc.refs["tool"][TOOL_GROUP]
    if n != TOOLS[0][1]:
        fail(f"ItemPMT : {n} outils dans le groupe {TOOL_GROUP:#x}")
    tools = [(TOOL_GROUP, v, k) for v, k in TOOLS] + GIFTS + [(TOOL_GROUP, v, k) for v, k in AMPS + TOOLS200 + TOOLS205] + KEEPSAKES + [(TOOL_GROUP, v, k) for v, k in CELLS] + [XMAS] + [(TOOL_GROUP, v, k) for v, k in TOOLS211 + TOOLS409 + TOOLS412]
    if [k for _g, _v, k in tools] != list(range(n, n + len(tools))):
        fail("outils : variantes DC non contiguës")
    new = [{f: gc_tool(gc, v, g, True if (g, v, k) not in KEEPSAKES else None).get(f, 0) for f, _ in P.KINDS["tool"][0]} for g, v, k in tools]
    for rec, (_g, _v, k) in zip(new, tools):
        rec["id"] = num[(3, TOOL_GROUP, k)]
    dc.pools["tool"][s + n:s + n] = new
    dc.refs["tool"] = [(m + len(new), t) if h == TOOL_GROUP else (m, t + (len(new) if t >= s + n else 0))
                       for h, (m, t) in enumerate(dc.refs["tool"])]
    # morceaux de monstres (phase 200) : à la fin de leur groupe, sans « Use »
    n, s = dc.refs["tool"][PARTS_GROUP]
    if n != PARTS[0][1]:
        fail(f"ItemPMT : {n} outils dans le groupe {PARTS_GROUP:#x}")
    new = [{f: gc_tool(gc, v, PARTS_GROUP, False).get(f, 0) for f, _ in P.KINDS["tool"][0]} for v, _k in PARTS]
    for rec, (_v, k) in zip(new, PARTS):
        rec["id"] = num[(3, PARTS_GROUP, k)]
    dc.pools["tool"][s + n:s + n] = new
    dc.refs["tool"] = [(m + len(new), t) if h == PARTS_GROUP else (m, t + (len(new) if t >= s + n else 0))
                       for h, (m, t) in enumerate(dc.refs["tool"])]
    # phase 415 : groupe 0x10 du GC, après « ???? ». Mêmes fiches et mêmes ids que les anciens rangs 0x42 à 0x44, gardés
    if len(dc.refs["tool"]) != PHOTON_GROUP or [x[:2] for x in KEEPSAKES[:PHOTONS]] != [(PHOTON_GROUP, k) for k in range(PHOTONS)]:
        fail(f"ItemPMT : {len(dc.refs['tool'])} groupes d'outils")
    dc.refs["tool"].append((PHOTONS, dc.refs["tool"][TOOL_GROUP][1] + KEEPSAKES[0][2]))
    # mags (phase 209) : insérés avant « ???? », que le jeu prend au rang « nombre de mags »
    (n, s), = dc.refs["mag"]
    if n != MAG_FALLBACK or s != 0 or len(dc.pools["mag"]) != n + 1:
        fail(f"ItemPMT : {n} mags au rang {s}, {len(dc.pools['mag'])} fiches")
    new = [{f: gc_mag(gc, t).get(f, 0) for f, _ in P.KINDS["mag"][0]} for t in MAGS]
    for rec, t in zip(new, MAGS):
        rec["id"] = num[(2, t, 0)]
    dc.pools["mag"][n:n] = new
    dc.refs["mag"] = [(n + len(new), s)]
    # étoiles et bonus
    stars = bytearray(dc.blobs["star_value"])
    if len(stars) != w146.STAR_LAST_DC - w146.STAR_FIRST + 2:
        fail(f"ItemPMT : table des étoiles de {len(stars)} octets")
    stars += bytes(LAST_ID - w146.STAR_FIRST + 1 - len(stars))
    for i, r in enumerate(gc_records(gc)):
        stars[FIRST_ID + i - w146.STAR_FIRST] = gc_stars(gc, r)
    for name, b in (("star_value", bytes(stars)), ("stat_boost", b"".join(boosts))):
        dc.blobs[name] = b + bytes(-len(b) % 4)
    body = P.build_v2(dc)
    if len(body) > PMT_SIZE:
        fail(f"ItemPMT : {len(body)} octets, tampon {PMT_SIZE}")
    return body


def check_pmt(C, dc_raw, body, gc, common=None):
    """Objets du DC identiques par code (en équilibrage GC : lignes communes conformes au GC, phase 259), les nouveaux
    conformes au GC, tables d'origine gardées."""
    P = C["itempmt"]
    a, b = P.parse(C["prs"].decompress(dc_raw), False), P.parse(body, False)
    _load("srank275").add_groups(P, a)                                         # phases 275 et 276 : même forme que b
    _load("srank276").add_ranges(P, a, gc)
    add_aims(P, a, gc)
    ca, cb = P._code_index(a), P._code_index(b)
    codes = list(ids())
    gci = P._code_index(gc)
    sb_b, sb_g = P.blob_elements(b, "stat_boost"), P.blob_elements(gc, "stat_boost")

    def same(k):
        if k not in (common or {}):
            return cb.get(k) == ca[k]
        want = dict(ca[k])
        want.update({f: gci[k][f] for f in common_fields(k) if f != "stat_boost"})
        got = dict(cb.get(k, {}))
        if "stat_boost" in common_fields(k):
            g = gci[k]
            exp = boost_with_mst(sb_g[g["stat_boost"]], g.get("mst"))
            if sb_b[got.pop("stat_boost")] != exp:
                return False
            want.pop("stat_boost")
        return got == want
    bad = [k for k in ca if not same(k)]
    extra = sorted(set(cb) - set(ca))
    alias = {(3, PHOTON_GROUP, k): (3, TOOL_GROUP, KEEPSAKES[k][2]) for k in range(PHOTONS)}      # phase 415
    if any(cb.get(x) != cb.get(y) for x, y in alias.items()):
        fail("ItemPMT relu : groupe 0x10")
    if bad or extra != sorted(codes + list(alias)):
        fail(f"ItemPMT relu : objets changés {bad[:5]}, nouveaux {extra}")
    for code, i, r in zip(codes, range(FIRST_ID, LAST_ID + 1), gc_records(gc)):
        n = cb[code]
        if common is None and code[0] == 0 and _load("srank279").base_group(code[1]):
            r = dict(r, **_load("srank279").ep_stats(P, a, code[1]))          # phase 279 : en ep, stats du Ver.2
        diff = [f for f in n if f in r and f not in ("id", "stat_boost") and n[f] != r[f]]
        star = b.blobs["star_value"][i - w146.STAR_FIRST]
        if diff or n["id"] != i or star != gc_stars(gc, r):
            fail(f"ItemPMT relu : {code}, champs {diff}, id {n['id']:#x}, étoiles {star}")
        want = (MST_BOOST, 0, r["mst"], 0) if r.get("mst") else P.blob_elements(gc, "stat_boost")[r.get("stat_boost", 0)]
        if "stat_boost" in n and P.blob_elements(b, "stat_boost")[n["stat_boost"]] != want:
            fail(f"ItemPMT relu : {code}, bonus de stats")
    ph = [t.pools["armor"][t.refs["armor"][1][1] + t.refs["armor"][1][0]] for t in (a, b)]
    if ph[0] != ph[1]:
        fail("ItemPMT relu : l'entrée « ???? » des boucliers a changé")
    if a.pools["mag"][a.refs["mag"][0][0]] != b.pools["mag"][b.refs["mag"][0][0]] or b.refs["mag"][0][0] != MAG_FALLBACK_GC:
        fail("ItemPMT relu : l'entrée « ???? » des mags a changé")
    for name, x in a.blobs.items():
        y = b.blobs[name]
        keep = x[:-8] if name == "shield_effect" else x
        if y[:len(keep)] != keep or (name not in ("star_value", "stat_boost", "shield_effect") and x != y):
            fail(f"ItemPMT relu : table {name} changée")
    n = len(common or ())
    return (f"ItemPMT : {len(body)} octets sur {PMT_SIZE}, {len(ca) - n} objets du DC identiques, "
            + (f"{n} lignes communes conformes au GC, " if common is not None else "")
            + f"{len(codes)} nouveaux conformes au GC")


# ---- modèles et textures -----------------------------------------------------------------------
def build_model(C, raw, thrown=False, motion=False, second=False):
    """NJ ou GJ du GC -> blocs NJTL et NJCM du DC (sans mouvement : aucune de ces classes d'armes n'en lit).
    motion : un mag garde son NMDM (le DC le joue sur le mag équipé, 8C07F400).
    second : le second NJCM d'un GJ est gardé (phase 327)."""
    from convert import gj2nj, njm                       # noqa: E402
    nj = C["nj"]
    conv = gj2nj.convert(raw, gj2nj.Opts())[0] if raw[:2] == b"GJ" else nj.convert(raw, True)[0]
    chunks, keep = nj.iff_chunks(conv)[0], []
    for k, (tag, p, sz) in enumerate(chunks):
        if tag != "NMDM" and not (tag == "POF0" and k and chunks[k - 1][0] == "NMDM"):
            keep.append(conv[p - 8:p + sz])
    if raw[:2] == b"GJ":                                 # RED SCORPIO : le second NJCM est le projectile du GC, non repris
        keep = keep[:6 if second else 4]
    if thrown:                                           # comme Slicer : second NJCM = l'objet lancé
        keep += keep[2:4]
    moved = motion and raw[:2] != b"GJ" and any(t == "NMDM" for t, _p, _s in chunks)
    if moved:
        rc = nj.iff_chunks(raw)[0]
        k = next(i for i, c in enumerate(rc) if c[0] == "NMDM")
        sub = b"".join(raw[p - 8:p + sz] for _t, p, sz in rc[k:k + 2])
        keep.append(njm.convert(sub, True)[0])
    out = b"".join(keep)
    tags = [t for t, _p, _s in nj.iff_chunks(out)[0]]
    if tags != ["NJTL", "POF0", "NJCM", "POF0"] + ["NJCM", "POF0"] * (thrown or second) + ["NMDM", "POF0"] * moved:
        fail(f"modèle : blocs {tags}")
    return out


def texlist_count(C, model):
    p = next(p for t, p, _s in C["nj"].iff_chunks(model)[0] if t == "NJTL")
    return struct.unpack_from("<I", model, p + 4)[0]


def add_texture_name(C, model, name):
    """Un nom de plus à la fin de la liste NJTL (premier bloc) : la dernière texture du PVM ne sert à aucun matériau."""
    nj = C["nj"]
    (_t, p, sz), (_t2, p2, sz2) = nj.iff_chunks(model)[0][:2]
    d = model[p:p + sz]
    at, n = struct.unpack_from("<2I", d)
    names = [d[q:d.index(b"\0", q)] for q in (struct.unpack_from("<I", d, at + 12 * k)[0] for k in range(n))] + [name.encode("latin-1")]
    pos, rows, text = 8 + 12 * (n + 1), b"", b""
    for q in names:
        rows += struct.pack("<3I", pos + len(text), 0, 0)
        text += q + b"\0"
    body = struct.pack("<2I", 8, n + 1) + rows + text + bytes(-len(text) % 4)
    pof = nj.pof0_encode([0] + [8 + 12 * k for k in range(n + 1)])
    return b"NJTL" + struct.pack("<I", len(body)) + body + b"POF0" + struct.pack("<I", len(pof)) + pof + model[p2 + sz2:]


def build_texture(C, raw, used, extra=None):
    """GVM -> PVM ; index global du GC, ou un neuf s'il est pris : le jeu partage les textures de même index."""
    g = C["gvr"].read_gvm(raw)
    out = []
    for e, t in zip(g.entries, g.textures):
        gbix = e.get("gbix", 0)
        if gbix in used:
            gbix = max(used) + 1
        used.add(gbix)
        out.append((e["name"], C["gvm2pvm"].convert_texture(t)[0], gbix))
    out += [extra] if extra else []
    return C["pvr"].write_pvm(C["pvr"].new_pvm(out, flags=0x109)), len(out)


def afs_extend(C, old, blobs, count):
    """Même taille de fichier : la zone d'index raccourcit des secteurs ajoutés, les entrées descendent."""
    afs = C["afs"]
    arc = afs.read(old)
    if len(arc.files) != count or arc.header_size != 0x80000:
        fail(f"AFS : {len(arc.files)} entrées, index {arc.header_size:#x}")
    k = sum((len(b) + SECTOR - 1) // SECTOR for b in blobs)
    out = afs.write(afs.AfsArchive(arc.files + blobs, 0x80000 - k * SECTOR, None))
    if len(out) != len(old) or afs.read(out).files != arc.files + blobs:
        fail("AFS : relecture différente")
    return out


# ---- textes ------------------------------------------------------------------------------------
def build_text(C, pr2, pr3, gc_pr2, gids):
    text = C["text"]
    ts, info = text.read_pair(pr2, pr3)
    names, descs = text.gc_collections(text.load(gc_pr2, True))[:2]
    old = w146.array_pointers(ts)
    if ts.count(3) != FIRST_ID or ts.count(8) != w146.DESC_COUNT_DC or \
            ts.array_order.index(9) != ts.array_order.index(8) + 1:
        fail("textes : collections inattendues")
    for k in range(FIRST_ID - w146.DESC_COUNT_DC):       # les mags lisaient déjà la collection 9 : mêmes mots
        ts.collections[8].append(ts.collections[9][k])
        ts.is_ptr[8].append(ts.is_ptr[9][k])
    for i, g in enumerate(gids):
        ts.set(3, FIRST_ID + i, names[g])
        ts.set(8, FIRST_ID + i, descs[g] if g < len(descs) else b"")   # mags du niveau 100 : pas de description sur GC
    w146.remap_array_pointers(ts, old)
    out = text.write_pair(ts, info["seed_pr2"], info["seed_pr3"])
    a, b = text.read_pair(pr2, pr3)[0], text.read_pair(*out)[0]
    for c in range(a.n):
        for k in range(a.count(c)):
            if a.is_ptr[c][k] and a.collections[c][k] < len(a.pool):
                same = a.get_bytes(c, k) == b.get_bytes(c, k)
            elif a.is_ptr[c][k]:
                same = w146.same_array_pos(a, b, c, k)
            else:
                same = a.collections[c][k] == b.collections[c][k]
            if not same:
                fail(f"textes relus : {c}/{k} changé")
    new = [(b.get_bytes(3, FIRST_ID + i), b.get_bytes(8, FIRST_ID + i)) for i in range(len(gids))]
    if new != [(names[g], descs[g] if g < len(descs) else b"") for g in gids]:
        fail("textes relus : noms ou descriptions différents du GC")
    return out, [n for n, _d in new]


# ---- fichiers du disque ------------------------------------------------------------------------
def generate(read, gc_dir, say):
    """{fichier : octets}. read(nom) : contenu actuel du disque."""
    C = w146.converters(EP2)
    gcd = w146.GcDisc(str(gc_dir))
    prs, afs = C["prs"], C["afs"]
    gc_raw = prs.decompress(gcd.read("ItemPMT.prs"))
    gc = C["itempmt"].parse(gc_raw, True)
    check_source(gc)
    check_combis(C, gc_raw)
    check_merges(gc, gc_raw)
    check_mags(gc, gcd.read("PsoV3.dol"))
    out = {}
    old = read(FILES[0])
    pr = [read(f"PSO/TEXTENGLISH.PR{k}") for k in (2, 3)]
    check_gifts(C, gc_raw, gc, old, pr, gcd.read("TextEnglish.pr2"))
    check_weapon_combis(C, gc_raw, gc, old, pr, gcd.read("TextEnglish.pr2"))
    check_combi_names(C, gc_raw, gc, old, pr, gcd.read("TextEnglish.pr2"))
    common = common_codes(C, gc, old, pr, gcd.read("TextEnglish.pr2")) if _load("equilibrage").gc_any() else None
    if common is not None:                                                     # phases 272 et 273 : tables de l'extension
        say(_load("equilibrage271").check(C, gc_raw, gc, loot_code_map(C, gc, old, pr, gcd.read("TextEnglish.pr2"))))
    body = build_pmt(C, old, gc, common, say)
    say(check_pmt(C, old, body, gc, common))
    out[FILES[0]] = prs.compress(body)
    gm, gt = afs.read(gcd.read("ItemModel.afs")), afs.read(gcd.read("ItemTexture.afs"))
    dm, dt = read(FILES[1]), read(FILES[2])
    used = {e.get("gbix") or 0 for f in afs.read(dt).files for d in [prs.decompress(f)] if d[:4] == b"PVMH"
            for e in C["pvr"].read_pvm(d).entries}
    models, textures = [], []
    mag0 = late_at(gc) - len(MAGS)                                            # mouvement : les mags seuls (277, explicite)
    for k, (m, t) in enumerate(archive_list(gc)):
        model = build_model(C, prs.decompress(gm.files[m]), m in THROWN, mag0 <= k < mag0 + len(MAGS), m in SECOND)
        extra = EXTRA.get(m)
        if extra:                                                              # DARK FLOW : l'image de ses colonnes (phase 420)
            g = C["gvr"].read_gvm(gcd.read("effect_nt.gvm"))
            extra = next((e["name"], C["gvm2pvm"].convert_texture(x)[0], extra) for e, x in zip(g.entries, g.textures) if e["gbix"] == extra)
            model = add_texture_name(C, model, extra[0])
        pvm, n = build_texture(C, prs.decompress(gt.files[t]), used, extra)
        place = w146.slot_use(C, model)
        if texlist_count(C, model) != n or place > w146.SLOT_NEW:
            fail(f"modèle GC {m} : {texlist_count(C, model)} textures nommées, {n} fournies, place {place:#x}")
        models.append(prs.compress(model))
        textures.append(prs.compress(pvm))
        for b in (models[-1], textures[-1]):
            if (len(b) + SECTOR - 1) // SECTOR * SECTOR > w146.READ_BUFFER:
                fail(f"modèle GC {m} : {len(b)} octets compressés, tampon {w146.READ_BUFFER:#x}")
        say(f"modèle GC {m} : entrées {w146.DC_MODELS + k:#x} et {w146.DC_TEXTURES + k:#x}, place {place:#x} "
            f"sur {w146.SLOT_NEW:#x}, {n} texture(s), PVM {len(pvm)} octets")
    out[FILES[1]] = afs_extend(C, dm, models, w146.DC_MODELS)
    out[FILES[2]] = afs_extend(C, dt, textures, w146.DC_TEXTURES)
    gids = [r["id"] for r in gc_records(gc)]
    for dcl, gcl in w146.LANGS:
        p = [f"PSO/TEXT{dcl}.PR{k}" for k in (2, 3)]
        (out[p[0]], out[p[1]]), names = build_text(C, read(p[0]), read(p[1]), gcd.read(f"Text{gcl}.pr2"), gids)
        if dcl == "ENGLISH":
            say("noms : " + ", ".join(f"{FIRST_ID + i:#x} {n.decode('latin-1')}" for i, n in enumerate(names)))
    out[FILES[-1]], msg = build_mag_edit(C, read(FILES[-1]), gcd.read("ItemMagEdit.prs"))
    say(msg)
    out.update(build_loot(C, read, gcd, gc, old, pr, say))
    out["PSO/ITEMRT.AFS"] = _load("sections460").repartir(C, out["PSO/ITEMRT.AFS"], out["PSO/ITEMPT.AFS"], body, say)   # phases 460 et 462
    return out


# ---- butin de l'épisode 2 (phase 202) -------------------------------------------------------------------------
def loot_code_map(C, gc, dc_raw, pr, gc_pr2):
    """Code GC -> code DC : objets repris par ces phases, puis même nom en Ver.2 (même code d'abord, sinon un seul code de
    ce nom). None : absent de la Ver.2."""
    P, text = C["itempmt"], C["text"]
    dc = P.parse(C["prs"].decompress(dc_raw), False)
    theirs, mine = P._code_index(gc), P._code_index(dc)
    gnames, ts = text.gc_collections(text.load(gc_pr2, True))[0], text.read_pair(*pr)[0]
    by_name = {}
    norm = lambda b: b.replace(b"\xb0", b"-")                                # VISK-235W (GC), VISK°235W (DC)
    for c, r in mine.items():
        by_name.setdefault(norm(ts.get_bytes(3, r["id"])), []).append(c)
    ported = {(0, c, v): (0, g, k) for c, v, g, k in WEAPONS + SAME_LOOK + LATE_WEAPONS + MONTAGUE + BERILL + ROSE}
    ported.update({(1, 2, v): (1, 2, k) for v, k in SHIELDS + MERGES + RINGS + MODELED})
    ported.update({(1, 3, v): (1, 3, k) for v, k in UNITS})
    ported.update({(3, TOOL_GROUP, v): (3, TOOL_GROUP, k) for v, k in TOOLS + AMPS + TOOLS200 + TOOLS205})
    ported.update({(3, g, v): (3, TOOL_GROUP, k) for g, v, k in GIFTS + KEEPSAKES + [XMAS]})
    ported.update({(3, PHOTON_GROUP, v): (3, PHOTON_GROUP, v) for v in range(PHOTONS)})
    ported.update({(3, TOOL_GROUP, v): (3, TOOL_GROUP, k) for v, k in CELLS + TOOLS211 + TOOLS409 + TOOLS412})
    ported.update({(2, t, 0): (2, t, 0) for t in MAGS})
    ported.update({(3, PARTS_GROUP, v): (3, PARTS_GROUP, k) for v, k in PARTS})

    def code(c):
        c = tuple(c)
        if c in ported:
            return ported[c]
        if c in LOOT_RENAMED and c in mine:
            return c
        if c not in theirs:
            return None
        same = by_name.get(norm(gnames[theirs[c]["id"]]), [])
        if c in same:
            return c
        return same[0] if len(same) == 1 else None
    return code


def rel_root(d, be):
    return C_rel().read_footer(d, be)["root"]


def C_rel():
    from convert import rel
    return rel


def build_item_pt(dc, gcd):
    """ItemPT V2 de l'épisode 2 : la disposition de l'entrée DC de même rang, les tables de l'ItemPTl du GC."""
    out, ra, rb = bytearray(dc), rel_root(dc, False), rel_root(gcd, True)
    od, og = struct.unpack_from("<21I", dc, ra), struct.unpack_from(">21I", gcd, rb)
    ends = sorted({o for i, o in enumerate(od) if i != 18} | {ra})
    for i, n in enumerate(PT_SIZES):
        if n is None:
            continue
        if od[i] + n > min(e for e in ends if e > od[i]):
            fail(f"ItemPT : table {i} de {n} octets trop grande pour sa place DC")
        b = gcd[og[i]:og[i] + n]
        if i in PT_U16:
            b = b"".join(b[j + 1:j + 2] + b[j:j + 1] for j in range(0, n, 2))
        out[od[i]:od[i] + n] = b
    out[ra + 0x48] = gcd[rb + 0x48]                                         # armor_or_shield_type_bias
    return bytes(out)


def build_item_rt(dc, gcd, code, lost):
    """ItemRT V2 de l'épisode 2 : disposition DC, rares du GC (codes DC ; absents de la Ver.2 retirés)."""
    out, ra, rb = bytearray(dc), rel_root(dc, False), rel_root(gcd, True)
    md, nd, ad, bd = struct.unpack_from("<4I", dc, ra)
    mg, ng, ag, bg = struct.unpack_from(">4I", gcd, rb)
    if ng > RT_BOXES or nd != RT_BOXES:
        fail(f"ItemRT : {ng} rares de caisse (GC), {nd} places (DC)")

    def put(dst, src):
        p, c = gcd[src], code(gcd[src + 1:src + 4])
        if p and c is None:
            lost.add(gcd[src + 1:src + 4].hex())
        out[dst:dst + 4] = bytes([p, *c]) if p and c else bytes(4)
    for k in range(RT_MONSTERS):
        put(md + 4 * k, mg + 4 * k)
    for k in range(RT_BOXES):
        if k < ng:
            out[ad + k] = gcd[ag + k]
            put(bd + 4 * k, bg + 4 * k)
        else:
            out[ad + k] = 0xFF
            out[bd + 4 * k:bd + 4 * k + 4] = bytes(4)
    struct.pack_into("<I", out, ra + 4, nd)
    return bytes(out)


def build_loot(C, read, gcd, gc, dc_pmt, pr, say):
    """ITEMPT.AFS et ITEMRT.AFS : les 40 entrées du DC, puis 40 de l'épisode 2 ; même taille de fichier."""
    from convert import gsl
    code = loot_code_map(C, gc, dc_pmt, pr, gcd.read("TextEnglish.pr2"))
    out, lost, lost1 = {}, set(), set()
    eq = _load("equilibrage")
    ep1 = [k for k in range(LOOT_EP2) if eq.gc(k // 10)]                   # phase 258 : entrées Ep1 prises du GC
    for name, gname, build, build1 in (
            ("PSO/ITEMPT.AFS", "itempt.gsl", lambda d, g: build_item_pt(d, g), lambda d, g: build_item_pt(d, g)),
            ("PSO/ITEMRT.AFS", "itemrt.gsl", lambda d, g: build_item_rt(d, g, code, lost),
             lambda d, g: build_item_rt(d, g, code, lost1))):
        raw = read(name)
        arc = C["afs"].read(raw)
        if len(arc.files) != LOOT_EP2:
            fail(f"{name} : {len(arc.files)} entrées")
        g = {e.name: e.data for e in gsl.read(gcd.read(gname))}
        kind = gname[4:6].upper()
        new = [build(arc.files[k], g[f"Item{kind}l{'nhvu'[k // 10]}{k % 10}.rel"]) for k in range(LOOT_EP2)]
        old = [build1(f, g[f"Item{kind}{'nhvu'[k // 10]}{k % 10}.rel"]) if k in ep1 else f for k, f in enumerate(arc.files)]
        arc = C["afs"].AfsArchive(old + new, "auto")
        data = C["afs"].write(arc)
        if len(data) > len(raw):
            fail(f"{name} : {len(data)} octets, {len(raw)} sur le disque")
        out[name] = data + bytes(len(raw) - len(data))
    say(f"butin Ep2 : 40 ItemPT et 40 ItemRT ; rares absents de la Ver.2, retirés : {sorted(lost)}")
    say(f"butin Ep1 (phase 258, équilibrage {eq.RAW}) : {len(ep1)} ItemPT et {len(ep1)} ItemRT du GC"
        + (f" ; rares GC sans équivalent DC, cases vidées : {sorted(lost1)}" if ep1 else " ; tables du disque"))
    return out


def patch_files(base, gc_dir):
    def run(iso, say):
        out = dict(base(iso, say)) if base else {}
        if set(out) & set(FILES):
            fail(f"fichiers d'objets déjà changés par la chaîne : {sorted(set(out) & set(FILES))}")
        out.update(generate(iso.read_file, gc_dir, say))
        return out
    return run


def configure(work, gc=None):
    zone184 = _load("zone184")
    zone184.configure(work, gc)
    zone154 = zone184.zone154
    zone154.INCLUDES.append(EXT / "core.json")
    if gc:
        zone154.PATCH_FILES = patch_files(zone154.PATCH_FILES, gc)


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("build", "selftest", "data"):
        sys.exit(__doc__)
    zone184 = _load("zone184")
    arg = zone184.zone161.arg
    work = arg("--work") or (arg("--gdi") and arg("--gdi").parent / "items176-work")
    if not work:
        sys.exit("--work ou --gdi nécessaire")
    work = pathlib.Path(work).resolve()
    if EP2 in work.parents or zone184.zone154.ROOT in work.parents:
        sys.exit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
    work.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(EP2 / "tools"))
    if sys.argv[1] == "data":
        iso = _load("cdi_iso").CdiIso(os.path.expanduser(str(arg("--cdi"))))
        for n, b in generate(iso.read_file, arg("--gc-files"), print).items():
            (work / n.rsplit("/", 1)[1]).write_bytes(b)
        return 0
    if "--work" not in sys.argv:
        sys.argv += ["--work", str(work)]
    configure(work, arg("--gc-files"))
    return zone184.zone154.main()


if __name__ == "__main__":
    sys.exit(main())
