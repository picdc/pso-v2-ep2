#!/usr/bin/env python3
"""Phase 299 (docs/dc/414-carte-curseur-gc.md) : carte en grand et curseur de verrouillage au style GC.

Appelé par tools/dc/zone249.py (configure, avec --gc-files). Lie ext/carte299 (core.json) et un source de travail
carte299_gc.cpp, écrit à la construction depuis le disque GC (rien du disque dans le dépôt) :
- titres de la carte en grand : collection 9 des fichiers de textes GC (Text<Langue>.pr2), par la table 8043E650 du DOL,
  cinq langues, 36 zones GC ; variante DC de la zone 0x12 -> zone GC : zone154.LIGHT_ZONES (même zone que la lumière) ;
- aide du zoom : textes 0x11B et 0x11C de la collection 10, coupés en deux lignes chacun ;
- curseur de verrouillage : modèle obj_f_blackcarsol.nj de bm_ply_lock_on_cursor.bml (liseré noir dessiné derrière le
  modèle principal), converti en Ninja chunk DC sans texture (sa texture GC est blanche et opaque). Le modèle principal
  du GC (obj_f_maincarsol.nj) est vérifié identique au modèle DC 8C2EE3B4 ; le modèle « zako » n'est jamais dessiné
  sur GC (aucun pointeur ne le garde) : il n'est pas porté.

  python3 -I tools/dc/carte299.py --gc-files DIR      # affiche les textes lus
"""
import argparse
import json
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]
EXT = EP2 / "ext" / "carte299"
CORE = EXT / "core.json"
LANGS = ("Japanese", "English", "German", "French", "Spanish")     # ordre de `language` (8C477C88) et du GC
ZONES = 36
AREA_NAMES = 0x8043E650                                  # GC : indice du nom par zone, collection 9
TITLES, HELP = 9, 10
HELP_IDS = (0x11B, 0x11C)
GEN = "carte299_gc.cpp"
BML = "bm_ply_lock_on_cursor.bml"
MAIN, BLACK = "obj_f_maincarsol.nj", "obj_f_blackcarsol.nj"
EXE = EP2 / "decomp" / "build" / "relink" / "dp_address.relink.bin"
LOAD = 0x8C010000
DC_PLIST, DC_VLIST = 0x8C2EE328, 0x8C2EE348            # modèle DC du curseur (target_marker_model 8C2EE3B4)


def dol_read(dol, addr, n):
    off, adr, size = (struct.unpack_from(">18I", dol, o) for o in (0, 0x48, 0x90))
    for o, a, z in zip(off, adr, size):
        if a <= addr and addr + n <= a + z:
            return dol[o + addr - a:o + addr - a + n]
    raise SystemExit(f"{addr:08X} hors des sections du DOL")


def gc_texts(gc):
    """{langue: (titres[36], aide[4])} en octets, lus sur le disque GC."""
    _tools()
    from convert import text, prs
    gc = pathlib.Path(gc)
    index = struct.unpack(f">{ZONES}I", dol_read((gc / "PsoV3.dol").read_bytes(), AREA_NAMES, 4 * ZONES))
    out = {}
    for lang in LANGS:
        size, _seed, body = text.unpack_file((gc / f"Text{lang}.pr2").read_bytes(), True)
        cols = text.gc_collections(prs.decompress(body, size))
        titles = [cols[TITLES][i] for i in index]
        help_ = [line for k in HELP_IDS for line in cols[HELP][k].split(b"\n")]
        if None in titles or len(help_) != 4 or not all(help_):
            raise SystemExit(f"Text{lang}.pr2 : titres ou aide inattendus")
        out[lang] = (titles, help_)
    return out


def _tools():
    if str(EP2 / "tools") not in sys.path:
        sys.path.insert(0, str(EP2 / "tools"))


def _njcm(nj_le):
    from convert import nj
    for tag, p, size in nj.iff_chunks(nj_le)[0]:
        if tag == "NJCM":
            return nj_le[p:p + size]
    raise SystemExit("modèle sans NJCM")


def _vlist(b, at):
    o = at
    while True:
        h = struct.unpack_from("<I", b, o)[0]
        if h & 0xFF == 0xFF:
            return b[at:o + 4]
        o += 4 + 4 * (h >> 16)


