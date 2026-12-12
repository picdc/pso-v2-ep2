#!/usr/bin/env python3
"""A first PSO Ep1&2 GameCube weapon in the Dreamcast game (phase 146, docs/dc/251-arme-gc-1.md).

The weapon is DARK BRIDGE (GC weapon class 0x9F, kind 11 = rod, model ItemModel.afs #189, one of
the 7 Ninja chunk models of the GC item archive; the 6 others are WOK OF AKIKO'S SHOP and RABBIT
WAND, already on the DC, and 4 mag bodies). Everything is generated at build time from the two
discs; nothing from either disc is kept in the repository.

DC side (measured in the code, see docs/251):
  - a weapon's model is chosen by its group only (8C0759A8 TItemWeapon::activate: model and
    texture n - 1 of ItemModel.afs / ItemTexture.afs). DARK BRIDGE becomes variant 7 of group 0x0B
    (Rod, class TItemWpnRod, plain TItemWeapon) and the extension (ext/weapon146) gives that
    variant model 0xE4 and texture 0xEB, the entries appended to the two archives;
  - ItemPMT: the 7 rods are copied to the end of the weapon pool with DARK BRIDGE after them
    (group 0x0B: 8 entries); new id 0x254 (name collection 3, description collection 8); stars
    (table extended to id 0x254, bound word patched); stat boost (4, 0, 50, 0) appended at
    index 64; every DC item keeps its bytes;
  - texts (5 languages): name and description from the matching GC text file; collection 8 is
    extended from 0x215 to 0x255 entries, the 63 new ones pointing to the strings that were read
    there before (collection 9 follows collection 8 in the file);
  - ItemModel.afs / ItemTexture.afs keep their size: the index zone (0x80000) shrinks by the
    sectors of the new entry, all entries move down, the new one is appended (ADXF reads the
    first offset and the sizes from the index);
  - the extension (tools/dc/extension.py ext/weapon146/ext.json) carries the code changes: model and
    texture of the variant, no photon node, DARK BRIDGE in the weapon shop list, and five words
    (star bound, AFS file counts, model slot size and buffer).

Usage:
  python3 -I tools/dc/weapon146.py build --cdi IN.cdi --gc GC.iso|GCFILES/ (--out OUT.cdi | --gdi DIR | both)
        [--exe relink.bin] [--ep2 ../pso-v2-ep2] [--work DIR] [--mst-req N]
  python3 -I tools/dc/weapon146.py check --cdi OUT.cdi|DIR/disc.gdi --base IN.cdi --gc ... [--work DIR]

--gdi DIR (phase 149, docs/254): a GD-ROM image DIR/disc.gdi (tools/dc/gdi_build.py) from the input CDI with
the same files, read back; `check` reads a GDI too (the GD-ROM words of tools/dc/gdi_build.py are expected).

--gc: the GC disc image (GCM, read through its FST) or its extracted files/ directory.
--ep2: the pso-v2-ep2 repository (converters of tools/convert, phase 141).
--mst-req N: test variant, MST requirement N instead of the GC value (900).
"""
import argparse
import hashlib
import importlib.util
import json
import os
import pathlib
import struct
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent          # pso-v2-ep2/tools/dc
EP2 = HERE.parents[1]                                     # pso-v2-ep2
ROOT = (EP2 / "decomp").resolve()                         # pso-v2-decomp (lien decomp/)
SECTOR = 2048

# GC source
GC_CLASS = 0x9F                 # DARK BRIDGE
GC_MODEL = 189                  # ItemModel.afs / ItemTexture.afs index (PMT 'model'/'texture')
GC_V3_FIRST_ID = 0x94
# DC target (the extension manifest uses the same constants)
DC_GROUP = 0x0B                 # Rod
DC_VARIANT = 7                  # = number of rods on the DC
NEW_ID = 0x254                  # = number of names of collection 3 on the DC
DC_MODELS = 0xE4                # ItemModel.afs entries -> new model n - 1 = 0xE4 (n = 0xE5)
DC_TEXTURES = 0xEB              # ItemTexture.afs entries -> new texture 0xEB
STAR_FIRST, STAR_LAST_DC = 0x4E, 0x214
DESC_COUNT_DC = 0x215
PMT_BUFFER = 0x6800             # 8C1583D4 item_pmt_load
SLOT_OLD, SLOT_NEW = 0x1C00, 0x2000
READ_BUFFER = 0x3000            # 8C193CA0 item_texture_buffer_alloc
LANGS = [("JAPANESE", "Japanese"), ("ENGLISH", "English"), ("GERMAN", "German"),
         ("FRENCH", "French"), ("SPANISH", "Spanish")]
