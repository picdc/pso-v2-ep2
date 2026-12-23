#!/usr/bin/env python3
"""Recopie d'un personnage GC (Ep1&2, Dolphin) vers la Ver.2 DC (Flycast) — phase 220, docs/dc/342-banc-gc-dc.md.

La fiche est la partie 1 du fichier de personnage, telle qu'elle est en mémoire :
  GC : pointeur en 805D21A0 (hors ligne ; lu par 8020293C), gros-boutiste ;
  DC : pointeur en 8C4EC4E0 `char_file_part1`, petit-boutiste.
Même disposition des deux côtés (relue dans 802C3708 / 8C027FF0 `player_save_to_char_data`), 0x41C octets :
  +0x000 nombre d'objets, matériaux PV, matériaux PT, langue
  +0x004 30 objets de 0x1C : présent, 3 octets, drapeaux (u32), données (12 o), id (u32), données 2 (4 o)
  +0x34C stats : ATP MST EVP HP DFP ATA LCK ESP (u16), deux flottants, niveau, EXP, méseta (u32)
  +0x370 apparence (0x50) : nom (16 o), couleur du nom (u32 +0x18), section ID +0x30, classe +0x31, drapeaux de
         classe (u32 +0x34), costume, peau, visage, tête, cheveux, rouge, vert, bleu (u16 +0x38), proportions (2 flottants)
  +0x3C0 palettes d'actions (0x48) : pas recopiées (dispositions différentes, voir doc)
  +0x408 niveaux des techniques (19 octets, 0xFF = non apprise)

Les octets des objets (données 1 et 2) sont dans le même ordre sur GC et sur DC, sauf la fin d'un mag (`mag_dc`, phase 377). Les codes
passent par les tables du projet (tools/dc/items176.py) ; un objet GC absent de la Ver.2 et non porté est retiré.
Ne sont pas recopiés : creation_timestamp, signature, save_count (hors de cette partie), la langue, la couleur du nom et sa
somme, les octets de validation et de version, les palettes. Les drapeaux d'un objet non équipé sont mis à 0 (GC : 0x50 sur
les outils, DC : 0).

  python3 -I tools/fiche_gc_dc.py montrer FICHE.bin --gc|--dc
  python3 -I tools/fiche_gc_dc.py convertir GC.bin DC.bin SORTIE.bin [--classes-gc]
      DC.bin : fiche DC de départ, gardée hors champs ; --classes-gc : image qui a les classes 9 à 11 (phase 372)
"""
import pathlib
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
TAILLE = 0x41C
PTR_GC, PTR_DC = 0x805D21A0, 0x8C4EC4E0
OBJETS, NB_OBJETS, OBJET = 0x004, 30, 0x1C
STATS, APPARENCE, PALETTES, TECHNIQUES = 0x34C, 0x370, 0x3C0, 0x408
NB_TECHNIQUES = 19
EQUIPE = 0x08                                        # drapeau « équipé » (0x4C sur les deux consoles) ; sinon 0 sur DC
CLASSES = ["HUmar", "HUnewearl", "HUcast", "RAmar", "RAcast", "RAcaseal", "FOmarl", "FOnewm", "FOnewearl",
           "HUcaseal", "FOmar", "RAmarl"]
SECTIONS = ["Viridia", "Greennill", "Skyly", "Bluefull", "Purplenum", "Pinkal", "Redria", "Oran", "Yellowboze", "Whitill"]
DC_CLASSES = 9                                       # la Ver.2 n'a pas HUcaseal, FOmar, RAmarl (classes 9 à 11 du GC)

# (décalage, format struct sans boutisme) : champs recopiés en changeant de boutisme
CHAMPS = ([(STATS + 2 * i, "H") for i in range(8)] + [(STATS + 0x10, "f"), (STATS + 0x14, "f")]
          + [(STATS + 0x18, "I"), (STATS + 0x1C, "I"), (STATS + 0x20, "I")]
          + [(APPARENCE + 0x34, "I")] + [(APPARENCE + 0x38 + 2 * i, "H") for i in range(8)]
          + [(APPARENCE + 0x48, "f"), (APPARENCE + 0x4C, "f")])
OCTETS = [(1, 2), (APPARENCE, 16), (APPARENCE + 0x1C, 1), (APPARENCE + 0x30, 2), (TECHNIQUES, NB_TECHNIQUES)]
NOMS_STATS = ["atp", "mst", "evp", "hp", "dfp", "ata", "lck", "esp"]


