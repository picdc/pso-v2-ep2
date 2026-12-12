#!/usr/bin/env python3
"""Read and rewrite the ISO9660 files of the Enhancement Pack CDI (phase 142, docs/dc/247-extension-1.md).

The CDI (DiscJuggler 3.5, version word 0x80000006) has two sessions with one Mode 2 data track
each; the game is on the last track (session 2). Sectors are raw 2336-byte Mode 2 form 1 blocks
(subheader 8, data 2048, EDC 4, ECC 276; docs/dc/244-image-1.md). The ISO9660 extents are absolute
LBAs; the track starts at its `start_lba` (105000 here), read in the track descriptor at the end of
the CDI.

What the tool knows how to do:
  --list                  tracks, free tail of the last track, files (LBA, sectors, size)
  --extract NAME OUT      copy a file out of the CDI
  --replace NAME=PATH     replace a file. Same sector count or fewer: in place. More: the files
                          that lie in the way (right after the file) move just after its new end,
                          into the free tail of the track. The track itself does not grow (its
                          length and the CDI tail stay identical).
  --add /DIR/NAME=PATH    add a new file (phase 144). Its directory record goes at the end of the
                          directory, in the free bytes of its existing sectors (the directory does
                          not grow, so the name must sort after every name already there); its
                          data goes into the free tail of the track, after the replaced and moved
                          files.
  --out OUT.cdi           output (a copy of the input with the changed sectors)

Room in the first track (phase 147, docs/252-pointeurs-1.md §3; without these options the output is
unchanged):
  --free-dummy            /DPMODEL/DUMMY.TXT (padding, never opened) keeps its first sector:
                          19 584 sectors freed
  --sfd-keep N            the opening film (one extent, five names) becomes a valid Sofdec stream of
                          N sectors (sfd_mini); the five expected sizes in DP_ADDRESS.JPN follow
  --low                   --add files go into the free sectors of track 1 (first fit)
  --move NAME             a file (or its --replace content) moves into the free sectors of track 1
  Freed sectors are written as zero form 1 sectors, so a later run finds them again.

GD-ROM image (phase 149, docs/dc/254-gdi-1.md; without it the output is unchanged):
  --gdi DIR               write DIR/disc.gdi and its tracks (tools/dc/gdi_build.py) from the input CDI with
                          the same --replace/--add (and --free-dummy/--sfd-keep if given; on a GD-ROM they
                          are not needed for room). --out is then optional.

Every written sector gets the form 1 subheader (00000800 00000800) and its EDC/ECC
(tools/dc/cdi_patch.py). The directory records (extent, size, both byte orders) and, if a file now
ends beyond it, the volume space size of the PVD are updated. The output is read back: the ISO
is walked again from the output CDI and every file is compared with what was expected.

Free tail: sectors after the last sector used by the volume (system area, descriptors, path
tables, directories, files) whose subheader is form 1 and whose data is zero. The two run-out
sectors at the end of the track (form 2 subheader 00002000) are not used.

The output image contains the game: keep it out of the repository.

Usage:
  python3 -I tools/dc/cdi_iso.py --cdi IN.cdi --list
  python3 -I tools/dc/cdi_iso.py --cdi IN.cdi --extract DP_ADDRESS.JPN out.bin
  python3 -I tools/dc/cdi_iso.py --cdi IN.cdi --replace DP_ADDRESS.JPN=new.jpn --out OUT.cdi
  python3 -I tools/dc/cdi_iso.py --cdi IN.cdi --add /PSO/QUEST/ZONE144_E.BIN=q.bin --out OUT.cdi
  python3 -I tools/dc/cdi_iso.py --cdi IN.cdi --free-dummy --sfd-keep 256 --out OUT.cdi
  python3 -I tools/dc/cdi_iso.py --cdi IN.cdi --add /PSO/QUEST/ZONE144_E.BIN=q.bin --gdi DIR
"""
import argparse
import hashlib
import importlib.util
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SECTOR = 2336
DATA = 2048
SUB = 8
FORM1 = bytes.fromhex("0000080000000800")
MARK = bytes([0, 0, 1, 0, 0, 0, 0xFF, 0xFF, 0xFF, 0xFF])