MANIFEST = EP2 / "ext" / "weapon146" / "ext.json"


def fail(msg):
    raise SystemExit("weapon146: " + msg)


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def converters(ep2):
    cands = [pathlib.Path(ep2)] if ep2 else [EP2, ROOT.parent / "pso-v2-ep2", ROOT.parent.parent / "pso-v2-ep2"]
    for c in cands:
        if (c / "tools" / "convert" / "itempmt.py").exists():
            sys.path.insert(0, str(c / "tools"))
            import convert  # noqa
            from convert import afs, prs, itempmt, text, nj, gvr, pvr, gvm2pvm, png
            return dict(afs=afs, prs=prs, itempmt=itempmt, text=text, nj=nj, gvr=gvr, pvr=pvr,
                        gvm2pvm=gvm2pvm, png=png)
    fail("convertisseurs de pso-v2-ep2 introuvables (--ep2)")


def sha1b(b):
    return hashlib.sha1(b).hexdigest()


class GcDisc:
    """Root files of the GC disc: a GCM image (FST) or an extracted directory."""

    def __init__(self, path):
        self.path = os.path.expanduser(path)
        self.files = {}
        if os.path.isdir(self.path):
            for n in os.listdir(self.path):
                self.files[n.upper()] = os.path.join(self.path, n)
            self.img = None
            return
        self.img = open(self.path, "rb")
        h = self._rd(0, 0x440)
        fst_off, fst_len = struct.unpack_from(">II", h, 0x424)
        fst = self._rd(fst_off, fst_len)
        n = struct.unpack_from(">I", fst, 8)[0]
        strtab = n * 12
        i = 1
        while i < n:                                   # root level only
            w0, a, b = struct.unpack_from(">III", fst, i * 12)
            o = strtab + (w0 & 0xFFFFFF)
            name = fst[o:fst.index(0, o)].decode("shift_jis")
            if w0 >> 24:
                i = b
            else:
                self.files[name.upper()] = (a, b)
                i += 1

    def _rd(self, off, n):
        self.img.seek(off)
        return self.img.read(n)

    def read(self, name):
        e = self.files.get(name.upper())
        if e is None:
            fail(f"GC : {name} absent")
        if self.img is None:
            return open(e, "rb").read()
        return self._rd(*e)


# ---------------------------------------------------------------------------------------------
def build_pmt(C, dc_raw, gc_raw, mst_req=None):
    itempmt, prs = C["itempmt"], C["prs"]
    dc = itempmt.parse(prs.decompress(dc_raw), False)
    gc = itempmt.parse(prs.decompress(gc_raw), True)
    c, s = gc.refs["weapon"][GC_CLASS]
    g = gc.pools["weapon"][s]
    if c != 1 or g["model"] != GC_MODEL or g["texture"] != GC_MODEL:
        fail(f"GC : classe 0x{GC_CLASS:X} inattendue ({c} objets, modèle {g['model']})")
    gkind = itempmt.blob_elements(gc, "weapon_kind")[GC_CLASS][0]
    dkind = itempmt.blob_elements(dc, "weapon_kind")[DC_GROUP][0]
    if gkind != dkind:
        fail(f"genre GC {gkind} != genre DC du groupe 0x{DC_GROUP:X} ({dkind})")
    n, start = dc.refs["weapon"][DC_GROUP]
    if n != DC_VARIANT:
        fail(f"groupe 0x{DC_GROUP:X} : {n} objets sur le DC (attendu {DC_VARIANT})")
    used = {r["id"] for t in itempmt.ITEM_TABLES for r in dc.pools[t]}
    if NEW_ID in used or max(used) != NEW_ID - 1:
        fail(f"id 0x{NEW_ID:X} : déjà pris ou ids DC inattendus (max 0x{max(used):X})")
    # stat boost: GC entry appended to the DC table
    gsb = itempmt.blob_elements(gc, "stat_boost")[g["stat_boost"]]
    sb_raw = dc.blobs["stat_boost"]
    nsb = len(sb_raw) // 6
    if any(sb_raw[nsb * 6:]):
        fail("table des bonus de stats : fin non nulle")
    sb_index = nsb
    new = {"id": NEW_ID}
    for f, _ in itempmt.KINDS["weapon"][0]:
        new[f] = g.get(f, 0)
    new["stat_boost"] = sb_index if g["stat_boost"] else 0
    for f in ("v2_a9_0", "v2_a9_1", "v2_a9_2"):
        new[f] = 0
    if mst_req is not None:
        new["mst_req"] = mst_req
    pool = dc.pools["weapon"]
    rods = [dict(pool[start + k]) for k in range(n)]
    if any(r[f] for r in rods for f in ("v2_a9_0", "v2_a9_1", "v2_a9_2")):
        fail("champs v2_a9 non nuls dans les cannes du DC")
    nstart = len(pool)
    pool.extend(rods + [new])
    dc.refs["weapon"][DC_GROUP] = (n + 1, nstart)
    dc.blobs["stat_boost"] = sb_raw[:nsb * 6] + struct.pack("<BBHH", *gsb)
    dc.blobs["stat_boost"] += bytes(-len(dc.blobs["stat_boost"]) % 4)
    stars = bytearray(dc.blobs["star_value"])
    if len(stars) != STAR_LAST_DC - STAR_FIRST + 2:
        fail(f"table des étoiles : {len(stars)} octets")
    gstar = gc.blobs["star_value"][g["id"] - GC_V3_FIRST_ID]
    stars += bytes(NEW_ID - STAR_FIRST + 1 - len(stars))
    stars[NEW_ID - STAR_FIRST] = gstar
    stars += bytes(-len(stars) % 4)
    dc.blobs["star_value"] = bytes(stars)
    body = itempmt.build_v2(dc)
    info = dict(gc_record=g, record=new, stars=gstar, stat_boost=(sb_index, gsb), size=len(body),
                tech_boost=g.get("tech_boost"), gc_kind=gkind)
    return body, info