class Refus(Exception):
    pass


def lire(b, gc):
    """Fiche -> dict lisible."""
    if len(b) < TAILLE:
        raise Refus(f"fiche de {len(b)} octets, {TAILLE} attendus")
    e = ">" if gc else "<"
    s = struct.unpack_from(e + "8H2f3I", b, STATS)
    a = APPARENCE
    return dict(
        nom=b[a:a + 16].split(b"\0")[0].decode("latin-1"),
        classe=b[a + 0x31], section=b[a + 0x30], drapeaux_classe=struct.unpack_from(e + "I", b, a + 0x34)[0],
        apparence=struct.unpack_from(e + "8H2f", b, a + 0x38),
        stats=dict(zip(NOMS_STATS, s[:8])), niveau=s[10] + 1, exp=s[11], meseta=s[12],
        materiaux=(b[1], b[2]),
        objets=[objet(b, i, gc) for i in range(min(b[0], NB_OBJETS))],
        techniques=list(b[TECHNIQUES:TECHNIQUES + NB_TECHNIQUES]))


def objet(b, i, gc):
    o = OBJETS + i * OBJET
    e = ">" if gc else "<"
    return dict(present=b[o], drapeaux=struct.unpack_from(e + "I", b, o + 4)[0], donnees=b[o + 8:o + 0x14],
                id=struct.unpack_from(e + "I", b, o + 0x14)[0], donnees2=b[o + 0x18:o + 0x1C])


def code(d):
    """Code d'objet (catégorie, groupe, variante) ; mag : (2, type, 0)."""
    return (d[0], d[1], 0) if d[0] == 2 else (d[0], d[1], d[2])


def mag_dc(d, d2):
    """Mag GC -> mag DC (données 1, données 2), phase 377, docs/dc/477-mag-fiche-gc.md.

    GC : données 2 = synchro, QI, photon blasts, couleur (un octet chacun).
    DC (lu par 8C1C924C, écrit par 8C1C92F8) : données 2 = QI (u16), synchro (15 bits), 1er bit des photon blasts ; les deux autres
    bits en haut de DEF et de POW ; la couleur dans le bit bas de DEF, POW, DEX et MIND."""
    synchro, qi, pb, couleur = d2
    couleur = min(couleur, 15)                          # au-delà de 9, le DC prend la couleur du costume (8C07F400)
    s = [x & m for x, m in zip(struct.unpack_from("<4H", d, 4), (0x7FFE, 0x7FFE, 0xFFFE, 0xFFFE))]
    s = [x | couleur >> i & 1 for i, x in enumerate(s)]
    s[0] |= (pb & 2) << 14
    s[1] |= (pb & 4) << 13
    return bytes(d[:4]) + struct.pack("<4H", *s), struct.pack("<I", (pb & 1) << 31 | synchro << 16 | qi)


def table_codes():
    """{code GC : code DC} des objets portés (items176), et l'ensemble des codes GC absents de la Ver.2 (doc 17)."""
    sys.path.insert(0, str(ICI / "dc"))
    import items176 as t
    port = {(0, c, v): (0, g, k) for c, v, g, k in t.WEAPONS + t.SAME_LOOK + t.LATE_WEAPONS + t.MONTAGUE + t.BERILL + t.ROSE}
    port.update({(1, 2, v): (1, 2, k) for v, k in t.SHIELDS + t.MERGES + t.RINGS + t.MODELED})
    port.update({(1, 3, v): (1, 3, k) for v, k in t.UNITS})
    port.update({(3, t.TOOL_GROUP, v): (3, t.TOOL_GROUP, k) for v, k in t.TOOLS + t.AMPS + t.TOOLS200 + t.TOOLS205
                 + t.CELLS + t.TOOLS211 + t.TOOLS409 + t.TOOLS412})
    port.update({(3, g, v): (3, t.TOOL_GROUP, k) for g, v, k in t.GIFTS + t.KEEPSAKES + [t.XMAS]})
    port.update({(3, t.PHOTON_GROUP, v): (3, t.PHOTON_GROUP, v) for v in range(t.PHOTONS)})                # phase 415
    port.update({(2, m, 0): (2, m, 0) for m in t.MAGS})
    port.update({(3, t.PARTS_GROUP, v): (3, t.PARTS_GROUP, k) for v, k in t.PARTS})
    absents = set()
    for ligne in (ICI.parent / "analysis/objets-absents.tsv").read_text().splitlines()[1:]:
        c = bytes.fromhex(ligne.split("\t")[0])
        absents.add(code(c + bytes(3 - len(c))))
    return port, absents


