#!/usr/bin/env python3
"""Build a GD-ROM image (GDI) from the Enhancement Pack CDI (phase 149, docs/dc/254-gdi-1.md).

The Dreamcast (Flycast, or a drive emulator such as GDEMU) takes GDI images: a text file `disc.gdi`
and one file per track. A GD-ROM has a low density area (track 1, data, LBA 0; track 2, audio) and a
high density area from LBA 45000 to 549150 (504 150 sectors, ~1 GB). The game is in track 3, which
starts at LBA 45000 with IP.BIN (16 sectors); its ISO9660 extents are absolute LBAs (base 45000).
Every 3-track GDI of the machine (PSO Ver.2 PAL, Shenmue II, Skies of Arcadia, Sonic Adventure 1/2)
has a track03.bin of exactly 504 150 sectors (measured).

What the tool writes (DIR/disc.gdi, track01.bin, track02.raw, track03.bin, SHA1SUMS):
  track 1   300 Mode 1 sectors (2352 bytes), a small ISO9660 with one text file;
  track 2   300 audio sectors of silence (LBA 450, after the 150-sector pregap);
  track 3   Mode 1 sectors from LBA 45000: IP.BIN (adapted, see below), then a rebuilt ISO9660 (PVD,
            path tables, every directory of the CDI's session 2 ISO, then the files of both sessions:
            those of the session 1 track, named by the session 2 ISO, and those of the game track);
            extents shared by several names in the CDI (film: five names) stay shared. Zero sectors
            up to LBA 549150 (or only to the last used sector with --compact). Data stop at 549000: the
            eight 3-track GD-ROM dumps of the machine leave the last 150 sectors unused. --at-end puts the files at
            the end of the area (548999), like Sega's discs; by default they follow the directories.

GD-ROM fixes (measured, docs/254 §2; --no-gd-fix keeps the CDI bytes):
  IP.BIN   the word at +0x6004 (jump at the end of the bootstrap) leads to a routine at +0x61A0 that
           re-scrambles 1ST_READ.BIN in RAM (MIL-CD boot of a CD-R with an unscrambled file) and
           patches the BIOS work area: AC00E1A0 -> AC010000 (value of the PAL GD-ROM); entries of
           tracks 22..48 of the TOC (+0x150..+0x1BB) hold stray bytes: set to FFFFFFFF as on the
           GD-ROM; the lead-out of the TOC follows the track (unchanged when full size).
  gdFs     the CD-R "binhack": gdg_fs_pvd (FAD of the volume descriptor read by gdFs at mount) is
           0x19ACE (105166) instead of 0xB06E (45166) in six programs; MAIGO.BIN also reads the track
           start 0x19ABE instead of 0xB05E. Set back to the GD-ROM values (DP_ADDRESS.JPN: XOR 0010241C).
1ST_READ.BIN is not scrambled in the CDI (valid SH-4 code from its first byte, readable strings), so it
is written as is (a GD-ROM boot does not descramble). `scramble()` / `descramble()` implement the
MIL-CD format anyway (round trip checked by `selftest`).

Checks (always run after a build, or by `check`): disc.gdi and track sizes; every sector of tracks 1 and 3
(sync, MSF header, mode, EDC, ECC); the ISO of track 3 walked again; every file equal (sha1) to its
source in the CDI or to its replacement, with the GD-ROM fixes as the only differences; shared extents
still shared; free sectors of the high density area.

Usage:
  python3 -I tools/dc/gdi_build.py info  --cdi IN.cdi
  python3 -I tools/dc/gdi_build.py build --cdi IN.cdi --out DIR [--replace NAME=PATH] [--add /DIR/NAME=PATH]
                                     [--free-dummy] [--sfd-keep N] [--compact] [--no-gd-fix]
  python3 -I tools/dc/gdi_build.py check DIR/disc.gdi [--cdi IN.cdi]
  python3 -I tools/dc/gdi_build.py selftest
API (build tools): build(cdi, out_dir, replace={name: bytes}, add={"/DIR/NAME": bytes}, space=None)
and GdiIso(path) (same reading interface as cdi_iso.CdiIso: files, find, read_file, free_tail).

The image contains the game: keep it out of the repository.
"""
import argparse
import hashlib
import importlib.util
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EP2 = os.path.dirname(os.path.dirname(HERE))  # pso-v2-ep2
ROOT = os.path.realpath(os.path.join(EP2, "decomp"))  # pso-v2-decomp (lien decomp/)


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


cdi_iso = _load("cdi_iso")

RAW = 2352
DATA = 2048
HD_LBA = 45000                 # first LBA of the high density area (track 3)
HD_END = 549150                # first LBA after it (measured: every 3-track GDI of the machine)
HD_DATA_END = 549000           # the last 150 sectors stay unused (measured: 8 GD-ROM dumps end their data at 548999)
T1_SECTORS = 300               # track 1 (data, LBA 0)
T2_LBA = 450                   # track 2 (audio) after the 150-sector pregap
T2_SECTORS = 300
IP_SECTORS = 16
XOR_KEY = 0x0010241C           # DP_ADDRESS.JPN, word XOR (docs/15)
LOAD = 0x8C010000
GD_PVD_ADDR = 0x8C403CE8       # gdg_fs_pvd in the game (symbols/globals.csv)
PVD_CDI, PVD_GD = 0x19ACE, 0xB06E          # FAD of the PVD: 105000+150+16 (CD-R), 45000+150+16 (GD-ROM)
TRK_CDI, TRK_GD = 0x19ABE, 0xB05E          # FAD of the data track start
# (path, offset, CD-R value, GD-ROM value, what): measured against the PAL GD-ROM for 1ST_READ.BIN,
# MAIGO.BIN and SG_DPLDR.BIN (same files, only these words and region bytes differ); same Shinobi
# variable in 2_DP.BIN, FM_UTL.BIN and the game (gdg_fs_pvd, next word gdg_fs_def_tmode = 1).
GD_WORDS = [
    ("/1ST_READ.BIN", 0x24CE0, PVD_CDI, PVD_GD, "gdg_fs_pvd du chargeur"),
    ("/2_DP.BIN", 0x28C9D0, PVD_CDI, PVD_GD, "gdg_fs_pvd de Dream Passport"),
    ("/BROADBAND/FM_UTL.BIN", 0x6A2D0, PVD_CDI, PVD_GD, "gdg_fs_pvd de l'utilitaire du BBA"),
    ("/MAIGO.BIN", 0x1404, TRK_CDI, TRK_GD, "début de la piste de données"),
    ("/MAIGO.BIN", 0x1410, PVD_CDI, PVD_GD, "gdg_fs_pvd"),
    ("/SG_DPLDR.BIN", 0x1200, PVD_CDI, PVD_GD, "gdg_fs_pvd du lanceur"),
    ("/DP_ADDRESS.JPN", GD_PVD_ADDR - LOAD, PVD_CDI ^ XOR_KEY, PVD_GD ^ XOR_KEY, "gdg_fs_pvd du jeu (XOR 0010241C)"),
]
IP_BOOT = 0x6004               # IP.BIN: address called at the end of the bootstrap
IP_BOOT_CDI, IP_BOOT_GD = 0xAC00E1A0, 0xAC010000
IP_TOC = 0x100                 # "TOC1" tag; TOC of the high density area as the drive gives it: 99 entries
IP_TOC_ENT = 0xFC              # (entry i = track i+1, so track 3 at +0x104), first +0x288, last +0x28C, lead-out +0x290