def check_pmt(C, old_raw, new_body):
    """All DC items identical (by code), the new one present; returns lines."""
    itempmt, prs = C["itempmt"], C["prs"]
    a = itempmt.parse(prs.decompress(old_raw), False)
    b = itempmt.parse(new_body, False)
    ca, cb = itempmt._code_index(a), itempmt._code_index(b)
    same = sum(1 for k in ca if cb.get(k) == ca[k])
    extra = sorted(set(cb) - set(ca))
    out = [f"ItemPMT relu : {len(new_body)} octets décompressés (tampon 0x{PMT_BUFFER:X} : "
           f"{'tient' if len(new_body) <= PMT_BUFFER else 'NE TIENT PAS'}) ; {same}/{len(ca)} objets DC identiques ; "
           f"nouveaux : {[(hex(t), hex(g), v) for t, g, v in extra]}"]
    ok = same == len(ca) and extra == [(0, DC_GROUP, DC_VARIANT)] and len(new_body) <= PMT_BUFFER
    for name in a.blobs:
        x, y = a.blobs[name], b.blobs[name]
        if x != y and not (name in ("star_value", "stat_boost") and y.startswith(x)):
            ok = False
            out.append(f"  table {name} changée")
    sv = b.blobs["star_value"]
    ok &= sv[:len(a.blobs["star_value"])] == a.blobs["star_value"] and not any(
        sv[len(a.blobs["star_value"]):NEW_ID - STAR_FIRST])
    ok &= a.mag_feed == b.mag_feed
    r = cb[(0, DC_GROUP, DC_VARIANT)]
    sb = itempmt.blob_elements(b, "stat_boost")[r["stat_boost"]]
    out.append(f"  arme : {r} ; étoiles {sv[NEW_ID - STAR_FIRST]} ; bonus {r['stat_boost']} = {sb}")
    return ok, out, r


# ---------------------------------------------------------------------------------------------
def build_model(C, gc_afs):
    afs, prs, nj = C["afs"], C["prs"], C["nj"]
    arc = afs.read(gc_afs)
    raw = prs.decompress(arc.files[GC_MODEL])
    conv, rep = nj.convert(raw, True)
    chunks, _ = nj.iff_chunks(conv)
    keep = []
    for k, (tag, p, sz) in enumerate(chunks):
        if tag == "NMDM" or (tag == "POF0" and k > 0 and chunks[k - 1][0] == "NMDM"):
            continue
        keep.append(conv[p - 8:p + sz])
    model = b"".join(keep)
    tags = [t for t, _p, _s in nj.iff_chunks(model)[0]]
    if tags != ["NJTL", "POF0", "NJCM", "POF0"]:
        fail(f"modèle : blocs {tags}")
    st = rep.get("NJCM", {})
    if st.get("pointers_not_in_pof0") or st.get("pof0_not_walked"):
        fail(f"modèle : pointeurs non couverts {st}")
    return model, rep


def slot_use(C, model):
    return sum((sz + 0x20) & ~0x1F for tag, _p, sz in C["nj"].iff_chunks(model)[0]
               if tag in ("NJCM", "NJTL", "NMDM"))


def model_triangles(C, data, be):
    nj = C["nj"]
    for tag, p, sz in nj.iff_chunks(data)[0]:
        if tag == "NJCM":
            blob = data[p:p + sz]
            w = nj.CnkWalker(blob, be)
            w.walk_object(0)
            tris = []
            for key in sorted(x for x in w.seen if isinstance(x, tuple) and x[0] == "p"):
                tris += [t for _k, t in nj.strip_triangles(blob, be, key[1])]
            return w.stats, tris
    fail("NJCM absent")


