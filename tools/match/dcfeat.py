"""SH-4 features of each function of the DC executable (pso-v2-decomp, read only), for the matcher.

Executable: pso-v2-decomp/build/disc/dp_address.dec, loaded at 8C010000 (little-endian).
Bounds: pso-v2-decomp/symbols/functions.csv. Same feature format as gcfeat.py:
  refs  ('C', function) bsr / literal pointing to a function start / bra out of the function;
        ('A', data address) literal in the data range; ('K', float) literal that reads as a
        plausible float; ('I', int) mov #imm, mov.w literal, cmp/eq #imm (|v| >= 2)
  acc   accesses relative to 'this' (r4 at entry, followed through mov/add): (kind, size, off)
Literal pools are skipped (words read by mov.l/mov.w/mova are not decoded as code).
"""
import csv
import struct

BASE = 0x8C010000
GAME_TEXT = (0x8C010000, 0x8C26C140)
SINIT_TEXT = (0x8C28D390, 0x8C28FB30)
DATA = (0x8C26C140, 0x8C34D000)
BSS = (0x8C419060, 0x8D000000)


def nice_float(x):
    if x != x or x in (float('inf'), float('-inf')) or x == 0 or not (1e-5 <= abs(x) <= 1e8):
        return None
    return float('%.6g' % x)


class Exe:
    def __init__(self, path):
        with open(path, 'rb') as f:
            self.raw = f.read()
        self.end = BASE + len(self.raw)

    def u16(self, a):
        if BASE <= a and a + 2 <= self.end:
            return struct.unpack_from('<H', self.raw, a - BASE)[0]
        return None

    def u32(self, a):
        if BASE <= a and a + 4 <= self.end:
            return struct.unpack_from('<I', self.raw, a - BASE)[0]
        return None

    def in_data(self, a):
        return DATA[0] <= a < DATA[1] or BSS[0] <= a < BSS[1]

    def cstr(self, a, maxn=120):
        if not (BASE <= a < self.end):
            return None
        b = self.raw[a - BASE:a - BASE + maxn]
        e = b.find(b'\0')
        if e < 4:
            return None
        t = b[:e]
        if all(32 <= c < 127 or c in (9, 10) for c in t):
            return t.decode('latin1')
        return None


def floatish(v):
    if not (0x30000000 <= (v & 0x7FFFFFFF) <= 0x4D000000):
        return None
    return nice_float(struct.unpack('<f', struct.pack('<I', v))[0])