# ---- CD-ROM Mode 1 sectors (ECMA-130), vectorised ----------------------------------------------------
_EDC = np.zeros(256, np.uint32)
for _i in range(256):
    _e = _i
    for _ in range(8):
        _e = (_e >> 1) ^ (0xD8018001 if _e & 1 else 0)
    _EDC[_i] = _e
_F = np.zeros(256, np.uint8)
_B = np.zeros(256, np.uint8)
for _i in range(256):
    _j = (_i << 1) ^ (0x11D if _i & 0x80 else 0)
    _F[_i] = _j & 0xFF
    _B[_i ^ (_j & 0xFF)] = _i


def _ecc_index(mc, mn, mult, inc):
    size = mc * mn
    idx = np.zeros((mc, mn), np.int64)
    for major in range(mc):
        k = (major >> 1) * mult + (major & 1)
        for minor in range(mn):
            idx[major, minor] = k
            k += inc
            if k >= size:
                k -= size
    return idx


_PIDX = _ecc_index(86, 24, 2, 86)
_QIDX = _ecc_index(52, 43, 86, 88)
SYNC = bytes([0] + [0xFF] * 10 + [0])


def _ecc(buf, idx):
    n, mc = buf.shape[0], idx.shape[0]
    a = np.zeros((n, mc), np.uint8)
    b = np.zeros((n, mc), np.uint8)
    for minor in range(idx.shape[1]):
        t = buf[:, idx[:, minor]]
        a ^= t
        b ^= t
        a = _F[a]
    a = _B[_F[a] ^ b]
    return np.concatenate([a, a ^ b], axis=1)