def build_texture(C, gc_afs, dc_afs):
    afs, prs, gvr, pvr, gvm2pvm = C["afs"], C["prs"], C["gvr"], C["pvr"], C["gvm2pvm"]
    g = gvr.read_gvm(prs.decompress(afs.read(gc_afs).files[GC_MODEL]))
    if len(g.textures) != 1:
        fail(f"texture GC : {len(g.textures)} textures")
    tex, rep = gvm2pvm.convert_texture(g.textures[0])
    name = g.entries[0]["name"]
    gbix = g.entries[0].get("gbix", 0)
    used = set()
    for f in afs.read(dc_afs).files:
        d = prs.decompress(f)
        if d[:4] == b"PVMH":
            for e in pvr.read_pvm(d).entries:
                used.add(e.get("gbix"))
    rep["gbix_gc"] = gbix
    if gbix in used:
        gbix = max(x for x in used if x is not None) + 1
    rep["gbix"] = gbix
    arc = pvr.new_pvm([(name, tex, gbix)], flags=0x109)      # DC item PVM: name + global index
    return pvr.write_pvm(arc), tex, rep


def afs_append(C, dc_afs, blob, count):
    """New AFS of the same size: index zone shortened by the sectors of the new entry."""
    afs = C["afs"]
    arc = afs.read(dc_afs)
    if len(arc.files) != count or arc.header_size != 0x80000:
        fail(f"AFS DC : {len(arc.files)} entrées, index 0x{arc.header_size:X}")
    k = (len(blob) + SECTOR - 1) // SECTOR
    new = afs.AfsArchive(arc.files + [blob], 0x80000 - k * SECTOR, None)
    out = afs.write(new)
    if len(out) != len(dc_afs):
        fail(f"AFS : {len(out)} octets contre {len(dc_afs)}")
    return out


# ---------------------------------------------------------------------------------------------
def array_layout(ts):
    """Offsets of the collection arrays as TextSet.build writes them (strings first)."""
    off, pos = {}, len(ts.pool)
    for i in ts.array_order:
        off[i] = (pos, len(ts.collections[i]))
        pos += 4 * len(ts.collections[i])
    return off


def array_pointers(ts):
    """A few DC entries point into the arrays themselves (end of collection 9, collection 12):
    [(collection, index, array, offset in the array)], read before any change."""
    lay = array_layout(ts)
    plen = len(ts.pool)
    out = []
    for c in range(ts.n):
        for k, v in enumerate(ts.collections[c]):
            if ts.is_ptr[c][k] and v >= plen:
                hit = [i for i, (o, n) in lay.items() if o <= v < o + 4 * n]
                if len(hit) != 1:
                    fail(f"textes : pointeur {c}/{k} = 0x{v:X} hors des tableaux")
                out.append((c, k, hit[0], v - lay[hit[0]][0]))
    return out


def remap_array_pointers(ts, aps):
    """TextSet keeps the old value of an array pointer: move it with its array."""
    new = array_layout(ts)
    for c, k, i, d in aps:
        ts.collections[c][k] = new[i][0] + d


def same_array_pos(a, b, c, k):
    la, lb = array_layout(a), array_layout(b)
    va, vb = a.collections[c][k], b.collections[c][k]
    for i, (o, n) in la.items():
        if o <= va < o + 4 * n:
            return lb[i][0] + va - o == vb
    return False


def build_text(C, pr2, pr3, gc_pr2, gid):
    """gid: GC item id (index of the GC name and description collections 0 and 1)."""
    text = C["text"]
    ts, info = text.read_pair(pr2, pr3)
    gcol = text.gc_collections(text.load(gc_pr2, True))
    name, desc = gcol[0][gid], gcol[1][gid]
    old = array_pointers(ts)
    if ts.count(3) != NEW_ID or ts.count(8) != DESC_COUNT_DC:
        fail(f"textes : collections 3/8 de {ts.count(3)}/{ts.count(8)} entrées")
    if ts.array_order.index(9) != ts.array_order.index(8) + 1:
        fail("textes : la collection 9 ne suit pas la 8")
    for k in range(NEW_ID - DESC_COUNT_DC):                # same word as before (string or value)
        ts.collections[8].append(ts.collections[9][k])
        ts.is_ptr[8].append(ts.is_ptr[9][k])
    ts.set(3, NEW_ID, name)
    ts.set(8, NEW_ID, desc)
    remap_array_pointers(ts, old)
    n2, n3 = text.write_pair(ts, info["seed_pr2"], info["seed_pr3"])
    return n2, n3, name, desc