def _cdi_patch():
    spec = importlib.util.spec_from_file_location("cdi_patch", os.path.join(HERE, "cdi_patch.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


seal = _cdi_patch().seal


def read_tracks(f):
    """Track descriptors of a DiscJuggler CDI (v2, v3, v3.5), as cdirip reads them."""
    f.seek(0, 2)
    size = f.tell()
    f.seek(size - 8)
    ver, hdr = struct.unpack("<II", f.read(8))
    if ver not in (0x80000004, 0x80000005, 0x80000006):
        raise SystemExit(f"CDI : version {ver:08X} inconnue")
    f.seek(size - hdr if ver == 0x80000006 else hdr)

    def rd(n):
        return f.read(n)

    def u32():
        return struct.unpack("<I", rd(4))[0]

    tracks, pos = [], 0
    nsess = struct.unpack("<H", rd(2))[0]
    for s in range(nsess):
        nt = struct.unpack("<H", rd(2))[0]
        for _ in range(nt):
            if u32():
                rd(8)
            if rd(10) != MARK or rd(10) != MARK:
                raise SystemExit("CDI : marque de piste absente")
            rd(4)
            rd(rd(1)[0])
            rd(11 + 4 + 4)
            if u32() == 0x80000000:
                rd(8)
            rd(2)
            pregap, length = u32(), u32()
            rd(6)
            mode = u32()
            rd(12)
            start, total = u32(), u32()
            rd(16)
            ssize = {0: 2048, 1: 2336, 2: 2352, 4: 2448}[u32()]
            rd(29)
            if ver != 0x80000004:
                rd(5)
                if u32() == 0xFFFFFFFF:
                    rd(78)
            tracks.append(dict(session=s + 1, mode=mode, sector=ssize, pregap=pregap, length=length,
                               start=start, total=total, data=pos + pregap * ssize))
            pos += total * ssize
        rd(4 + 8 + (0 if ver == 0x80000004 else 1))
    return dict(version=ver, size=size, tracks=tracks, data_end=pos)


class CdiIso:
    """ISO9660 volume of the last data track of a CDI."""

    def __init__(self, path):
        self.path = path
        self.f = open(path, "rb")
        self.cdi = read_tracks(self.f)
        t = self.cdi["tracks"][-1]
        if t["mode"] != 2 or t["sector"] != SECTOR:
            raise SystemExit(f"dernière piste : mode {t['mode']}, secteurs de {t['sector']} (attendu Mode 2, 2336)")
        self.track = t
        self.base = t["start"]
        self.end = t["start"] + t["length"]          # first LBA after the track
        pvd = self.data(self.base + 16)
        if pvd[:6] != b"\x01CD001":
            raise SystemExit("PVD absent au secteur 16 de la piste")
        self.pvd_lba = self.base + 16
        self.volume_space = struct.unpack_from("<I", pvd, 80)[0]
        self.pt_size = struct.unpack_from("<I", pvd, 132)[0]
        self.pt_l = struct.unpack_from("<I", pvd, 140)[0]
        self.pt_m = struct.unpack_from(">I", pvd, 148)[0]
        root = pvd[156:190]
        self.root = (struct.unpack_from("<I", root, 2)[0], struct.unpack_from("<I", root, 10)[0])
        self.files = {}      # path -> dict(lba, size, rec_lba, rec_off)
        self.dirs = []       # (lba, size)
        self.dir_paths = {}  # "/PSO/" -> (lba, size)
        self._walk(*self.root, "/")

    def offset(self, lba):
        if self.base <= lba < self.end:
            return self.track["data"] + (lba - self.base) * SECTOR
        # phase 147: the ISO of the last session also names extents of the first track (music, film,
        # padding file of the session 1 track; docs/252-pointeurs-1.md §3)
        for t in self.cdi["tracks"][:-1]:
            if t["mode"] == 2 and t["sector"] == SECTOR and t["start"] <= lba < t["start"] + t["length"]:
                return t["data"] + (lba - t["start"]) * SECTOR
        raise SystemExit(f"LBA {lba} hors de la piste {self.base}..{self.end - 1}")

    def raw(self, lba, n=1):
        self.f.seek(self.offset(lba))
        return self.f.read(n * SECTOR)

    def data(self, lba, n=1):
        r = self.raw(lba, n)
        return b"".join(r[i * SECTOR + SUB:i * SECTOR + SUB + DATA] for i in range(n))

    def _walk(self, lba, size, path):
        self.dirs.append((lba, size))
        self.dir_paths[path] = (lba, size)
        nsec = (size + DATA - 1) // DATA
        for k in range(nsec):
            sec = self.data(lba + k)
            i = 0
            while i < DATA:
                n = sec[i]
                if n == 0:
                    break
                e = sec[i:i + n]
                x, s, flags = struct.unpack_from("<I", e, 2)[0], struct.unpack_from("<I", e, 10)[0], e[25]
                name = e[33:33 + e[32]]
                if name not in (b"\0", b"\1"):
                    name = name.decode("ascii").split(";")[0]
                    if flags & 2:
                        self._walk(x, s, path + name + "/")
                    else:
                        self.files[path + name] = dict(lba=x, size=s, rec_lba=lba + k, rec_off=i)
                i += n

    def find(self, name):
        key = name if name.startswith("/") else "/" + name
        hit = [p for p in self.files if p.upper() == key.upper()]
        if len(hit) != 1:
            raise SystemExit(f"fichier {name} introuvable dans l'ISO")
        return hit[0]

    def read_file(self, name):
        e = self.files[self.find(name)]
        return self.data(e["lba"], (e["size"] + DATA - 1) // DATA)[:e["size"]]

    def used(self):
        """LBA -> owner of every sector used by the volume."""
        own = {}
        for k in range(17):
            own[self.base + k] = "system/PVD"
        k = self.base + 17
        while True:                                   # descriptor set (terminator 0xFF)
            own[k] = "descripteur"
            if self.data(k)[0] == 0xFF:
                break
            k += 1
        for start in (self.pt_l, self.pt_m):
            for j in range((self.pt_size + DATA - 1) // DATA):
                own[start + j] = "table des chemins"
        for lba, size in self.dirs:
            for j in range((size + DATA - 1) // DATA):
                own[lba + j] = "répertoire"
        for p, e in self.files.items():
            for j in range(max(1, (e["size"] + DATA - 1) // DATA)):
                own[e["lba"] + j] = p
        return own

    def free_tail(self):
        """(first, last) LBAs of the free sectors after the last used one (form 1, zero data)."""
        last = max(self.used())
        first, k = last + 1, last + 1
        while k < self.end:
            r = self.raw(k)
            if r[:SUB] != FORM1 or any(r[SUB:SUB + DATA]):
                break
            k += 1
        return first, k - 1


def plan_replace(iso, name, size):
    """Return ([(path, old lba, new lba)], new lba of NAME) or raise."""
    path = iso.find(name)
    e = iso.files[path]
    need = (size + DATA - 1) // DATA
    have = (e["size"] + DATA - 1) // DATA
    if need <= have:
        return [], e["lba"]
    tail0, tail1 = iso.free_tail()
    used = iso.used()
    want = range(e["lba"] + have, e["lba"] + need)
    movers = []
    for lba in want:
        o = used.get(lba)
        if o is None:
            continue
        if o not in iso.files or o == path:
            raise SystemExit(f"{name} : le secteur {lba} appartient à {o} (non déplaçable)")
        if o not in movers:
            movers.append(o)
    # movers go right after the grown file, in their order (the volume space of the PVD changes
    # only if they end beyond it)
    moved, nxt = [], e["lba"] + need
    for p in movers:
        n = max(1, (iso.files[p]["size"] + DATA - 1) // DATA)
        moved.append((p, iso.files[p]["lba"], nxt))
        nxt += n
    old_of_movers = {iso.files[p]["lba"] + j for p in movers
                     for j in range(max(1, (iso.files[p]["size"] + DATA - 1) // DATA))}
    if nxt - 1 > tail1:
        room = (tail1 + 1 - e["lba"] - (nxt - e["lba"] - need)) * DATA
        raise SystemExit(f"{name} : {size} octets, place {room} octets au plus (marge de la piste : "
                         f"{tail1 - tail0 + 1} secteurs libres, {tail0}..{tail1})")
    for lba in range(e["lba"] + have, nxt):
        o = used.get(lba)
        if not (tail0 <= lba <= tail1 or lba in old_of_movers):
            raise SystemExit(f"{name} : secteur {lba} non libre ({o})")
    return moved, e["lba"]


def _dir_records(sec):
    """[(offset, length, name)] of the records of one directory sector."""
    out, i = [], 0
    while i < DATA and sec[i]:
        n = sec[i]
        out.append((i, n, sec[i + 33:i + 33 + sec[i + 32]]))
        i += n
    return out


# ---- phase 147: room in the first track (docs/252-pointeurs-1.md §3) ---------------------------------
# The ISO of the last session also names extents of the session 1 track (LBA 0..93599): the music,
# the opening film (five names on one extent of 36 811 sectors) and /DPMODEL/DUMMY.TXT, a padding file
# of 19 585 sectors (one sector of text, "Do NOT remove this directory.", then zeros). The game never
# opens DUMMY.TXT; it opens the film by name (TAdOpeningMovie 8C0E9B18) and checks its size at boot
# (check_opening_movie_files 8C0E9E28, table 8C290E68: a size that differs only sets bit 0x40 of byte 7
# of the character record, char_file_part1_fill_from_local_player 8C027D68).
DUMMY = "/DPMODEL/DUMMY.TXT"
FILM = "/PSO/PSO_OP3600.SFD"
FILM_SIZES = 0x8C290E68          # {char *name, long size} x5, the expected sizes of the five films
FILM_SIZE0 = 0x047E5800          # 75 388 928, the size on the original disc
LOAD = 0x8C010000


def sfd_mini(data, keep):
    """A short Sofdec stream: the first KEEP-2 packs of DATA (one 2048-byte pack per sector), one
    audio pack with the ADX end mark, then the last sector of DATA (MPEG end code 000001B9). The sample
    count of the ADX header is set to the kept samples. Measured with ffprobe/ffmpeg: no error."""
    if keep < 8 or len(data) % DATA or data[-DATA:][:4] != b"\0\0\1\xb9":
        raise SystemExit("film : flux Sofdec inattendu (paquets de 2048 octets, fin 000001B9) ou --sfd-keep < 8")

    def pes(sec):
        j = sec.find(b"\0\0\1", 4)
        if sec[j + 3] == 0xBB:                         # system header, then the packet
            j = sec.find(b"\0\0\1", j + 6 + int.from_bytes(sec[j + 4:j + 6], "big"))
        return sec[j + 3], j, int.from_bytes(sec[j + 4:j + 6], "big")

    def body(sec, j, ln):                              # MPEG-1 PES: stuffing, STD, PTS/DTS
        i = j + 6
        while sec[i] == 0xFF:
            i += 1
        if sec[i] & 0xC0 == 0x40:
            i += 2
        i += {0x20: 5, 0x30: 10}.get(sec[i] & 0xF0, 1)
        return i, j + 6 + ln
    out = bytearray(data[:(keep - 2) * DATA])
    alen, first = 0, None
    for k in range(keep - 2):
        sec = out[k * DATA:(k + 1) * DATA]
        sid, j, ln = pes(sec)
        if sid == 0xC0:
            b, e = body(sec, j, ln)
            if first is None:
                first = k * DATA + b
            alen += e - b
    if first is None or out[first:first + 2] != b"\x80\x00":
        raise SystemExit("film : en-tête ADX absent des paquets gardés")
    hlen = int.from_bytes(out[first + 2:first + 4], "big") + 4
    block = out[first + 5] * out[first + 7]           # bytes per frame x channels
    frames = (alen - hlen) // block
    pad = (alen - hlen) % block and block - (alen - hlen) % block
    struct.pack_into(">I", out, first + 12, (frames + (1 if pad else 0)) * 32)
    pk = bytearray(out[(keep - 3) * DATA:(keep - 3) * DATA + 12])   # pack header of the last kept pack
    b = b"\x0f" + bytes(pad) + b"\x80\x01\x00\x0e" + bytes(14)
    b += b"\xff" * (DATA - 12 - 6 - len(b))
    pk += b"\0\0\1\xc0" + len(b).to_bytes(2, "big") + b
    out += pk + data[-DATA:]
    assert len(out) == keep * DATA
    return bytes(out)


def patch_film_sizes(jpn, size):
    """Set the five expected film sizes of the size table in DP_ADDRESS.JPN. The file is XORed word by
    word with one key (docs/15): the key is read from the name word next to each size (known plain
    value), so the table is patched without decoding the file. Returns (new bytes, old size)."""
    jpn = bytearray(jpn)
    names = (0x8C313E47, 0x8C313E56, 0x8C313E66, 0x8C313E76, 0x8C313E86)   # measured in the table
    old = None
    for i, nm in enumerate(names):
        o = FILM_SIZES - LOAD + 8 * i
        en, es = struct.unpack_from("<II", jpn, o)
        key = en ^ nm
        cur = es ^ key
        if old is None:
            old = cur
        if cur != old:
            raise SystemExit(f"DP_ADDRESS.JPN : table des tailles du film inattendue ({cur:08X} != {old:08X})")
        struct.pack_into("<I", jpn, o + 4, size ^ key)
    return bytes(jpn), old


class LowSpace:
    """Free sectors of the first track(s): not named by the ISO, form 1, zero data (or freed in this
    write), after the first file of the track and before its two run-out sectors."""

    def __init__(self, iso, freed):
        used = iso.used()
        self.runs, self.taken = [], []
        for t in iso.cdi["tracks"][:-1]:
            lo, hi = t["start"], t["start"] + t["length"]
            mine = [e["lba"] for e in iso.files.values() if lo <= e["lba"] < hi]
            if not mine or t["mode"] != 2 or t["sector"] != SECTOR:
                continue
            start = None
            for lba in range(min(mine), hi):
                ok = lba not in used
                if ok and lba not in freed:
                    r = iso.raw(lba)
                    ok = r[:SUB] == FORM1 and not any(r[SUB:SUB + DATA])
                if ok and start is None:
                    start = lba
                elif not ok and start is not None:
                    self.runs.append([start, lba - 1])
                    start = None
            if start is not None:
                self.runs.append([start, hi - 1])

    def free(self):
        return sum(b - a + 1 for a, b in self.runs)

    def take(self, n, who):
        for r in self.runs:
            if r[1] - r[0] + 1 >= n:
                at = r[0]
                r[0] += n
                self.taken.append((who, at, n))
                return at
        raise SystemExit(f"{who} : {n} secteurs, aucune étendue libre assez longue dans la piste 1 "
                         f"({self.free()} secteurs libres en {len(self.runs)} étendues)")


def free_space(iso, space, replace, sectors, set_record, summary, keep):
    """space: {"dummy": bool, "sfd_keep": N or None, "low": bool, "move": [names]}.
    dummy: DUMMY.TXT keeps its first sector; sfd_keep: the film becomes sfd_mini(film, N) for its five
    names, and the size table of DP_ADDRESS.JPN follows; freed sectors are written as zero form 1
    sectors. low: files of `add` and `move` go into the free sectors of track 1. Returns a LowSpace."""
    freed = set()

    def shrink(paths, blob):
        e = iso.files[paths[0]]
        old_n = (e["size"] + DATA - 1) // DATA
        n = (len(blob) + DATA - 1) // DATA
        if n > old_n:
            raise SystemExit(f"{paths[0]} : {n} secteurs > {old_n}")
        pad = blob + bytes(n * DATA - len(blob))
        for j in range(n):
            sectors[e["lba"] + j] = pad[j * DATA:(j + 1) * DATA]
        for j in range(n, old_n):
            sectors[e["lba"] + j] = bytes(DATA)
            freed.add(e["lba"] + j)
        for p in paths:
            set_record(p, e["lba"], len(blob))
            iso.files[p] = dict(iso.files[p], size=len(blob))
            keep[p] = blob
        summary.append(f"{', '.join(paths)} : {e['size']} -> {len(blob)} octets, secteurs {e['lba']}.."
                       f"{e['lba'] + n - 1} ; {old_n - n} secteurs libérés ({e['lba'] + n}..{e['lba'] + old_n - 1})")
    if space.get("dummy"):
        p = iso.find(DUMMY)
        e = iso.files[p]
        if e["size"] > DATA:
            first = iso.data(e["lba"])
            if not first.startswith(b"Do NOT remove") or any(iso.data(e["lba"] + 1)):
                raise SystemExit(f"{DUMMY} : contenu inattendu")
            shrink([p], first)
        else:
            summary.append(f"{DUMMY} : déjà réduit ({e['size']} octets)")
    if space.get("sfd_keep"):
        p0 = iso.find(FILM)
        lba = iso.files[p0]["lba"]
        paths = sorted(p for p, e in iso.files.items() if e["lba"] == lba and p.upper().endswith(".SFD"))
        if len(paths) != 5:
            raise SystemExit(f"film : {len(paths)} noms sur l'étendue {lba} (attendu 5)")
        film = iso.read_file(p0)
        keep_n = space["sfd_keep"]
        if len(film) <= keep_n * DATA:
            summary.append(f"film : déjà réduit ({len(film)} octets)")
            mini = film
        else:
            mini = sfd_mini(film, keep_n)
            shrink(paths, mini)
        jp = iso.find("DP_ADDRESS.JPN")
        name = next((k for k in replace if iso.find(k) == jp), None)
        jpn = replace[name] if name else iso.read_file(jp)
        jpn2, old = patch_film_sizes(jpn, len(mini))
        if old not in (FILM_SIZE0, len(mini)):
            raise SystemExit(f"DP_ADDRESS.JPN : taille attendue du film {old} (ni {FILM_SIZE0} ni {len(mini)})")
        if jpn2 != jpn:
            replace[name or "DP_ADDRESS.JPN"] = jpn2
            keep[jp] = jpn2
            summary.append(f"DP_ADDRESS.JPN : tailles attendues du film {old} -> {len(mini)} (table {FILM_SIZES:08X}, "
                           f"5 mots ; le drapeau 0x40 du personnage reste à 0)")
    low = None
    if space.get("low") or space.get("move"):
        low = LowSpace(iso, freed)
        summary.append(f"piste 1 : {low.free()} secteurs libres en {len(low.runs)} étendue(s) "
                       + " ".join(f"{a}..{b}" for a, b in low.runs))
        for name in space.get("move") or []:
            p = iso.find(name)
            blob = replace.pop(next((k for k in list(replace) if iso.find(k) == p), p), None)
            if blob is None:
                blob = iso.read_file(p)
            n = max(1, (len(blob) + DATA - 1) // DATA)
            at = low.take(n, p)
            pad = blob + bytes(n * DATA - len(blob))
            for j in range(n):
                sectors[at + j] = pad[j * DATA:(j + 1) * DATA]
            old = iso.files[p]["lba"]
            old_n = max(1, (iso.files[p]["size"] + DATA - 1) // DATA)
            shared = any(q != p and e["lba"] == old for q, e in iso.files.items())
            if old < iso.base and not shared:          # the old extent becomes free space (next run)
                for j in range(old_n):
                    sectors.setdefault(old + j, bytes(DATA))
            set_record(p, at, len(blob))
            iso.files[p] = dict(iso.files[p], lba=at, size=len(blob))
            keep[p] = blob
            summary.append(f"{p} : déplacé de {old} vers la piste 1, secteurs {at}..{at + n - 1}")
    if not space.get("low"):
        low = None
    return low


def write(iso, out, replace, add=None, space=None):
    """replace: {name: bytes}; add: {"/DIR/NAME": bytes} (new files). Writes OUT, returns a
    summary. space (phase 147, None = unchanged behaviour): see free_space()."""
    add = add or {}
    replace = dict(replace)
    sectors = {}               # lba -> 2048 bytes of data (form 1)
    recs = {}                  # rec_lba -> bytearray(2048)
    summary = []
    keep = {}                  # moved files: path -> content (read back after the write)

    def rec_sector(lba):
        if lba not in recs:
            recs[lba] = bytearray(iso.data(lba))
        return recs[lba]

    def set_record(path, lba, size):
        e = iso.files[path]
        s = rec_sector(e["rec_lba"])
        o = e["rec_off"]
        struct.pack_into("<I", s, o + 2, lba)
        struct.pack_into(">I", s, o + 6, lba)
        struct.pack_into("<I", s, o + 10, size)
        struct.pack_into(">I", s, o + 14, size)

    new_end = max(iso.used()) + 1
    low = None
    if space:
        low = free_space(iso, space, replace, sectors, set_record, summary, keep)
    for name, blob in replace.items():
        moved, lba = plan_replace(iso, name, len(blob))
        for p, old, new in moved:
            n = max(1, (iso.files[p]["size"] + DATA - 1) // DATA)
            content = iso.data(old, n)
            keep[p] = content[:iso.files[p]["size"]]
            for j in range(n):
                sectors[new + j] = content[j * DATA:(j + 1) * DATA]
            set_record(p, new, iso.files[p]["size"])
            summary.append(f"{p} : déplacé de {old}..{old + n - 1} à {new}..{new + n - 1}")
            new_end = max(new_end, new + n)
            iso.files[p] = dict(iso.files[p], lba=new)
        path = iso.find(name)
        n = (len(blob) + DATA - 1) // DATA
        pad = blob + bytes(n * DATA - len(blob))
        for j in range(n):
            sectors[lba + j] = pad[j * DATA:(j + 1) * DATA]
        set_record(path, lba, len(blob))
        old_n = (iso.files[path]["size"] + DATA - 1) // DATA
        summary.append(f"{path} : {iso.files[path]['size']} -> {len(blob)} octets, "
                       f"secteurs {lba}..{lba + n - 1} ({old_n} -> {n})")
        new_end = max(new_end, lba + n)
        iso.files[path] = dict(iso.files[path], size=len(blob))
    tail0, tail1 = iso.free_tail()
    nxt = max(new_end, tail0)
    for full in sorted(add, key=str.upper):
        blob = add[full]
        d, _, name = full.upper().rpartition("/")
        d += "/"
        if d not in iso.dir_paths:
            raise SystemExit(f"{full} : répertoire {d} absent")
        if any(p.upper() == full.upper() for p in iso.files):
            raise SystemExit(f"{full} : existe déjà (utiliser --replace)")
        ident = (name + ";1").encode("ascii")
        if not (1 <= len(name) <= 30) or not all(c.isalnum() or c in "_." for c in name):
            raise SystemExit(f"{full} : nom ISO9660 invalide")
        dlba, dsize = iso.dir_paths[d]
        nsec = (dsize + DATA - 1) // DATA
        last, tmpl = None, None
        for k in range(nsec):
            for off, n, nm in _dir_records(rec_sector(dlba + k)):
                if nm not in (b"\0", b"\1"):
                    if nm.upper() >= ident:
                        raise SystemExit(f"{full} : {nm.decode()} se range après {name} "
                                         f"(seule une insertion en fin de répertoire est prévue)")
                    if not rec_sector(dlba + k)[off + 25] & 2:
                        tmpl = bytes(rec_sector(dlba + k)[off:off + n])
                last = (k, off + n)
        if tmpl is None:
            raise SystemExit(f"{full} : aucun fichier modèle dans {d}")
        reclen = 33 + len(ident) + (1 - len(ident) % 2)
        k, end = last
        if end + reclen > DATA:
            k, end = k + 1, 0
            if k >= nsec:
                raise SystemExit(f"{full} : répertoire {d} plein ({nsec} secteurs)")
        n = max(1, (len(blob) + DATA - 1) // DATA)
        if low is not None:                           # phase 147: into the freed space of track 1
            at = low.take(n, full)
        elif nxt + n - 1 > tail1:
            raise SystemExit(f"{full} : {len(blob)} octets, marge de la piste épuisée ({tail0}..{tail1})")
        else:
            at = nxt
        rec = bytearray(reclen)
        rec[0] = reclen
        struct.pack_into("<I", rec, 2, at)
        struct.pack_into(">I", rec, 6, at)
        struct.pack_into("<I", rec, 10, len(blob))
        struct.pack_into(">I", rec, 14, len(blob))
        rec[18:25] = tmpl[18:25]                      # date of a sibling file
        rec[25] = 0
        rec[28:32] = tmpl[28:32]                      # volume sequence number
        rec[32] = len(ident)
        rec[33:33 + len(ident)] = ident
        s = rec_sector(dlba + k)
        s[end:end + reclen] = rec
        pad = blob + bytes(n * DATA - len(blob))
        for j in range(n):
            sectors[at + j] = pad[j * DATA:(j + 1) * DATA]
        key = d + name
        iso.files[key] = dict(lba=at, size=len(blob), rec_lba=dlba + k, rec_off=end)
        summary.append(f"{key} : ajouté, {len(blob)} octets, secteurs {at}..{at + n - 1}, "
                       f"enregistrement en {dlba + k}+{end}")
        if low is None:
            nxt += n
            new_end = max(new_end, nxt)
    vs_end = iso.base + iso.volume_space
    if new_end > vs_end:
        pvd = rec_sector(iso.pvd_lba)
        vs = new_end - iso.base
        struct.pack_into("<I", pvd, 80, vs)
        struct.pack_into(">I", pvd, 84, vs)
        summary.append(f"PVD : taille du volume {iso.volume_space} -> {vs} secteurs")
    for lba, s in recs.items():
        if lba in sectors:
            raise SystemExit(f"secteur {lba} écrit deux fois")
        sectors[lba] = bytes(s)
    tmp = out + ".tmp"
    shutil.copyfile(iso.path, tmp)
    with open(tmp, "r+b") as fo:
        for lba in sorted(sectors):
            fo.seek(iso.offset(lba))
            fo.write(seal(FORM1 + sectors[lba]))
    os.replace(tmp, out)
    summary.append(f"secteurs réécrits : {len(sectors)}")
    return summary, sorted(sectors), keep


def verify(out, expected, written):
    """Walk the ISO of OUT again; every file in `expected` ({name: bytes}) must read back equal;
    every written sector must have a correct EDC/ECC; the CDI tail must be unchanged in size."""
    iso = CdiIso(out)
    ok = True
    for name, blob in expected.items():
        got = iso.read_file(name)
        same = got == blob
        ok &= same
        print(f"relecture {name} : {len(got)} octets, {'identique' if same else 'DIFFÉRENT'}")
    bad = [lba for lba in written if seal(iso.raw(lba)[:SUB + DATA]) != iso.raw(lba)]
    print(f"EDC/ECC des {len(written)} secteurs écrits : {'OK' if not bad else f'{len(bad)} faux'}")
    used = iso.used()
    over = [lba for lba in used if lba >= iso.end - 2]
    if over:
        print(f"secteurs utilisés dans la fin de piste : {over[:4]}")
    return ok and not bad and not over


def sha1(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cdi", required=True)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--extract", nargs=2, metavar=("NAME", "OUT"))
    ap.add_argument("--replace", action="append", default=[], metavar="NAME=PATH")
    ap.add_argument("--add", action="append", default=[], metavar="/DIR/NAME=PATH")
    ap.add_argument("--out")
    ap.add_argument("--free-dummy", action="store_true",
                    help="phase 147: /DPMODEL/DUMMY.TXT keeps its first sector (19 584 sectors freed in track 1)")
    ap.add_argument("--sfd-keep", type=int, metavar="N",
                    help="phase 147: the opening film (five names) becomes a valid N-sector Sofdec stream")
    ap.add_argument("--low", action="store_true",
                    help="phase 147: --add files go into the free sectors of track 1")
    ap.add_argument("--move", action="append", default=[], metavar="NAME",
                    help="phase 147: move a file (or its --replace content) into the free sectors of track 1")
    ap.add_argument("--gdi", metavar="DIR",
                    help="phase 149: write a GD-ROM image DIR/disc.gdi with the same changes (tools/dc/gdi_build.py)")
    a = ap.parse_args()
    iso = CdiIso(os.path.expanduser(a.cdi))
    if a.list:
        for t in iso.cdi["tracks"]:
            print(f"session {t['session']} : mode {t['mode']}, secteurs de {t['sector']}, prégap {t['pregap']}, "
                  f"longueur {t['length']}, LBA {t['start']}..{t['start'] + t['length'] - 1}, CDI +0x{t['data']:X}")
        t0, t1 = iso.free_tail()
        print(f"volume : base {iso.base}, taille déclarée {iso.volume_space} secteurs (fin {iso.base + iso.volume_space}), "
              f"dernier secteur utilisé {t0 - 1}")
        print(f"marge : {t1 - t0 + 1} secteurs libres {t0}..{t1} ({(t1 - t0 + 1) * DATA} octets) ; "
              f"fin de piste {t1 + 1}..{iso.end - 1} ({iso.end - 1 - t1} secteurs non libres)")
        for p, e in sorted(iso.files.items(), key=lambda kv: kv[1]["lba"])[-6:]:
            print(f"  {e['lba']:7d} {(e['size'] + DATA - 1) // DATA:6d} {e['size']:10d} {p}")
    if a.extract:
        open(a.extract[1], "wb").write(iso.read_file(a.extract[0]))
        print(f"{a.extract[0]} -> {a.extract[1]}")
    space = None
    if a.free_dummy or a.sfd_keep or a.low or a.move:
        space = dict(dummy=a.free_dummy, sfd_keep=a.sfd_keep, low=a.low, move=a.move)
    if a.list and (a.free_dummy or a.sfd_keep or a.low) and not (a.replace or a.add or a.out):
        low = LowSpace(iso, set())
        print(f"piste 1 : {low.free()} secteurs libres en {len(low.runs)} étendue(s) "
              + " ".join(f"{x}..{y}" for x, y in low.runs))
    if a.gdi:
        spec = importlib.util.spec_from_file_location("gdi_build", os.path.join(HERE, "gdi_build.py"))
        gb = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gb)
        src = gb.cdi_iso.CdiIso(os.path.expanduser(a.cdi))
        rep = {n: open(p, "rb").read() for n, p in (r.split("=", 1) for r in a.replace)}
        new = {n: open(p, "rb").read() for n, p in (r.split("=", 1) for r in a.add)}
        res = gb.build(src, a.gdi, rep, new, space)
        if not gb.check(res["gdi"], None, res["expected"]):
            return 1
        if not a.out:
            return 0
    if a.replace or a.add or (space and a.out):
        if not a.out:
            raise SystemExit("--replace/--add demande --out")
        rep, new = {}, {}
        for r in a.replace:
            n, p = r.split("=", 1)
            rep[n] = open(p, "rb").read()
        for r in a.add:
            n, p = r.split("=", 1)
            new[n] = open(p, "rb").read()
        summary, written, moved = write(iso, a.out, rep, new, space)
        print("\n".join(summary))
        norm = {("/" + k.lstrip("/")).upper() for k in moved}
        exp = {k: v for k, v in rep.items() if ("/" + k.lstrip("/")).upper() not in norm}
        ok = verify(a.out, dict(exp, **moved, **new), written)
        print(f"{a.out} : sha1 {sha1(a.out)}")
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