def _bcd(v):
    return (v // 10) * 16 + v % 10


def msf(lba):
    f = lba + 150
    return bytes([_bcd(f // 4500), _bcd(f // 75 % 60), _bcd(f % 75)])


def mode1(lba0, data):
    """data: (N, 2048) uint8 of the sectors LBA lba0.. ; returns (N, 2352) uint8 raw Mode 1 sectors."""
    n = data.shape[0]
    raw = np.zeros((n, RAW), np.uint8)
    raw[:, :12] = np.frombuffer(SYNC, np.uint8)
    hdr = np.frombuffer(b"".join(msf(lba0 + i) + b"\x01" for i in range(n)), np.uint8).reshape(n, 4)
    raw[:, 12:16] = hdr
    raw[:, 16:2064] = data
    e = np.zeros(n, np.uint32)
    for col in range(2064):
        e = (e >> 8) ^ _EDC[(e ^ raw[:, col]) & 0xFF]
    raw[:, 2064:2068] = e.astype("<u4").view(np.uint8).reshape(n, 4)
    p = _ecc(raw[:, 12:2076], _PIDX)
    raw[:, 2076:2248] = p
    raw[:, 2248:2352] = _ecc(raw[:, 12:2248], _QIDX)
    return raw


def check_sectors(raw, lba0):
    """raw: (N, 2352) of Mode 1 sectors read back; returns the list of bad LBAs."""
    good = mode1(lba0, raw[:, 16:2064])
    bad = np.nonzero((good != raw).any(axis=1))[0]
    return [lba0 + int(i) for i in bad]


# ---- MIL-CD scrambling of 1ST_READ.BIN (boot of a CD, not of a GD-ROM) -----------------------------------
def _milcd_order(size):
    """Yield (offset, length) of the slices in the order of the scrambled file (KOS scramble.c)."""
    seed = size & 0xFFFF

    def rnd():
        nonlocal seed
        seed = (seed * 2109 + 9273) & 0x7FFF
        return (seed + 0xC000) & 0xFFFF
    pos, left, chunk = 0, size, 0x200000
    while chunk >= 32:
        while left >= chunk:
            n = chunk // 32
            idx = list(range(n))
            for i in range(n - 1, -1, -1):
                x = (rnd() * i) >> 16
                idx[i], idx[x] = idx[x], idx[i]
                yield pos + 32 * idx[i], 32
            left -= chunk
            pos += chunk
        chunk >>= 1
    if left:
        yield pos, left


def descramble(blob):
    out = bytearray(len(blob))
    i = 0
    for o, n in _milcd_order(len(blob)):
        out[o:o + n] = blob[i:i + n]
        i += n
    return bytes(out)


def scramble(blob):
    return b"".join(blob[o:o + n] for o, n in _milcd_order(len(blob)))


def is_clear_sh4(blob):
    """1ST_READ.BIN in clear: starts like the program stubs of the disc (nops, mov.l, jmp)."""
    return blob[:2] == b"\x09\x00" or blob[:4] == b"\x09\x00\x09\x00"


# ---- GD-ROM fixes ---------------------------------------------------------------------------------------
def _norm(name):
    return ("/" + name.lstrip("/")).upper()


def gd_fix_file(path, blob, strict=True):
    """Apply the GD-ROM words of GD_WORDS to the file PATH. Returns (bytes, [notes])."""
    notes = []
    out = None
    for p, off, cdi, gd, what in GD_WORDS:
        if _norm(p) != _norm(path):
            continue
        if off + 4 > len(blob):
            raise SystemExit(f"{p} : {len(blob)} octets, mot GD-ROM en +0x{off:X} hors du fichier")
        cur = struct.unpack_from("<I", blob, off)[0]
        if cur == gd:
            notes.append(f"{p} +0x{off:X} : déjà {gd:08X} ({what})")
            continue
        if cur != cdi:
            if strict:
                raise SystemExit(f"{p} +0x{off:X} : {cur:08X}, attendu {cdi:08X} (CD-R) ou {gd:08X} (GD-ROM)")
            notes.append(f"{p} +0x{off:X} : {cur:08X} inattendu, laissé")
            continue
        out = bytearray(blob) if out is None else out
        struct.pack_into("<I", out, off, gd)
        notes.append(f"{p} +0x{off:X} : {cdi:08X} -> {gd:08X} ({what})")
    return (bytes(out) if out is not None else blob), notes


def gd_fix_ip(ip, end_lba):
    """IP.BIN for a GD-ROM boot (see the module docstring). Returns (bytes, [notes])."""
    if ip[:16] != b"SEGA SEGAKATANA " or ip[IP_TOC:IP_TOC + 4] != b"TOC1":
        raise SystemExit("IP.BIN : en-tête SEGA SEGAKATANA ou TOC1 absent")
    ip = bytearray(ip)
    notes = []
    w = struct.unpack_from("<I", ip, IP_BOOT)[0]
    if w == IP_BOOT_CDI:
        if not any(ip[0x61A0:0x63F0]):
            raise SystemExit("IP.BIN : routine de +0x61A0 absente")
        struct.pack_into("<I", ip, IP_BOOT, IP_BOOT_GD)
        notes.append(f"IP.BIN +0x{IP_BOOT:X} : {IP_BOOT_CDI:08X} -> {IP_BOOT_GD:08X} (saut vers 1ST_READ.BIN, sans "
                     f"la routine de +0x61A0 qui rebrouille le fichier pour un CD-R)")
    elif w != IP_BOOT_GD:
        raise SystemExit(f"IP.BIN +0x{IP_BOOT:X} : {w:08X} inattendu")
    stray = 0
    for i in range(3, 99):
        o = IP_TOC_ENT + 4 * i
        if struct.unpack_from("<I", ip, o)[0] != 0xFFFFFFFF:
            struct.pack_into("<I", ip, o, 0xFFFFFFFF)
            stray += 1
    if stray:
        notes.append(f"IP.BIN TOC : {stray} entrées de piste parasites -> FFFFFFFF")
    first, last, lead = struct.unpack_from("<3I", ip, IP_TOC_ENT + 4 * 99)
    t3 = struct.unpack_from("<I", ip, IP_TOC_ENT + 8)[0]
    if t3 != 0x41000000 | (HD_LBA + 150) or first >> 16 != 0x4103 or last >> 16 != 0x4103:
        raise SystemExit(f"IP.BIN TOC : piste {t3:08X}, première {first:08X}, dernière {last:08X} inattendues")
    want = 0x41000000 | (end_lba + 150)
    if lead != want:
        struct.pack_into("<I", ip, IP_TOC_ENT + 4 * 101, want)
        notes.append(f"IP.BIN TOC : fin {lead:08X} -> {want:08X} (piste 3 courte)")
    return bytes(ip), notes


# ---- ISO9660 ---------------------------------------------------------------------------------------------
def _iso_key(ident):
    """ISO9660 9.3 order: name, then extension (padded with spaces), then version (descending)."""
    s = ident.decode("ascii")
    base, _, ver = s.partition(";")
    name, _, ext = base.partition(".")
    return (name.ljust(64), ext.ljust(64), -int(ver or 0))


def dir_record(ident, lba, size, date, flags):
    n = len(ident)
    rec = bytearray(33 + n + (1 if n % 2 == 0 else 0))
    rec[0] = len(rec)
    struct.pack_into("<I", rec, 2, lba)
    struct.pack_into(">I", rec, 6, lba)
    struct.pack_into("<I", rec, 10, size)
    struct.pack_into(">I", rec, 14, size)
    rec[18:25] = date
    rec[25] = flags
    struct.pack_into("<H", rec, 28, 1)
    struct.pack_into(">H", rec, 30, 1)
    rec[32] = n
    rec[33:33 + n] = ident
    return bytes(rec)


def read_tree(read, root_lba, root_size):
    """Directories of an ISO9660 volume. read(lba) -> 2048 bytes. Returns {"/D/": dict(lba, size, self, parent,
    entries=[dict(ident, name, dir, lba, size, date, flags)])} in walk order."""
    tree = {}

    def walk(lba, size, path):
        d = dict(lba=lba, size=size, self=None, parent=None, entries=[])
        tree[path] = d
        for k in range((size + DATA - 1) // DATA):
            s = read(lba + k)
            i = 0
            while i < DATA and s[i]:
                n = s[i]
                e = s[i:i + n]
                ident = e[33:33 + e[32]]
                rec = dict(ident=ident, lba=struct.unpack_from("<I", e, 2)[0], size=struct.unpack_from("<I", e, 10)[0],
                           date=e[18:25], flags=e[25], dir=bool(e[25] & 2))
                if ident == b"\0":
                    d["self"] = rec
                elif ident == b"\1":
                    d["parent"] = rec
                else:
                    rec["name"] = ident.decode("ascii").split(";")[0]
                    d["entries"].append(rec)
                i += n
        for rec in d["entries"]:
            if rec["dir"]:
                walk(rec["lba"], rec["size"], path + rec["name"] + "/")
    walk(root_lba, root_size, "/")
    return tree


def _sectors(n):
    return (n + DATA - 1) // DATA


class Layout:
    """The rebuilt ISO of track 3: directories, path tables, extents."""

    def __init__(self, tree, files, pvd, term):
        # tree: {"/D/": dict(self date, entries...)} ; files: {"/D/NAME": dict(ident, date, flags, group)}
        self.tree, self.files, self.pvd0, self.term = tree, files, pvd, term
        # path table order: by level, parent number, name
        dirs = ["/"]
        number = {"/": 1}
        level = ["/"]
        while level:
            nxt = []
            for parent in level:
                subs = sorted((p for p in tree if p != "/" and p[:p.rstrip("/").rfind("/") + 1] == parent),
                              key=lambda p: _iso_key(p.rstrip("/").rsplit("/", 1)[1].encode()))
                for p in subs:
                    number[p] = len(dirs) + 1
                    dirs.append(p)
                nxt += subs
            level = nxt
        self.dirs, self.number = dirs, number

    def children(self, d):
        out = []
        for p in self.tree:
            if p != d and p.startswith(d) and p[len(d):].count("/") == 1:
                out.append((self.tree[p]["ident"], True, p))
        for p, f in self.files.items():
            if p.startswith(d) and "/" not in p[len(d):]:
                out.append((f["ident"], False, p))
        return sorted(out, key=lambda x: _iso_key(x[0]))

    def plan(self, groups, at_end=False):
        """groups: [(key, bytes size)] in disc order. Returns the last used LBA + 1. at_end: the files end at
        549000, like the GD-ROMs pressed by Sega (outer edge of the disc), the free sectors are before them."""
        pt = b"".join(self._pt_entry(d, 0, "<") for d in self.dirs)
        self.pt_size = len(pt)
        lba = HD_LBA + IP_SECTORS + 2
        self.pt_l = lba
        lba += _sectors(self.pt_size)
        self.pt_m = lba
        lba += _sectors(self.pt_size)
        self.dir_size = {}
        for d in self.dirs:
            sec, used = 1, 34 + 34
            for ident, _isdir, _p in self.children(d):
                n = 33 + len(ident) + (1 if len(ident) % 2 == 0 else 0)
                if used + n > DATA:
                    sec, used = sec + 1, 0
                used += n
            self.dir_size[d] = sec * DATA
        self.dir_lba = {}
        for d in self.dirs:
            self.dir_lba[d] = lba
            lba += self.dir_size[d] // DATA
        self.meta_end = lba
        if at_end:
            lba = max(lba, HD_DATA_END - sum(_sectors(size) for _k, size in groups))
        self.files_start = lba
        self.extent = {}
        for key, size in groups:
            self.extent[key] = lba
            lba += _sectors(size)
        return lba

    def _pt_entry(self, d, lba, order):
        name = b"\0" if d == "/" else d.rstrip("/").rsplit("/", 1)[1].encode()
        parent = 1 if d == "/" else self.number[d[:d.rstrip("/").rfind("/") + 1]]
        e = bytes([len(name), 0]) + struct.pack(order + "I", lba) + struct.pack(order + "H", parent) + name
        return e + (b"\0" if len(name) % 2 else b"")

    def meta(self, size_of, end):
        """{lba: 2048 bytes} of the PVD, terminator, path tables and directories."""
        out = {}
        pvd = bytearray(self.pvd0)
        struct.pack_into("<I", pvd, 80, end - HD_LBA)
        struct.pack_into(">I", pvd, 84, end - HD_LBA)
        struct.pack_into("<I", pvd, 132, self.pt_size)
        struct.pack_into(">I", pvd, 136, self.pt_size)
        struct.pack_into("<I", pvd, 140, self.pt_l)
        struct.pack_into("<I", pvd, 144, 0)
        struct.pack_into(">I", pvd, 148, self.pt_m)
        struct.pack_into(">I", pvd, 152, 0)
        root = self.tree["/"]["self"]
        pvd[156:190] = dir_record(b"\0", self.dir_lba["/"], self.dir_size["/"], root["date"], 2)
        out[HD_LBA + IP_SECTORS] = bytes(pvd)
        out[HD_LBA + IP_SECTORS + 1] = self.term
        for start, order in ((self.pt_l, "<"), (self.pt_m, ">")):
            pt = b"".join(self._pt_entry(d, self.dir_lba[d], order) for d in self.dirs)
            pt += bytes(_sectors(len(pt)) * DATA - len(pt))
            for j in range(len(pt) // DATA):
                out[start + j] = pt[j * DATA:(j + 1) * DATA]
        for d in self.dirs:
            t = self.tree[d]
            par = d[:d.rstrip("/").rfind("/") + 1] if d != "/" else "/"
            recs = [dir_record(b"\0", self.dir_lba[d], self.dir_size[d], t["self"]["date"], 2),
                    dir_record(b"\1", self.dir_lba[par], self.dir_size[par], (t["parent"] or t["self"])["date"], 2)]
            for ident, isdir, p in self.children(d):
                if isdir:
                    recs.append(dir_record(ident, self.dir_lba[p], self.dir_size[p], self.tree[p]["self"]["date"],
                                           self.tree[p]["flags"]))
                else:
                    f = self.files[p]
                    recs.append(dir_record(ident, self.extent[f["group"]], size_of[f["group"]], f["date"], f["flags"]))
            secs, cur = [], b""
            for r in recs:
                if len(cur) + len(r) > DATA:
                    secs.append(cur)
                    cur = b""
                cur += r
            secs.append(cur)
            assert len(secs) * DATA == self.dir_size[d]
            for j, s in enumerate(secs):
                out[self.dir_lba[d] + j] = s + bytes(DATA - len(s))
        return out


# ---- output ----------------------------------------------------------------------------------------------
class TrackWriter:
    """Writes Mode 1 sectors (or audio) to a track file, by batches, with a running sha1."""

    def __init__(self, path, lba0, audio=False, batch=4096):
        self.f = open(path, "wb")
        self.lba = lba0
        self.audio = audio
        self.batch = batch
        self.buf = bytearray()
        self.h = hashlib.sha1()
        self.count = 0

    def put(self, data):
        assert len(data) % DATA == 0
        self.buf += data
        if len(self.buf) >= self.batch * DATA:
            self._flush()

    def zeros(self, n):
        while n:
            k = min(n, self.batch)
            self.put(bytes(k * DATA))
            n -= k

    def _flush(self):
        whole = np.frombuffer(bytes(self.buf), np.uint8).reshape(-1, DATA)
        for k in range(0, whole.shape[0], self.batch):
            arr = whole[k:k + self.batch]
            raw = mode1(self.lba, arr).tobytes()
            self.f.write(raw)
            self.h.update(raw)
            self.lba += arr.shape[0]
            self.count += arr.shape[0]
        self.buf = bytearray()

    def close(self):
        self._flush()
        self.f.close()
        return self.h.hexdigest()


def _track1(volume_id, date):
    """A small ISO9660 for the low density data track (one text file)."""
    text = (b"Phantasy Star Online Ver.2 - Enhancement Pack\r\n"
            b"GD-ROM image rebuilt by tools/gdi_build.py (pso-v2-decomp, phase 149).\r\n"
            b"This is a Dreamcast disc. The game is in the high density area (track 3).\r\n")
    sec = {}
    pvd = bytearray(DATA)
    pvd[0:8] = b"\x01CD001\x01\x00"
    pvd[8:40] = b"SEGA SEGAKATANA".ljust(32)
    pvd[40:72] = volume_id[:32].ljust(32)
    for o, v in ((80, T1_SECTORS),):
        struct.pack_into("<I", pvd, o, v)
        struct.pack_into(">I", pvd, o + 4, v)
    struct.pack_into("<H", pvd, 120, 1)
    struct.pack_into(">H", pvd, 122, 1)
    struct.pack_into("<H", pvd, 124, 1)
    struct.pack_into(">H", pvd, 126, 1)
    struct.pack_into("<H", pvd, 128, DATA)
    struct.pack_into(">H", pvd, 130, DATA)
    pt_l = bytes([1, 0]) + struct.pack("<I", 20) + struct.pack("<H", 1) + b"\0\0"
    pt_m = bytes([1, 0]) + struct.pack(">I", 20) + struct.pack(">H", 1) + b"\0\0"
    struct.pack_into("<I", pvd, 132, len(pt_l))
    struct.pack_into(">I", pvd, 136, len(pt_l))
    struct.pack_into("<I", pvd, 140, 18)
    struct.pack_into(">I", pvd, 148, 19)
    pvd[156:190] = dir_record(b"\0", 20, DATA, date, 2)
    for o, n in ((190, 128), (318, 128), (446, 128), (574, 128), (702, 37), (739, 37), (776, 37)):
        pvd[o:o + n] = b" " * n
    stamp = b"0000000000000000\0"
    for o in (813, 830, 847, 864):
        pvd[o:o + 17] = stamp
    pvd[881] = 1
    sec[16] = bytes(pvd)
    sec[17] = b"\xffCD001\x01" + bytes(DATA - 7)
    sec[18] = pt_l + bytes(DATA - len(pt_l))
    sec[19] = pt_m + bytes(DATA - len(pt_m))
    d = (dir_record(b"\0", 20, DATA, date, 2) + dir_record(b"\1", 20, DATA, date, 2)
         + dir_record(b"README.TXT;1", 21, len(text), date, 0))
    sec[20] = d + bytes(DATA - len(d))
    sec[21] = text + bytes(DATA - len(text))
    return b"".join(sec.get(i, bytes(DATA)) for i in range(T1_SECTORS)), text


def _check_out_dir(out):
    out = os.path.abspath(os.path.expanduser(out))
    if (out + os.sep).startswith(EP2 + os.sep) or (out + os.sep).startswith(ROOT + os.sep):
        raise SystemExit(f"{out} : l'image contient le jeu, la garder hors du dépôt")
    os.makedirs(out, exist_ok=True)
    return out


def build(cdi, out, replace=None, add=None, space=None, compact=False, gd_fix=True, at_end=False, say=print):
    """Write DIR/disc.gdi and its tracks from the CDI (path or CdiIso) with the replaced and added files.
    space: {"dummy": bool, "sfd_keep": N} as tools/dc/cdi_iso.py (optional; not needed for room on a GD-ROM).
    Returns a dict (gdi path, sums, free sectors, expected {path: sha1}, notes)."""
    iso = cdi if hasattr(cdi, "files") else cdi_iso.CdiIso(os.path.expanduser(cdi))
    out = _check_out_dir(out)
    replace = {iso.find(k): v for k, v in (replace or {}).items()}
    add = dict(add or {})
    notes = []
    space = space or {}
    if space.get("low") or space.get("move"):
        notes.append("--low/--move : sans objet pour un GD-ROM (toute la zone haute densité est une piste), ignorés")
    # 1. directory tree of the session 2 ISO (it names the files of both sessions)
    tree = read_tree(iso.data, *iso.root)
    for d, t in tree.items():
        t["ident"] = (d.rstrip("/").rsplit("/", 1)[1].encode() if d != "/" else b"\0")
        t["flags"] = 2
    files, src_order = {}, []
    for d, t in tree.items():
        for e in t["entries"]:
            if not e["dir"]:
                p = d + e["name"]
                files[p] = dict(ident=e["ident"], date=e["date"], flags=e["flags"], src=(e["lba"], e["size"]))
                src_order.append(p)
    if set(files) != set(iso.files):
        raise SystemExit("arborescence relue différente de celle de cdi_iso")
    # 2. room options of phase 147 (same content as tools/dc/cdi_iso.py would write)
    if space.get("dummy"):
        p = iso.find(cdi_iso.DUMMY)
        first = iso.data(files[p]["src"][0])
        if files[p]["src"][1] > DATA:
            if not first.startswith(b"Do NOT remove"):
                raise SystemExit(f"{cdi_iso.DUMMY} : contenu inattendu")
            replace[p] = first
            notes.append(f"{p} : {files[p]['src'][1]} -> {DATA} octets (--free-dummy)")
    if space.get("sfd_keep"):
        p0 = iso.find(cdi_iso.FILM)
        lba = files[p0]["src"][0]
        film_names = sorted(p for p in files if files[p]["src"][0] == lba and p.upper().endswith(".SFD"))
        film = iso.read_file(p0)
        mini = film if len(film) <= space["sfd_keep"] * DATA else cdi_iso.sfd_mini(film, space["sfd_keep"])
        for p in film_names:
            replace[p] = mini
        jp = iso.find("DP_ADDRESS.JPN")
        jpn2, old = cdi_iso.patch_film_sizes(replace.get(jp) or iso.read_file(jp), len(mini))
        replace[jp] = jpn2
        notes.append(f"film : {len(film)} -> {len(mini)} octets pour {len(film_names)} noms ; DP_ADDRESS.JPN : "
                     f"tailles attendues {old} -> {len(mini)} (--sfd-keep)")
    # 3. added files (new directories allowed: the ISO is rebuilt)
    for full, blob in add.items():
        d, _, name = ("/" + full.lstrip("/")).upper().rpartition("/")
        if not (1 <= len(name) <= 30) or not all(c.isalnum() or c in "_." for c in name) or name.count(".") > 1:
            raise SystemExit(f"{full} : nom ISO9660 invalide")
        if any(p.upper() == (d + "/" + name) for p in files):
            raise SystemExit(f"{full} : existe déjà (utiliser replace)")
        parts = [x for x in d.split("/") if x]
        cur = "/"
        for x in parts:
            nxt = cur + x + "/"
            hit = [q for q in tree if q.upper() == nxt.upper()]
            if hit:
                nxt = hit[0]
            else:
                tree[nxt] = dict(self=dict(date=tree[cur]["self"]["date"]), parent=tree[cur]["self"], entries=[],
                                 ident=x.encode(), flags=2)
                notes.append(f"{nxt} : répertoire ajouté")
            cur = nxt
        p = cur + name
        sib = [files[q] for q in files if q.startswith(cur) and "/" not in q[len(cur):]]
        files[p] = dict(ident=(name + ";1").encode(), date=(sib[0]["date"] if sib else tree[cur]["self"]["date"]),
                        flags=0, src=None)
        replace[p] = blob
    # 4. contents and extent groups: names sharing an extent of the CDI stay together; a replaced name
    # leaves its group; replaced names of the same source group with equal bytes share again (film)
    content = {}
    for p, f in files.items():
        if p in replace:
            blob = replace[p]
            if gd_fix:
                blob, n = gd_fix_file(p, blob)
                notes += n
            f["group"] = ("new", f["src"], hashlib.sha1(blob).hexdigest()) if f["src"] else ("new", p)
            content[f["group"]] = blob
        else:
            fixed = gd_fix and any(_norm(q) == _norm(p) for q, *_ in GD_WORDS)
            if fixed:
                blob, n = gd_fix_file(p, iso.read_file(p))
                notes += n
                f["group"] = ("fix", p)
                content[f["group"]] = blob
            else:
                f["group"] = ("cdi",) + f["src"]
    size_of = {f["group"]: (len(content[f["group"]]) if f["group"] in content else f["src"][1]) for f in files.values()}
    # disc order: the order of the CDI (track 1, then the game track), new extents at their source place,
    # added files at the end
    pos = {}
    for p in sorted(files, key=lambda q: (files[q]["src"] or (1 << 40, 0))[0]):
        g = files[p]["group"]
        if g not in pos:
            pos[g] = len(pos)
    groups = sorted(pos, key=pos.get)
    # 5. layout
    pvd = iso.data(iso.pvd_lba)
    term = iso.data(iso.pvd_lba + 1)
    if term[0] != 0xFF:
        raise SystemExit("descripteur après le PVD autre que le terminateur : non pris en charge")
    lay = Layout(tree, files, pvd, term)
    used_end = lay.plan([(g, size_of[g]) for g in groups], at_end and not compact)
    if used_end > HD_DATA_END:
        raise SystemExit(f"zone haute densité pleine : {used_end - HD_LBA} secteurs > {HD_DATA_END - HD_LBA} "
                         f"(LBA {HD_LBA}..{HD_DATA_END - 1})")
    end = used_end if compact else HD_END
    meta = lay.meta(size_of, end)
    ip0 = iso.data(iso.base, IP_SECTORS)
    ip, n = gd_fix_ip(ip0, end) if gd_fix else (ip0, [])
    notes = n + notes
    # 6. tracks
    say(f"GDI : {out}")
    t1, _text = _track1(pvd[40:72].rstrip(), tree["/"]["self"]["date"])
    w1 = TrackWriter(os.path.join(out, "track01.bin"), 0)
    w1.put(t1)
    sums = {"track01.bin": w1.close()}
    audio = bytes(T2_SECTORS * RAW)
    open(os.path.join(out, "track02.raw"), "wb").write(audio)
    sums["track02.raw"] = hashlib.sha1(audio).hexdigest()
    w3 = TrackWriter(os.path.join(out, "track03.bin"), HD_LBA)
    w3.put(ip)
    lba = HD_LBA + IP_SECTORS
    while lba in meta:
        w3.put(meta[lba])
        lba += 1
    w3.zeros(lay.files_start - lba)
    lba = lay.files_start
    expected = {}
    members = {}
    for p, f in files.items():
        members.setdefault(f["group"], []).append(p)
    for g in groups:
        assert lay.extent[g] == lba, (g, lay.extent[g], lba)
        n = _sectors(size_of[g])
        if g in content:
            blob = content[g]
            w3.put(blob + bytes(n * DATA - len(blob)))
            h = hashlib.sha1(blob).hexdigest()
        else:
            h = hashlib.sha1()
            src, size = g[1], g[2]
            step = 4096
            for k in range(0, n, step):
                m = min(step, n - k)
                chunk = iso.data(src + k, m)
                w3.put(chunk)
                h.update(chunk[:max(0, min(m * DATA, size - k * DATA))])
            h = h.hexdigest()
        for p in members[g]:
            expected[p] = h
        lba += n
    w3.zeros(end - lba)
    sums["track03.bin"] = w3.close()
    gdi = os.path.join(out, "disc.gdi")
    with open(gdi, "w", newline="") as fo:
        fo.write(f"3\r\n1 0 4 {RAW} track01.bin 0\r\n2 {T2_LBA} 0 {RAW} track02.raw 0\r\n"
                 f"3 {HD_LBA} 4 {RAW} track03.bin 0\r\n")
    sums["disc.gdi"] = hashlib.sha1(open(gdi, "rb").read()).hexdigest()
    with open(os.path.join(out, "SHA1SUMS"), "w") as fo:
        for k in ("disc.gdi", "track01.bin", "track02.raw", "track03.bin"):
            fo.write(f"{sums[k]}  {k}\n")
    free = HD_DATA_END - used_end + lay.files_start - lay.meta_end
    shared = sum(1 for g in groups if len(members[g]) > 1)
    for s in notes:
        say("  " + s)
    say(f"  piste 3 : {len(lay.dirs)} répertoires, {len(files)} fichiers, {len(groups)} étendues ({shared} partagées) ; "
        f"{lay.meta_end - HD_LBA + used_end - lay.files_start} secteurs utilisés (IP.BIN, ISO {HD_LBA + IP_SECTORS}.."
        f"{lay.meta_end - 1}, fichiers {lay.files_start}..{used_end - 1}), fin de piste {end}")
    hole = (f"{lay.meta_end}..{lay.files_start - 1}" if lay.files_start > lay.meta_end
            else f"{used_end}..{HD_DATA_END - 1}")
    say(f"  place libre de la zone haute densité : {free} secteurs ({free * DATA} octets, {free * DATA / 1e6:.1f} Mo), "
        f"{hole} (les 150 derniers, {HD_DATA_END}..{HD_END - 1}, restent vides comme sur les GD-ROM)")
    for k in ("disc.gdi", "track01.bin", "track02.raw", "track03.bin"):
        say(f"  {k} : {os.path.getsize(os.path.join(out, k))} octets, sha1 {sums[k]}")
    return dict(gdi=gdi, sums=sums, free=free, used_end=used_end, end=end, expected=expected, notes=notes,
                replace=replace, gd_fix=gd_fix)


# ---- reading back ----------------------------------------------------------------------------------------
def parse_gdi(path):
    lines = [l.split() for l in open(path).read().splitlines() if l.strip()]
    n = int(lines[0][0])
    tracks = []
    for l in lines[1:1 + n]:
        tracks.append(dict(no=int(l[0]), lba=int(l[1]), type=int(l[2]), sector=int(l[3]), file=l[4],
                           offset=int(l[5])))
    if len(tracks) != n:
        raise SystemExit(f"{path} : {len(tracks)} pistes au lieu de {n}")
    return tracks


class GdiIso:
    """ISO9660 of the high density data track of a GDI (track starting at LBA 45000), with the reading
    interface of cdi_iso.CdiIso (files, dirs, dir_paths, find, read_file, data, used, free_tail)."""

    def __init__(self, path):
        if os.path.isdir(path):
            path = os.path.join(path, "disc.gdi")
        self.path = path
        self.tracks = parse_gdi(path)
        t = [x for x in self.tracks if x["lba"] == HD_LBA and x["type"] == 4]
        if len(t) != 1 or t[0]["sector"] != RAW:
            raise SystemExit(f"{path} : piste de données en LBA {HD_LBA} (2352 octets) absente")
        self.track = t[0]
        tp = os.path.join(os.path.dirname(path), t[0]["file"])
        self.f = open(tp, "rb")
        self.base = HD_LBA
        self.end = HD_LBA + os.path.getsize(tp) // RAW
        pvd = self.data(self.base + 16)
        if pvd[:6] != b"\x01CD001":
            raise SystemExit("PVD absent au secteur 16 de la piste 3")
        self.pvd_lba = self.base + 16
        self.volume_space = struct.unpack_from("<I", pvd, 80)[0]
        self.pt_size = struct.unpack_from("<I", pvd, 132)[0]
        self.pt_l = struct.unpack_from("<I", pvd, 140)[0]
        self.pt_m = struct.unpack_from(">I", pvd, 148)[0]
        root = pvd[156:190]
        self.root = (struct.unpack_from("<I", root, 2)[0], struct.unpack_from("<I", root, 10)[0])
        self.tree = read_tree(self.data, *self.root)
        self.files, self.dirs, self.dir_paths = {}, [], {}
        for d, t in self.tree.items():
            self.dirs.append((t["lba"], t["size"]))
            self.dir_paths[d] = (t["lba"], t["size"])
            for e in t["entries"]:
                if not e["dir"]:
                    self.files[d + e["name"]] = dict(lba=e["lba"], size=e["size"])

    def raw(self, lba, n=1):
        if not (self.base <= lba and lba + n <= self.end):
            raise SystemExit(f"LBA {lba} hors de la piste 3 {self.base}..{self.end - 1}")
        self.f.seek((lba - self.base) * RAW)
        return self.f.read(n * RAW)

    def data(self, lba, n=1):
        r = self.raw(lba, n)
        return b"".join(r[i * RAW + 16:i * RAW + 16 + DATA] for i in range(n))

    find = cdi_iso.CdiIso.find
    read_file = cdi_iso.CdiIso.read_file

    def used(self):
        own = {}
        for k in range(18):
            own[self.base + k] = "system/PVD"
        for start in (self.pt_l, self.pt_m):
            for j in range(_sectors(self.pt_size)):
                own[start + j] = "table des chemins"
        for lba, size in self.dirs:
            for j in range(_sectors(size)):
                own[lba + j] = "répertoire"
        for p, e in self.files.items():
            for j in range(max(1, _sectors(e["size"]))):
                own[e["lba"] + j] = p
        return own

    def free_tail(self):
        """(first, last) free LBAs of the high density area after the last used sector (up to 548999, the last
        150 sectors stay unused as on the GD-ROMs)."""
        return max(self.used()) + 1, HD_DATA_END - 1

    def free_sectors(self):
        """Unused sectors of LBA 45000..548999."""
        used = self.used()
        return sum(1 for k in range(HD_LBA, HD_DATA_END) if k not in used)


def open_image(path):
    """cdi_iso.CdiIso for a CDI, GdiIso for a .gdi file or a directory holding disc.gdi."""
    p = os.path.expanduser(path)
    if p.lower().endswith(".gdi") or os.path.isdir(p):
        return GdiIso(p)
    return cdi_iso.CdiIso(p)


def check(gdi, cdi=None, expected=None, gd_fix=True, say=print):
    """Read a GDI back: track sizes, every sector of the data tracks, ISO of track 3; compare the files with
    `expected` ({path: sha1}) and/or with the CDI (source content, GD-ROM fixes applied)."""
    ok = True
    gdi = os.path.join(gdi, "disc.gdi") if os.path.isdir(gdi) else gdi
    d = os.path.dirname(gdi)
    tracks = parse_gdi(gdi)
    prev_end = None
    for t in tracks:
        fp = os.path.join(d, t["file"])
        size = os.path.getsize(fp)
        n = size // t["sector"]
        good = size % t["sector"] == 0
        bad = []
        if t["type"] == 4 and t["sector"] == RAW:
            with open(fp, "rb") as f:
                k = 0
                while k < n:
                    m = min(8192, n - k)
                    arr = np.frombuffer(f.read(m * RAW), np.uint8).reshape(m, RAW)
                    bad += check_sectors(arr, t["lba"] + k)
                    k += m
        gap = None if prev_end is None else t["lba"] - prev_end
        say(f"piste {t['no']} : LBA {t['lba']}..{t['lba'] + n - 1}, {'données' if t['type'] == 4 else 'audio'}, "
            f"{n} secteurs{'' if gap is None else f', écart {gap} avec la précédente'} ; "
            + ("secteurs (synchro, en-tête MSF, EDC, ECC) : " + ("OK" if not bad else f"{len(bad)} FAUX {bad[:4]}")
               if t["type"] == 4 else "audio"))
        ok &= good and not bad
        prev_end = t["lba"] + n
    if tracks[-1]["lba"] + os.path.getsize(os.path.join(d, tracks[-1]["file"])) // RAW > HD_END:
        say("piste 3 au-delà de 549150")
        ok = False
    g = GdiIso(gdi)
    ip = g.data(HD_LBA, IP_SECTORS)
    boot = struct.unpack_from("<I", ip, IP_BOOT)[0]
    say(f"IP.BIN : {ip[:16].decode()} {ip[0x20:0x30].decode().strip()} zone {ip[0x30:0x38].decode().strip()} "
        f"démarrage {ip[0x60:0x70].decode().strip()} ; saut final {boot:08X} ; TOC fin "
        f"{struct.unpack_from('<I', ip, IP_TOC_ENT + 4 * 101)[0]:08X}")
    if gd_fix:
        ok &= boot == IP_BOOT_GD
    fr = g.read_file("1ST_READ.BIN")
    say(f"1ST_READ.BIN : {len(fr)} octets, {'en clair' if is_clear_sh4(fr) else 'BROUILLÉ ?'}")
    ok &= is_clear_sh4(fr)
    first, last = g.free_tail()
    say(f"ISO de la piste 3 : {len(g.dir_paths)} répertoires, {len(g.files)} fichiers ; place libre {g.free_sectors()} "
        f"secteurs dans {HD_LBA}..{HD_DATA_END - 1} (après le dernier secteur utilisé : {max(0, last - first + 1)})")
    sha = {}
    for p in g.files:
        sha[p] = hashlib.sha1(g.read_file(p)).hexdigest()
    if expected is not None:
        miss = sorted(set(expected) ^ set(sha))
        diff = sorted(p for p in expected if p in sha and expected[p] != sha[p])
        say(f"contre l'attendu de la construction : {len(expected) - len(diff) - len(miss)} identiques, "
            f"{len(diff)} différents {diff[:4]}, {len(miss)} noms en trop ou absents {miss[:4]}")
        ok &= not diff and not miss
    if cdi is not None:
        c = cdi if hasattr(cdi, "files") else cdi_iso.CdiIso(os.path.expanduser(cdi))
        same, fixed, other = 0, [], []
        for p in c.files:
            blob = c.read_file(p)
            h = hashlib.sha1(blob).hexdigest()
            if p not in sha:
                other.append(p + " (absent)")
            elif sha[p] == h:
                same += 1
            elif gd_fix and hashlib.sha1(gd_fix_file(p, blob)[0]).hexdigest() == sha[p]:
                fixed.append(p)
            else:
                other.append(p)
        extra = sorted(set(sha) - set(c.files))
        say(f"contre {os.path.basename(c.path)} (les deux sessions) : {same} fichiers identiques (sha1), "
            f"{len(fixed)} identiques après les mots GD-ROM {fixed}, {len(other)} différents {other[:6]}, "
            f"{len(extra)} ajoutés {extra[:6]}")
        # shared extents of the CDI still shared
        by = {}
        for p, e in c.files.items():
            by.setdefault((e["lba"], e["size"]), []).append(p)
        groups = [ps for ps in by.values() if len(ps) > 1]
        kept = [ps for ps in groups if len({g.files[p]["lba"] for p in ps if p in g.files}) == 1]
        say(f"étendues partagées du CDI : {len(groups)}, encore partagées : {len(kept)} "
            + "; ".join(f"{len(ps)} noms ({os.path.basename(ps[0])}…)" for ps in groups))
        ok &= len(kept) == len(groups) or expected is not None
        if expected is None:
            ok &= not other
    say("relecture du GDI : " + ("OK" if ok else "ÉCHEC"))
    return ok


# ---- commands --------------------------------------------------------------------------------------------
def info(iso, say=print):
    by = {}
    for p, e in iso.files.items():
        by.setdefault((e["lba"], e["size"]), []).append(p)
    t1 = [k for k in by if k[0] < iso.base]
    t2 = [k for k in by if k[0] >= iso.base]
    sec = lambda ks: sum(_sectors(s) for _l, s in ks)
    say(f"ISO de la session 2 : {len(iso.files)} noms, {len(iso.dir_paths)} répertoires, {len(by)} étendues "
        f"({sec(by)} secteurs, {sum(s for _l, s in by)} octets)")
    say(f"  piste 1 (session 1) : {sum(len(by[k]) for k in t1)} noms, {len(t1)} étendues, {sec(t1)} secteurs")
    say(f"  piste 2 (session 2) : {sum(len(by[k]) for k in t2)} noms, {len(t2)} étendues, {sec(t2)} secteurs")
    for k, ps in sorted(by.items()):
        if len(ps) > 1:
            say(f"  étendue partagée LBA {k[0]}, {k[1]} octets : {', '.join(ps)}")
    fr = iso.read_file("1ST_READ.BIN")
    say(f"1ST_READ.BIN : {len(fr)} octets, {'en clair (code SH-4 dès le premier octet)' if is_clear_sh4(fr) else 'brouillé ?'}")
    ip = iso.data(iso.base, IP_SECTORS)
    say(f"IP.BIN : {ip[0x20:0x30].decode().strip()}, zone {ip[0x30:0x38].decode().strip()}, produit "
        f"{ip[0x40:0x4A].decode().strip()} {ip[0x4A:0x50].decode()}, démarrage {ip[0x60:0x70].decode().strip()}, "
        f"saut final {struct.unpack_from('<I', ip, IP_BOOT)[0]:08X}")
    for p, off, cdi, gd, what in GD_WORDS:
        try:
            blob = iso.read_file(p)
        except SystemExit:
            say(f"  {p} : absent")
            continue
        v = struct.unpack_from("<I", blob, off)[0]
        say(f"  {p} +0x{off:X} = {v:08X} ({'CD-R' if v == cdi else 'GD-ROM' if v == gd else 'inattendu'}) : {what}")
    meta = 18 + 2 + sum(_sectors(s) for _l, s in iso.dirs)
    need = sec(by) + meta
    room = HD_DATA_END - HD_LBA
    say(f"GD-ROM : {need} secteurs de piste 3 au moins (fichiers + ~{meta} de système, PVD, tables, répertoires) "
        f"sur {room} utilisables ; place libre ~{room - need} secteurs (~{(room - need) * DATA / 1e6:.0f} Mo)")


def selftest(say=print):
    import random
    rnd = random.Random(11)
    ok = True
    for n in (32, 100, 4096, 156976, 0x200000 + 37):
        blob = bytes(rnd.getrandbits(8) for _ in range(n))
        s = scramble(blob)
        good = descramble(s) == blob and sorted(s) == sorted(blob)
        ok &= good
        say(f"MIL-CD : {n} octets, brouillage puis désembrouillage {'identiques' if good else 'DIFFÉRENTS'}")
    # Mode 1 encoder against cdi_patch (same ECC over a Mode 2 buffer with a zero header)
    cp = _load("cdi_patch")
    data = bytes(rnd.getrandbits(8) for _ in range(DATA))
    sub = bytes.fromhex("0000080000000800")
    m2 = cp.seal(sub + data)
    buf = np.frombuffer(bytes(4) + m2[:2060], np.uint8).reshape(1, -1)
    p = _ecc(buf, _PIDX)
    q = _ecc(np.concatenate([buf, p], axis=1), _QIDX)
    good = bytes(p.tobytes() + q.tobytes()) == m2[2060:]
    ok &= good
    say(f"ECC vectorisé contre tools/dc/cdi_patch.py : {'identique' if good else 'DIFFÉRENT'}")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    i = sp.add_parser("info")
    i.add_argument("--cdi", required=True)
    b = sp.add_parser("build")
    b.add_argument("--cdi", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--replace", action="append", default=[], metavar="NAME=PATH")
    b.add_argument("--add", action="append", default=[], metavar="/DIR/NAME=PATH")
    b.add_argument("--free-dummy", action="store_true")
    b.add_argument("--sfd-keep", type=int, metavar="N")
    b.add_argument("--compact", action="store_true", help="track 3 ends at the last used sector (not 549150)")
    b.add_argument("--no-gd-fix", action="store_true", help="keep IP.BIN and the gdFs words of the CDI")
    b.add_argument("--at-end", action="store_true", help="files end at LBA 549000 as on Sega's GD-ROMs")
    c = sp.add_parser("check")
    c.add_argument("gdi")
    c.add_argument("--cdi")
    sp.add_parser("selftest")
    a = ap.parse_args()
    if a.cmd == "selftest":
        return 0 if selftest() else 1
    if a.cmd == "info":
        info(cdi_iso.CdiIso(os.path.expanduser(a.cdi)))
        return 0
    if a.cmd == "check":
        return 0 if check(a.gdi, a.cdi) else 1
    rep = {n: open(p, "rb").read() for n, p in (r.split("=", 1) for r in a.replace)}
    new = {n: open(p, "rb").read() for n, p in (r.split("=", 1) for r in a.add)}
    space = dict(dummy=a.free_dummy, sfd_keep=a.sfd_keep)
    iso = cdi_iso.CdiIso(os.path.expanduser(a.cdi))
    res = build(iso, a.out, rep, new, space, compact=a.compact, gd_fix=not a.no_gd_fix, at_end=a.at_end)
    ok = check(res["gdi"], iso, res["expected"], gd_fix=not a.no_gd_fix)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