def check_text(C, old2, old3, new2, new3):
    """Every old entry reads the same bytes (strings, and the words an array pointer designates)."""
    text = C["text"]
    a, _ = text.read_pair(old2, old3)
    b, _ = text.read_pair(new2, new3)

    def content(ts, raw, c, k):
        v = ts.collections[c][k]
        if not ts.is_ptr[c][k]:
            return ("v", v)
        if v < len(ts.pool):
            return ("s", ts.get_bytes(c, k))
        return ("a", raw[v:v + 16])                       # words of an array

    ra, rb = text.load(old2, False), text.load(new2, False)
    diff = []
    for c in range(a.n):
        for k in range(a.count(c)):
            ca, cb = content(a, ra, c, k), content(b, rb, c, k)
            if ca != cb and not (ca[0] == cb[0] == "a"):
                diff.append((c, k))
            elif ca[0] == "a":
                # array pointer: same array, same position in it
                diff += [] if same_array_pos(a, b, c, k) else [(c, k)]
    ext8 = all(content(b, rb, 8, DESC_COUNT_DC + k) == content(a, ra, 9, k)
               for k in range(NEW_ID - DESC_COUNT_DC) if content(a, ra, 9, k)[0] != "a")
    counts = [(c, a.count(c), b.count(c)) for c in range(a.n) if a.count(c) != b.count(c)]
    return (not diff and ext8 and counts == [(3, NEW_ID, NEW_ID + 1), (8, DESC_COUNT_DC, NEW_ID + 1)],
            b.get_bytes(3, NEW_ID), b.get_bytes(8, NEW_ID), diff, counts)


# ---------------------------------------------------------------------------------------------
def run_extension(exe, work):
    cmd = [sys.executable, str(HERE / "extension.py"), str(MANIFEST), "--out", str(work)]
    if exe:
        cmd += ["--exe", exe]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        fail("tools/dc/extension.py en échec :\n" + r.stdout[-3000:] + r.stderr[-3000:])
    return (pathlib.Path(work) / "DP_ADDRESS.JPN").read_bytes(), r.stdout


def manifest_constants():
    """The manifest edits must use the constants of this tool."""
    t = MANIFEST.read_text()
    need = [f"item_data1_1 == 0x{DC_GROUP:02X} && item_data1_2 == {DC_VARIANT}",
            f"item_texture_request(owner->char_class, 0, 0x{DC_MODELS + 1:X}, 0x{DC_TEXTURES:X})",
            f"it.group = 0x{DC_GROUP:02X}", f"it.b2 = {DC_VARIANT}",
            f'"value": "{NEW_ID:08X}"', f'"value": "{DC_TEXTURES + 1:08X}"', f'"value": "{DC_MODELS + 1:08X}"',
            f'"value": "{12 * SLOT_NEW:08X}"', f'"value": "{SLOT_NEW:08X}"']
    miss = [n for n in need if n not in t]
    if miss:
        fail(f"{MANIFEST} : constantes absentes {miss}")


