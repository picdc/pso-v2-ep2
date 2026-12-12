"""PowerPC (Gekko) features of each function of PsoV3.dol (GC EU), for the GC<->DC matcher.

Function bounds come from analysis/gc-functions.tsv (Ghidra export, M1).
Per function, in instruction order:
  refs   list of (kind, value): 'C' call or function pointer (function start), 'A' data address
         (lis/addi pairs, r13 small data), 'K' float constant (r2 or lis + lfs/lfd), 'I' integer
         immediate (li, cmpwi, cmplwi; |v| >= 2)
  acc    accesses relative to 'this' (r3 at entry, followed through mr/addi):
         (kind, size, offset) with kind 'L' load, 'S' store, 'FL'/'FS' float load/store,
         'A' address taken (addi rD,this,off)
  ninsn  instruction count
No data of the disc is written: the caller stores the result outside the repository.
"""
import struct

R13 = 0x805D6800
R2 = 0x805DBF40
GAME_TEXT = (0x8000F740, 0x8036E378)


def s16(x):
    return x - 0x10000 if x & 0x8000 else x


class Dol:
    def __init__(self, path):
        with open(path, 'rb') as f:
            self.raw = f.read()
        offs = struct.unpack('>18I', self.raw[0:72])
        addrs = struct.unpack('>18I', self.raw[72:144])
        sizes = struct.unpack('>18I', self.raw[144:216])
        self.secs = [(i < 7, offs[i], addrs[i], sizes[i]) for i in range(18) if sizes[i]]

    def read(self, addr, n):
        for _, off, a, s in self.secs:
            if a <= addr and addr + n <= a + s:
                k = off + addr - a
                return self.raw[k:k + n]
        return None

    def u32(self, addr):
        b = self.read(addr, 4)
        return struct.unpack('>I', b)[0] if b else None

    def in_text(self, addr):
        return any(t and a <= addr < a + s for t, _, a, s in self.secs)

    def in_data(self, addr):
        if 0x804FEFE0 <= addr < 0x805DD464:  # bss, sdata, sbss, sdata2
            return True
        return any((not t) and a <= addr < a + s for t, _, a, s in self.secs)

    def cstr(self, addr, maxn=120):
        b = None
        for _, off, a, s in self.secs:
            if a <= addr < a + s:
                k = off + addr - a
                b = self.raw[k:min(k + maxn, off + s)]
        if not b:
            return None
        e = b.find(b'\0')
        if e < 4:
            return None
        t = b[:e]
        if all(32 <= c < 127 or c in (9, 10) for c in t):
            return t.decode('latin1')
        return None


def nice_float(x):
    if x != x or x in (float('inf'), float('-inf')) or x == 0 or not (1e-5 <= abs(x) <= 1e8):
        return None
    return float('%.6g' % x)


LOGICAL31 = {28, 60, 444, 124, 316, 476, 412, 284, 24, 536, 792, 824, 26, 922, 954}
NOWRITE31 = {0, 32, 4, 86, 54, 278, 470, 982, 246, 1014}  # cmp, cmpl, tw, dcbf, dcbst, dcbt, dcbi, icbi, dcbtst, dcbz
STORE31 = {151, 183, 215, 247, 407, 439, 663, 695, 727, 759, 918, 662, 150}