def analyse(exe, start, size, starts):
    end = start + size
    regs = {4: ('T', 0)}
    refs, acc = [], []
    pool = set()
    pc = start
    pending_call = False
    n = 0

    def kill(r):
        regs.pop(r, None)

    def lit(addr, sz):
        pool.add(addr)
        if sz == 4:
            pool.add(addr + 2)

    def access(kind, sz, rbase, disp=0):
        b = regs.get(rbase)
        if b and b[0] == 'T':
            acc.append((kind, sz, b[1] + disp))

    def r0const():
        b = regs.get(0)
        return b[1] if b and b[0] == 'K' else None

    while pc < end:
        if pc in pool:
            pc += 2
            continue
        op = exe.u16(pc)
        if op is None:
            break
        n += 1
        hi = op >> 12
        nn = (op >> 8) & 15
        mm = (op >> 4) & 15
        lo = op & 15
        after_call = pending_call
        pending_call = False
        if hi == 0xB:  # bsr
            d = op & 0xFFF
            if d & 0x800:
                d -= 0x1000
            t = pc + 4 + 2 * d
            if t in starts:
                refs.append(('C', t))
            pending_call = True
        elif hi == 0xA:  # bra
            d = op & 0xFFF
            if d & 0x800:
                d -= 0x1000
            t = pc + 4 + 2 * d
            if not (start <= t < end) and t in starts:
                refs.append(('C', t))
        elif hi == 0xD:  # mov.l @(disp,PC),Rn
            la = (pc & ~3) + 4 + (op & 0xFF) * 4
            lit(la, 4)
            v = exe.u32(la)
            if v is not None:
                if v in starts:
                    refs.append(('C', v))
                    kill(nn)
                elif exe.in_data(v):
                    refs.append(('A', v))
                    regs[nn] = ('K', v)
                else:
                    x = floatish(v)
                    if x is not None:
                        refs.append(('K', x))
                    elif abs(v if v < 0x80000000 else v - 0x100000000) >= 2:
                        refs.append(('I', v if v < 0x80000000 else v - 0x100000000))
                    regs[nn] = ('K', v if v < 0x80000000 else v - 0x100000000)
        elif hi == 0x9:  # mov.w @(disp,PC),Rn
            la = pc + 4 + (op & 0xFF) * 2
            lit(la, 2)
            v = exe.u16(la)
            if v is not None:
                v = v - 0x10000 if v & 0x8000 else v
                regs[nn] = ('K', v)
                if abs(v) >= 2:
                    refs.append(('I', v))
        elif op >> 8 == 0xC7:  # mova
            la = (pc & ~3) + 4 + (op & 0xFF) * 4
            v = exe.u32(la)
            lit(la, 4)
            x = floatish(v) if v is not None else None
            if x is not None:
                refs.append(('K', x))
            kill(0)
        elif hi == 0xE:  # mov #imm,Rn
            v = op & 0xFF
            v = v - 0x100 if v & 0x80 else v
            regs[nn] = ('K', v)
            if abs(v) >= 2:
                refs.append(('I', v))
        elif op >> 8 == 0x88:  # cmp/eq #imm,R0
            v = op & 0xFF
            v = v - 0x100 if v & 0x80 else v
            if abs(v) >= 2:
                refs.append(('I', v))
        elif hi == 0x7:  # add #imm,Rn
            v = op & 0xFF
            v = v - 0x100 if v & 0x80 else v
            b = regs.get(nn)
            if b and b[0] in ('T', 'K'):
                regs[nn] = (b[0], b[1] + v)
                if b[0] == 'T':
                    acc.append(('A', 0, b[1] + v))
            else:
                kill(nn)
        elif hi == 0x6:
            if lo == 3:  # mov Rm,Rn
                if mm in regs:
                    regs[nn] = regs[mm]
                else:
                    kill(nn)
            elif lo in (0, 1, 2):
                access('L', (1, 2, 4)[lo], mm)
                kill(nn)
            elif lo in (4, 5, 6):
                access('L', (1, 2, 4)[lo - 4], mm)
                b = regs.get(mm)
                if b and b[0] == 'T' and nn != mm:
                    regs[mm] = ('T', b[1] + (1, 2, 4)[lo - 4])
                kill(nn)
            else:
                kill(nn)
        elif hi == 0x5:  # mov.l @(disp,Rm),Rn
            access('L', 4, mm, lo * 4)
            kill(nn)
        elif hi == 0x1:  # mov.l Rm,@(disp,Rn)
            access('S', 4, nn, lo * 4)
        elif hi == 0x2:
            if lo in (0, 1, 2):
                access('S', (1, 2, 4)[lo], nn)
            elif lo in (4, 5, 6):
                b = regs.get(nn)
                sz = (1, 2, 4)[lo - 4]
                if b and b[0] == 'T':
                    regs[nn] = ('T', b[1] - sz)
                    access('S', sz, nn)
            elif lo in (9, 10, 11, 13, 14, 15):
                kill(nn)
        elif hi == 0x8:
            sub = nn
            d = lo
            if sub == 0x4:
                access('L', 1, mm, d)
                kill(0)
            elif sub == 0x5:
                access('L', 2, mm, d * 2)
                kill(0)
            elif sub == 0x0:
                access('S', 1, mm, d)
            elif sub == 0x1:
                access('S', 2, mm, d * 2)
        elif hi == 0x0:
            if lo in (0xC, 0xD, 0xE):
                c = r0const()
                if c is not None:
                    access('L', (1, 2, 4)[lo - 0xC], mm, c)
                kill(nn)
            elif lo in (4, 5, 6):
                c = r0const()
                if c is not None:
                    access('S', (1, 2, 4)[lo - 4], nn, c)
            elif op & 0xFF in (0x0B,):  # rts
                pass
            elif lo == 3 and mm in (0, 2):  # bsrf, braf
                if mm == 0:
                    pending_call = True
            elif lo in (2, 0xA) or (op & 0xFF) == 0x29 or lo == 7 or lo == 0xF:
                kill(nn)
        elif hi == 0x3:
            if lo == 0xC:  # add Rm,Rn
                a, b = regs.get(nn), regs.get(mm)
                if a and b and a[0] == 'T' and b[0] == 'K':
                    regs[nn] = ('T', a[1] + b[1])
                    acc.append(('A', 0, a[1] + b[1]))
                elif a and b and a[0] == 'K' and b[0] == 'T':
                    regs[nn] = ('T', a[1] + b[1])
                    acc.append(('A', 0, a[1] + b[1]))
                elif a and b and a[0] == 'K' and b[0] == 'K':
                    regs[nn] = ('K', a[1] + b[1])
                else:
                    kill(nn)
            elif lo not in (0, 2, 3, 6, 7):
                kill(nn)
        elif hi == 0x4:
            low8 = op & 0xFF
            if low8 == 0x0B:  # jsr
                pending_call = True
            elif low8 == 0x2B:  # jmp
                pass
            elif low8 in (0x00, 0x01, 0x04, 0x05, 0x08, 0x09, 0x18, 0x19, 0x28, 0x29, 0x20, 0x21,
                          0x24, 0x25, 0x10, 0x11, 0x15) or lo in (0xC, 0xD):
                kill(nn)
            elif lo in (6, 7) or (low8 & 0x0F) in (2, 3):  # lds.l/ldc.l @Rm+, sts.l/stc.l @-Rn
                b = regs.get(nn)
                if b and b[0] == 'T':
                    kill(nn)
        elif hi == 0xF:
            if lo == 0x8:
                access('FL', 4, mm)
            elif lo == 0x9:
                access('FL', 4, mm)
                b = regs.get(mm)
                if b and b[0] == 'T':
                    regs[mm] = ('T', b[1] + 4)
            elif lo == 0x6:
                c = r0const()
                if c is not None:
                    access('FL', 4, mm, c)
            elif lo == 0xA:
                access('FS', 4, nn)
            elif lo == 0xB:
                b = regs.get(nn)
                if b and b[0] == 'T':
                    regs[nn] = ('T', b[1] - 4)
                    access('FS', 4, nn)
            elif lo == 0x7:
                c = r0const()
                if c is not None:
                    access('FS', 4, nn, c)
            elif lo == 0xD and (op & 0xFF) in (0x0D, 0x1D):  # fsts, flds: nn is a GPR for sts FPUL
                if (op & 0xFF) == 0x0D:
                    pass
        if after_call:
            for r in range(0, 8):
                kill(r)
        pc += 2
    return {'refs': refs, 'acc': acc, 'ninsn': n}


def load(dec_path, functions_csv):
    exe = Exe(dec_path)
    funcs = {}
    with open(functions_csv, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            funcs[int(r['address'], 16)] = (int(r['size']), r['name'], r['source'])
    starts = set(funcs)
    feats = {}
    for a, (s, name, src) in funcs.items():
        if a < BASE:
            continue
        r = analyse(exe, a, s, starts)
        r['size'] = s
        feats[a] = r
    return exe, funcs, feats