def _plist(b, at, notex):
    """Liste de polygones ; notex : sans chunk de texture (8, 9) et bandes à UV (65, 66) ramenées à des bandes simples."""
    out, o = bytearray(), at
    while True:
        h = struct.unpack_from("<H", b, o)[0]
        t = h & 0xFF
        if t == 0xFF:
            out += b[o:o + 2]
            break
        if t == 0:                                # bourrage : remis à la fin par align_list
            o += 2
            continue
        if t in (8, 9):
            if not notex:
                out += b[o:o + 4]
            o += 4
            continue
        n = struct.unpack_from("<H", b, o + 2)[0]
        if notex and t in (65, 66):
            hdr = struct.unpack_from("<H", b, o + 4)[0]
            if hdr >> 14:
                raise SystemExit("bande avec données utilisateur")
            words, q = [hdr], o + 6
            for _ in range(hdr & 0x3FFF):
                length = struct.unpack_from("<h", b, q)[0]
                words.append(length & 0xFFFF)
                q += 2
                for _ in range(abs(length)):
                    words.append(struct.unpack_from("<H", b, q)[0])
                    q += 6                        # indice, u, v
            if len(words) % 2:
                words.append(0)                   # chunk de taille multiple de 4, comme les .nj du DC
            out += struct.pack("<BBH", 64, h >> 8, len(words)) + struct.pack(f"<{len(words)}H", *words)
        elif 16 <= t <= 31 or 64 <= t <= 72:
            out += b[o:o + 4 + 2 * n]
        else:
            raise SystemExit(f"chunk de polygones {t} inattendu")
        o += 4 + 2 * n
    from convert import gj2nj
    out = gj2nj.align_list(out)
    return out + bytes(-len(out) % 4)


def gc_models(gc):
    """{nom: (objet 13 mots, centre et rayon, vlist, plist)} des modèles principal et noir, en Ninja chunk DC."""
    _tools()
    from convert import bml, nj
    arc = bml.read((pathlib.Path(gc) / BML).read_bytes())
    ents = {e.name: e for e in arc.entries}
    out = {}
    for name, notex in ((MAIN, False), (BLACK, True)):
        if name not in ents:
            raise SystemExit(f"{BML} : {name} absent ({sorted(ents)})")
        b = _njcm(nj.convert(ents[name].payload(), True)[0])
        obj = struct.unpack_from("<13I", b, 0)
        if obj[0] != 0x17 or obj[11] or obj[12]:
            raise SystemExit(f"{name} : objet inattendu")
        vl, pl = struct.unpack_from("<II", b, obj[1])
        out[name] = (obj, struct.unpack_from("<4f", b, obj[1] + 8), _vlist(b, vl), _plist(b, pl, notex))
    return out


def check_main(models, exe=EXE):
    """Le modèle principal du GC est celui du DC : listes identiques, octet pour octet."""
    e = pathlib.Path(exe).read_bytes()
    _o, _c, vl, pl = models[MAIN]
    dc_vl, dc_pl = e[DC_VLIST - LOAD:DC_VLIST - LOAD + len(vl)], e[DC_PLIST - LOAD:DC_PLIST - LOAD + len(pl)]
    if (vl, pl) != (dc_vl, dc_pl):
        raise SystemExit("obj_f_maincarsol.nj différent du modèle DC 8C2EE3B4 : revoir la phase 299")