def analyse(dol, start, size, starts):
    """Features of one function. starts: set of function starts (for calls)."""
    end = start + size
    raw = dol.read(start, size)
    if raw is None:
        return None
    ws = struct.unpack('>%dI' % (len(raw) // 4), raw[:len(raw) // 4 * 4])
    regs = {3: ('T', 0)}
    refs, acc = [], []

    def kill(r):
        regs.pop(r, None)

    for i, w in enumerate(ws):
        a = start + 4 * i
        op = w >> 26
        rd = (w >> 21) & 31
        ra = (w >> 16) & 31
        imm = s16(w & 0xFFFF)
        if op == 18:
            li = w & 0x03FFFFFC
            if li & 0x02000000:
                li -= 0x04000000
            t = (li if (w & 2) else a + li) & 0xFFFFFFFF
            if w & 1:
                if t in starts:
                    refs.append(('C', t))
                for r in [0] + list(range(3, 13)):
                    kill(r)
            elif not (start <= t < end) and t in starts:
                refs.append(('C', t))  # tail call
            continue
        if op == 15:  # addis / lis
            if ra == 0:
                regs[rd] = ('H', (w & 0xFFFF) << 16)
            else:
                kill(rd)
            continue
        if op == 14:  # addi / li
            if ra == 0:
                regs[rd] = ('K', imm)
                if abs(imm) >= 2:
                    refs.append(('I', imm))
            elif ra in regs and regs[ra][0] == 'H':
                v = (regs[ra][1] + imm) & 0xFFFFFFFF
                regs[rd] = ('H', v)
                if v in starts:
                    refs.append(('C', v))
                elif dol.in_data(v):
                    refs.append(('A', v))
            elif ra in regs and regs[ra][0] == 'T':
                off = regs[ra][1] + imm
                acc.append(('A', 0, off))
                regs[rd] = ('T', off)
            elif ra == 13:
                refs.append(('A', (R13 + imm) & 0xFFFFFFFF))
                kill(rd)
            elif ra == 2:
                refs.append(('A', (R2 + imm) & 0xFFFFFFFF))
                kill(rd)
            else:
                kill(rd)
            continue
        if op == 24 and rd in regs and regs[rd][0] == 'H':  # ori rA,rS,imm after lis
            v = regs[rd][1] | (w & 0xFFFF)
            regs[ra] = ('H', v)
            if v in starts:
                refs.append(('C', v))
            elif dol.in_data(v):
                refs.append(('A', v))
            continue
        if op in (10, 11):  # cmplwi, cmpwi
            v = (w & 0xFFFF) if op == 10 else imm
            if abs(v) >= 2:
                refs.append(('I', v))
            continue
        if op in (32, 33, 34, 35, 40, 41, 42, 43, 48, 49, 50, 51, 36, 37, 38, 39, 44, 45, 52, 53, 54, 55):
            load = op in (32, 33, 34, 35, 40, 41, 42, 43, 48, 49, 50, 51)
            fl = op >= 48
            sz = {32: 4, 33: 4, 34: 1, 35: 1, 40: 2, 41: 2, 42: 2, 43: 2, 48: 4, 49: 4, 50: 8, 51: 8,
                  36: 4, 37: 4, 38: 1, 39: 1, 44: 2, 45: 2, 52: 4, 53: 4, 54: 8, 55: 8}[op]
            base = regs.get(ra)
            if ra == 13:
                refs.append(('A', (R13 + imm) & 0xFFFFFFFF))
            elif ra == 2 or (base and base[0] == 'H'):
                v = ((R2 if ra == 2 else base[1]) + imm) & 0xFFFFFFFF
                if op in (48, 50):
                    b = dol.read(v, 4 if op == 48 else 8)
                    x = None
                    if b:
                        x = nice_float(struct.unpack('>f' if op == 48 else '>d', b)[0])
                    refs.append(('K', x) if x is not None else ('A', v))
                else:
                    refs.append(('A', v))
            elif base and base[0] == 'T' and ra != 0:
                kind = ('F' if fl else '') + ('L' if load else 'S')
                acc.append((kind, sz, base[1] + imm))
            if load and not fl:
                kill(rd)
            if op in (33, 35, 41, 43, 37, 39, 45, 49, 51, 53, 55):  # update forms
                if base and base[0] in ('T', 'H'):
                    regs[ra] = (base[0], base[1] + imm)
                else:
                    kill(ra)
            continue
        if op == 46:  # lmw
            for r in range(rd, 32):
                kill(r)
            continue
        if op in (20, 21, 23, 25, 26, 27, 28, 29, 24):
            kill(ra)
            continue
        if op in (7, 8, 12, 13):
            kill(rd)
            continue
        if op == 31:
            xo = (w >> 1) & 0x3FF
            rb = (w >> 11) & 31
            if xo == 444 and rb == rd:  # mr ra, rs
                if rd in regs:
                    regs[ra] = regs[rd]
                else:
                    kill(ra)
            elif xo in LOGICAL31:
                kill(ra)
            elif xo in NOWRITE31 or xo in STORE31:
                pass
            else:
                kill(rd)
            continue
    return {'refs': refs, 'acc': acc, 'ninsn': len(ws)}


def load(dol_path, functions_tsv):
    dol = Dol(dol_path)
    funcs = {}
    with open(functions_tsv, encoding='utf-8') as f:
        next(f)
        for line in f:
            a, s, name, prov, sec = line.rstrip('\n').split('\t')[:5]
            funcs[int(a, 16)] = (int(s), name, prov)
    starts = set(funcs)
    feats = {}
    for a, (s, name, prov) in funcs.items():
        r = analyse(dol, a, s, starts)
        if r:
            r['size'] = s
            feats[a] = r
    return dol, funcs, feats