def code_dc(c, tables=None):
    """Code GC -> code DC ; None si l'objet n'existe pas en Ver.2 (ni d'origine, ni porté)."""
    port, absents = tables or table_codes()
    if c in port:
        return port[c]
    if c in absents:
        return None
    return c


def convertir(gc, dc, tables=None, classes_gc=False):
    """Fiche GC (gros-boutiste) + fiche DC de départ -> (fiche DC, rapport). Refus si la classe n'existe pas dans l'image."""
    if len(gc) < TAILLE or len(dc) < TAILLE:
        raise Refus("fiche trop courte")
    tables = tables or table_codes()
    out = bytearray(dc[:TAILLE])
    classe = gc[APPARENCE + 0x31]
    if classe >= (len(CLASSES) if classes_gc else DC_CLASSES):
        raise Refus(f"classe {CLASSES[classe] if classe < len(CLASSES) else classe} absente de la Ver.2")
    for o, n in OCTETS:
        out[o:o + n] = gc[o:o + n]
    for o, f in CHAMPS:
        struct.pack_into("<" + f, out, o, *struct.unpack_from(">" + f, gc, o))
    rapport = {"retires": [], "changes": []}
    out[OBJETS:OBJETS + NB_OBJETS * OBJET] = bytes(NB_OBJETS * OBJET)
    n = 0
    for i in range(min(gc[0], NB_OBJETS)):
        o = OBJETS + i * OBJET
        x = objet(gc, i, True)
        c = code(x["donnees"])
        c2 = code_dc(c, tables)
        if c2 is None:
            rapport["retires"].append(x["donnees"].hex())
            continue
        d = bytearray(x["donnees"])
        if c2 != c:
            d[0:3] = bytes(c2) if c2[0] != 2 else bytes(c2[:2]) + d[2:3]
            rapport["changes"].append((x["donnees"].hex(), bytes(d).hex()))
        d2 = x["donnees2"]
        if d[0] == 2:
            d, d2 = mag_dc(d, d2)
        p = OBJETS + n * OBJET
        out[p:p + 4] = gc[o:o + 4]
        struct.pack_into("<I", out, p + 4, x["drapeaux"] if x["drapeaux"] & EQUIPE else 0)   # GC : 0x50 sur les outils
        out[p + 8:p + 0x14] = d
        struct.pack_into("<I", out, p + 0x14, 0x00010000 + n)       # ids du joueur 0, comme le DC les range
        out[p + 0x18:p + 0x1C] = d2
        n += 1
    out[0] = n
    return bytes(out), rapport


def montrer(f):
    print(f"{f['nom']!r} {CLASSES[f['classe']] if f['classe'] < len(CLASSES) else f['classe']} "
          f"{SECTIONS[f['section']] if f['section'] < 10 else f['section']} niveau {f['niveau']} EXP {f['exp']} méseta {f['meseta']}")
    print("stats", f["stats"], "matériaux", f["materiaux"])
    print("apparence", f["apparence"], "drapeaux de classe", hex(f["drapeaux_classe"]))
    for x in f["objets"]:
        print(f"  {x['present']} {x['drapeaux']:08X} {x['donnees'].hex()} {x['id']:08X} {x['donnees2'].hex()}")
    print("techniques", " ".join("--" if t == 0xFF else str(t + 1) for t in f["techniques"]))


def main(a):
    if len(a) >= 3 and a[0] == "montrer":
        montrer(lire(pathlib.Path(a[1]).read_bytes(), a[2] == "--gc"))
    elif a[:1] == ["convertir"] and (len(a) == 4 or a[4:] == ["--classes-gc"]):
        out, r = convertir(pathlib.Path(a[1]).read_bytes(), pathlib.Path(a[2]).read_bytes(), classes_gc=len(a) == 5)
        pathlib.Path(a[3]).write_bytes(out)
        print("retirés :", r["retires"] or "aucun", "; changés :", r["changes"] or "aucun")
    else:
        sys.exit(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