def generate(a, C, iso, gcd, work):
    say = []
    files = {}
    pmt_old = iso.read_file("PSO/ITEMPMT.PRS")
    body, pinfo = build_pmt(C, pmt_old, gcd.read("ItemPMT.prs"), a.mst_req)
    pmt_new = C["prs"].compress(body)
    files["PSO/ITEMPMT.PRS"] = pmt_new
    say.append(f"ItemPMT : {pinfo['size']} octets décompressés (tampon 0x{PMT_BUFFER:X}), {len(pmt_new)} compressés "
               f"(d'origine {len(pmt_old)}) ; arme {pinfo['record']} ; étoiles {pinfo['stars']} ; bonus "
               f"{pinfo['stat_boost']} ; tech_boost GC {pinfo['tech_boost']} non repris (table V3)")
    model, mrep = build_model(C, gcd.read("ItemModel.afs"))
    use = slot_use(C, model)
    if use > SLOT_NEW:
        fail(f"modèle : 0x{use:X} octets en place (> 0x{SLOT_NEW:X})")
    mcomp = C["prs"].compress(model)
    tex_pvm, tex, trep = build_texture(C, gcd.read("ItemTexture.afs"), iso.read_file("PSO/ITEMTEXTURE.AFS"))
    tcomp = C["prs"].compress(tex_pvm)
    for what, b in (("modèle", mcomp), ("texture", tcomp)):
        if (len(b) + SECTOR - 1) // SECTOR * SECTOR > READ_BUFFER:
            fail(f"{what} : {len(b)} octets compressés, tampon de lecture 0x{READ_BUFFER:X}")
    files["PSO/ITEMMODEL.AFS"] = afs_append(C, iso.read_file("PSO/ITEMMODEL.AFS"), mcomp, DC_MODELS)
    files["PSO/ITEMTEXTURE.AFS"] = afs_append(C, iso.read_file("PSO/ITEMTEXTURE.AFS"), tcomp, DC_TEXTURES)
    say.append(f"modèle : {len(model)} octets (NJTL, NJCM ; NMDM de {mrep.get('copied')} retiré), place 0x{use:X} "
               f"(0x{SLOT_OLD:X} sur le DC -> 0x{SLOT_NEW:X}), {len(mcomp)} compressés, entrée 0x{DC_MODELS:X}")
    say.append(f"texture : {trep['src']} {trep['w']}x{trep['h']} -> {trep['dst']}, index global {trep['gbix']}, "
               f"PVM {len(tex_pvm)} octets, {len(tcomp)} compressés, entrée 0x{DC_TEXTURES:X}")
    for dcl, gcl in LANGS:
        o2, o3 = iso.read_file(f"PSO/TEXT{dcl}.PR2"), iso.read_file(f"PSO/TEXT{dcl}.PR3")
        n2, n3, name, desc = build_text(C, o2, o3, gcd.read(f"Text{gcl}.pr2"),
                                        pinfo["gc_record"]["id"])
        files[f"PSO/TEXT{dcl}.PR2"], files[f"PSO/TEXT{dcl}.PR3"] = n2, n3
        say.append(f"textes {dcl} : {len(o2)} -> {len(n2)}, {len(o3)} -> {len(n3)} octets ; nom {name!r}")
    manifest_constants()
    jpn, extlog = run_extension(a.exe, work / "ext")
    files["DP_ADDRESS.JPN"] = jpn
    say.append(f"extension : {MANIFEST.relative_to(EP2)} -> DP_ADDRESS.JPN {len(jpn)} octets (rapport {work / 'ext' / 'report.txt'})")
    # grown files other than DP_ADDRESS.JPN must keep their sector count (in place)
    for name, blob in files.items():
        old = iso.files[iso.find(name)]["size"]
        if name != "DP_ADDRESS.JPN" and (len(blob) + SECTOR - 1) // SECTOR > (old + SECTOR - 1) // SECTOR:
            fail(f"{name} : {len(blob)} octets, plus de secteurs que l'original ({old})")
    (work / "data").mkdir(parents=True, exist_ok=True)
    (work / "data" / "darkbridge.nj").write_bytes(model)
    (work / "data" / "darkbridge.pvm").write_bytes(tex_pvm)
    (work / "data" / "ItemPMT.bin").write_bytes(body)
    return files, say, model, tex


def cmd_build(a):
    C = converters(a.ep2)
    ci = load_module(HERE / "cdi_iso.py", "cdi_iso")
    if not (a.out or a.gdi):
        fail("build : --out ou --gdi est nécessaire")
    work = pathlib.Path(a.work or (pathlib.Path(a.out or a.gdi).resolve().parent / "build")).resolve()
    work.mkdir(parents=True, exist_ok=True)
    iso = ci.CdiIso(os.path.expanduser(a.cdi))
    gcd = GcDisc(a.gc)
    files, say, _m, _t = generate(a, C, iso, gcd, work)
    for s in say:
        print(s)
    if a.gdi:
        gb = load_module(HERE / "gdi_build.py", "gdi_build")
        res = gb.build(gb.cdi_iso.CdiIso(os.path.expanduser(a.cdi)), a.gdi, files)
        ok = gb.check(res["gdi"], None, res["expected"])
        (work / "build-gdi.txt").write_text("\n".join(say + res["notes"]) + f"\n{res['sums']}\n")
        if not ok:
            fail("relecture du GDI en échec")
        if not a.out:
            return 0
    summary, written, moved = ci.write(iso, a.out, files)
    for s in summary:
        print("CDI : " + s)
    ok = ci.verify(a.out, dict(files, **moved), written)
    h = ci.sha1(a.out)
    pathlib.Path(a.out + ".sha1").write_text(f"{h}  {os.path.basename(a.out)}\n")
    print(f"CDI : {a.out} sha1 {h}")
    (work / "build.txt").write_text("\n".join(say + summary) + f"\nsha1 {h}\n")
    if not ok:
        fail("relecture du CDI en échec")
    return 0