def model_source(models):
    obj, (cx, cy, cz, r), vl, pl = models[BLACK]
    w = lambda b: ", ".join(f"0x{x:08X}" for x in struct.unpack(f"<{len(b) // 4}I", b))   # noqa: E731
    f = lambda v: repr(float(v)) + "f"                                                     # noqa: E731
    pos, ang, scl = struct.unpack_from("<3f", struct.pack("<13I", *obj), 8), obj[5:8], \
        struct.unpack_from("<3f", struct.pack("<13I", *obj), 32)
    return ("struct Cnk299Model { const unsigned long *vlist, *plist; float c[3], r; };\n"
            "struct Cnk299Object { unsigned long flags; const Cnk299Model *model; float pos[3]; long ang[3]; "
            "float scl[3]; void *child, *sibling; };\n"
            f"static const unsigned long black_vlist[{len(vl) // 4}] = {{ {w(vl)} }};\n"
            f"static const unsigned long black_plist[{len(pl) // 4}] = {{ {w(pl)} }};\n"
            f"static const Cnk299Model black_model = {{ black_vlist, black_plist, {{ {f(cx)}, {f(cy)}, {f(cz)} }}, {f(r)} }};\n"
            'extern "C" const Cnk299Object ext299_black_object = '
            f"{{ 0x{obj[0]:X}, &black_model, {{ {', '.join(map(f, pos))} }}, {{ {', '.join(str(struct.unpack('<i', struct.pack('<I', a))[0]) for a in ang)} }}, "
            f"{{ {', '.join(map(f, scl))} }}, 0, 0 }};\n"), 0x34 + 0x18 + len(vl) + len(pl)


def c_string(b):
    """Littéral C : ASCII imprimable tel quel, le reste en octal (pas de suite hexadécimale ambiguë)."""
    return '"' + "".join(chr(c) if 32 <= c < 127 and c not in (34, 92, 63) else f"\\{c:03o}" for c in b) + '"'


def source(texts, variant_zones):
    """carte299_gc.cpp : un réservoir de chaînes (sans doublons) et des index u16."""
    pool, at = bytearray(), {}

    def put(b):
        if b not in at:
            at[b] = len(pool)
            pool.extend(b + b"\0")
        return at[b]

    titles = [[put(t) for t in texts[lang][0]] for lang in LANGS]
    help_ = [[put(h) for h in texts[lang][1]] for lang in LANGS]
    if len(pool) >= 0x10000 or any(not 0 <= z < ZONES for z in variant_zones):
        raise SystemExit("carte299 : textes ou zones hors bornes")
    chunks = [c_string(b)[:-1] + '\\000"' for b in sorted(at, key=at.get)]   # \0 explicite après chaque chaîne
    rows = lambda t: ",\n".join("    { " + ", ".join(str(v) for v in r) + " }" for r in t)   # noqa: E731
    return ("// Généré par tools/dc/carte299.py depuis le disque GC. Ne pas versionner.\n"
            "// @flags -O4\n"
            'extern "C" {\n'
            "extern const char ext299_text[] =\n" + "\n".join("    " + c for c in chunks) + ";\n"
            f"extern const unsigned short ext299_title_at[5][{ZONES}] = {{\n{rows(titles)}\n}};\n"
            f"extern const unsigned short ext299_help_at[5][4] = {{\n{rows(help_)}\n}};\n"
            f"extern const unsigned char ext299_variant_zone[{len(variant_zones)}] = "
            f"{{ {', '.join(hex(z) for z in variant_zones)} }};\n"
            f"extern const long ext299_variants = {len(variant_zones)};\n"
            "}\n"), len(pool)


def manifest(work, gc, variant_zones, say=print):
    work = pathlib.Path(work)
    src, n = source(gc_texts(gc), list(variant_zones))
    models = gc_models(gc)
    check_main(models)
    msrc, mn = model_source(models)
    (work / GEN).write_text(src + msrc, encoding="utf-8")
    man = json.loads(CORE.read_text(encoding="utf-8"))
    man["name"] = "carte299-gen"
    man["sources"] = [str((EXT / s).resolve()) for s in man["sources"]] + [str(work / GEN)]
    p = work / "carte299.json"
    p.write_text(json.dumps(man, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    say(f"phase 299 : titres GC de {ZONES} zones et aide du zoom, 5 langues ({n} octets de textes), "
        f"{len(variant_zones)} variantes de la zone 0x12 ; liseré noir du curseur GC ({mn} octets)")
    return p


def configure(work, gc, zone154):
    p = manifest(work, gc, zone154.LIGHT_ZONES)
    if p not in zone154.INCLUDES:
        zone154.INCLUDES.append(p)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--gc-files", required=True)
    a = ap.parse_args()
    for lang, (titles, help_) in gc_texts(a.gc_files).items():
        print(lang, [h.decode("latin-1") for h in help_])
        for z, t in enumerate(titles):
            print(f"  {z:#04x} {t.decode('latin-1' if lang != 'Japanese' else 'shift_jis', 'replace')}")