def cmd_check(a):
    C = converters(a.ep2)
    ci = load_module(HERE / "cdi_iso.py", "cdi_iso")
    ext = load_module(HERE / "extension.py", "extension")
    work = pathlib.Path(a.work).resolve()
    work.mkdir(parents=True, exist_ok=True)
    gb = load_module(HERE / "gdi_build.py", "gdi_build")
    is_gdi = a.cdi.lower().endswith(".gdi") or os.path.isdir(a.cdi)
    new = gb.GdiIso(a.cdi) if is_gdi else ci.CdiIso(a.cdi)
    base = ci.CdiIso(os.path.expanduser(a.base))
    fix = (lambda p, blob: gb.gd_fix_file(p, blob)[0]) if is_gdi else (lambda p, blob: blob)
    gcd = GcDisc(a.gc)
    ok = True
    lines = []

    def say(s):
        print(s)
        lines.append(s)

    # 1. files: only the expected ones change
    exp = {"/PSO/ITEMPMT.PRS", "/PSO/ITEMMODEL.AFS", "/PSO/ITEMTEXTURE.AFS", "/DP_ADDRESS.JPN"} | {
        f"/PSO/TEXT{l}.PR{k}" for l, _g in LANGS for k in (2, 3)}
    changed, same = [], 0
    for p in base.files:
        if base.files[p]["lba"] < base.base:              # session 1 (not on the game track)
            continue
        if fix(p, base.read_file(p)) == new.read_file(p):
            same += 1
        else:
            changed.append(p)
    extra = sorted(set(new.files) - set(base.files))
    say(f"fichiers : {same} identiques, {len(changed)} changés, {len(extra)} ajoutés ; changés attendus : "
        f"{'oui' if set(changed) == exp else 'NON ' + str(sorted(set(changed) ^ exp))}")
    ok &= set(changed) == exp and not extra
    # 2. ItemPMT
    pmt_old = base.read_file("PSO/ITEMPMT.PRS")
    pbody = C["prs"].decompress(new.read_file("PSO/ITEMPMT.PRS"))
    good, out, rec = check_pmt(C, pmt_old, pbody)
    for s in out:
        say(s)
    ok &= good
    # 3. archives
    afs = C["afs"]
    for nm, cnt, idx in (("ITEMMODEL.AFS", DC_MODELS, DC_MODELS), ("ITEMTEXTURE.AFS", DC_TEXTURES, DC_TEXTURES)):
        oa, na = afs.read(base.read_file("PSO/" + nm)), afs.read(new.read_file("PSO/" + nm))
        same_e = sum(1 for i in range(cnt) if oa.files[i] == na.files[i])
        contig = all(o == na.header_size + sum((len(f) + SECTOR - 1) // SECTOR * SECTOR for f in na.files[:i])
                     for i, o in enumerate(struct.unpack_from("<%dI" % (2 * len(na.files)), new.read_file("PSO/" + nm), 8)[::2]))
        say(f"{nm} : {len(na.files)} entrées ({same_e}/{cnt} identiques), index 0x{oa.header_size:X} -> 0x{na.header_size:X}, "
            f"entrées contiguës {'oui' if contig else 'NON'}, nouvelle entrée 0x{idx:X} de {len(na.files[idx])} octets")
        ok &= same_e == cnt and len(na.files) == cnt + 1 and contig
    na = afs.read(new.read_file("PSO/ITEMMODEL.AFS"))
    model = C["prs"].decompress(na.files[DC_MODELS])
    st, tris = model_triangles(C, model, False)
    graw = C["prs"].decompress(afs.read(gcd.read("ItemModel.afs")).files[GC_MODEL])
    gst, gtris = model_triangles(C, graw, True)
    use = slot_use(C, model)
    say(f"modèle relu : {st['objects']} objets, {st['models']} modèles, sommets {st['vtypes']}, polygones {st['ptypes']}, "
        f"{len(tris)} triangles (GC : {len(gtris)}, {'identiques' if tris == gtris else 'DIFFÉRENTS'}) ; place 0x{use:X} <= 0x{SLOT_NEW:X}")
    ok &= tris == gtris and len(tris) > 0 and use <= SLOT_NEW
    nt = afs.read(new.read_file("PSO/ITEMTEXTURE.AFS"))
    pvm = C["prs"].decompress(nt.files[DC_TEXTURES])
    parc = C["pvr"].read_pvm(pvm)
    ptex = C["pvr"].parse_pvrt(parc.chunks[0][1])
    w, h, rgba = C["pvr"].to_rgba(ptex)
    png = work / "darkbridge_dc.png"
    C["png"].write_png(str(png), w, h, rgba)
    g = C["gvr"].read_gvm(C["prs"].decompress(afs.read(gcd.read("ItemTexture.afs")).files[GC_MODEL]))
    gw, gh, grgba = C["gvr"].to_rgba_levels(g.textures[0])[0]
    C["png"].write_png(str(work / "darkbridge_gc.png"), gw, gh, grgba)
    psnr = C["png"].psnr(grgba, rgba)
    say(f"texture relue : PVM drapeaux 0x{parc.flags:X}, {parc.entries[0]['name']}, index global {parc.entries[0].get('gbix')}, "
        f"{w}x{h} ; PSNR contre la GC {psnr:.1f} dB ; PNG {png}")
    ok &= (w, h) == (gw, gh)
    # 4. texts
    for dcl, _g in LANGS:
        good, name, desc, diff, counts = check_text(
            C, base.read_file(f"PSO/TEXT{dcl}.PR2"), base.read_file(f"PSO/TEXT{dcl}.PR3"),
            new.read_file(f"PSO/TEXT{dcl}.PR2"), new.read_file(f"PSO/TEXT{dcl}.PR3"))
        say(f"textes {dcl} : anciennes entrées identiques {'oui' if not diff else diff[:4]} ; tailles {counts} ; "
            f"3/0x{NEW_ID:X} {name!r} ; 8/0x{NEW_ID:X} {desc[:40]!r}…")
        ok &= good
    # 5. executable and extension package
    jpn = new.read_file("DP_ADDRESS.JPN")

    pk = jpn[ext.EXT_OFF:]
    magic, ver, load, size, bss, csum, n, _z = struct.unpack_from("<8I", pk, 0)
    body = pk[32:32 + 8 * n + size]
    pgood = magic == ext.MAGIC and ver == 1 and (sum(struct.unpack(f"<{len(body) // 4}I", body)) & 0xFFFFFFFF) == csum
    hooks = dict(struct.iter_unpack("<II", pk[32:32 + 8 * n]))
    say(f"paquet : {'valide' if pgood else 'INVALIDE'}, charge {load:08X}..{load + size:08X}, {n} mots de branchement")
    ok &= pgood
    relink = pathlib.Path(a.exe or ROOT / "build" / "relink" / "dp_address.relink.bin").read_bytes()
    exe = ext.xor(jpn[:ext.DECODED])[:len(relink)]
    say(f"relink A : sha1 {sha1b(relink)} ({'attendu' if sha1b(relink) == ext.RELINK_SHA1 else 'INATTENDU'})")
    ok &= sha1b(relink) == ext.RELINK_SHA1
    diff = [0x8C010000 + i for i in range(len(relink)) if relink[i] != exe[i]]
    zones = [(0x8C03071C, 0x8C030864), (0x8C296D00, 0x8C296DDC), (0x8C01002C, 0x8C010030)]
    if is_gdi:
        zones.append((gb.GD_PVD_ADDR, gb.GD_PVD_ADDR + 4))     # gdg_fs_pvd, GD-ROM word
    stray = [x for x in diff if not any(lo <= x < hi for lo, hi in zones)]
    say(f"exécutable décodé : relink A + {len(diff)} octets changés, hors talon/réserve/entrée : {len(stray)}")
    ok &= not stray
    man = json.loads(MANIFEST.read_text())
    for hk in man["hooks"]:
        at = int(hk["at"], 16)
        if hk["kind"] == "word":
            v = hooks.get(at)
            say(f"  mot {at:08X} : {struct.unpack_from('<I', relink, at - 0x8C010000)[0]:08X} -> {v:08X}"
                f" ({hk.get('comment', '')[:60]})")
            ok &= v == int(hk["value"], 16)
        else:
            tgt = hooks.get(at + 8)
            say(f"  détour {at:08X} -> {tgt:08X} ({hk['target']}) : {'ok' if hooks.get(at) == ext.DETOUR0 else 'ABSENT'}")
            ok &= hooks.get(at) == ext.DETOUR0 and load <= tgt < load + size
    say(f"résultat : {'OK' if ok else 'ÉCHEC'}")
    (work / "check.txt").write_text("\n".join(lines) + "\n")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("build")
    b.add_argument("--cdi", required=True)
    b.add_argument("--gc", required=True)
    b.add_argument("--out")
    b.add_argument("--gdi", metavar="DIR", help="phase 149: GD-ROM image DIR/disc.gdi (tools/dc/gdi_build.py)")
    b.add_argument("--exe")
    b.add_argument("--ep2")
    b.add_argument("--work")
    b.add_argument("--mst-req", type=int)
    c = sp.add_parser("check")
    c.add_argument("--cdi", required=True)
    c.add_argument("--base", required=True)
    c.add_argument("--gc", required=True)
    c.add_argument("--exe")
    c.add_argument("--ep2")
    c.add_argument("--work", required=True)
    a = ap.parse_args()
    return cmd_build(a) if a.cmd == "build" else cmd_check(a)


if __name__ == "__main__":
    sys.exit(main())
