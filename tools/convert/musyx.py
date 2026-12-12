"""MusyX (GameCube) : `sound.bin` de PSO Ep1&2 et tables de sons de `PsoV3.dol`.

`sound.bin` est un AFS de 152 entrées = 38 groupes de 4 fichiers MusyX gros-boutistes, dans
l'ordre proj, pool, sdir, samp (mesuré : un groupe d'effets par proj).

proj (un groupe) : +0 fin du groupe, +4 u16 id de groupe, u16 type (1 = effets), +8 listes d'ids
    (macros, échantillons, tables, keymaps, couches), +0x1C position de la table des effets :
    u16 nombre, u16 0, puis 10 octets par effet : u16 id d'effet, u16 id de macro, u8 priorité,
    u8 voix max, u8 vélocité, u8 panoramique, u8 note, u8 0.
pool : +0 macros, +4 tables, +8 keymaps, +0xC couches. Macro : u32 taille, u16 id, u16 0, puis
    des commandes de 8 octets (deux mots ; opcode = octet bas du premier mot ; 0 = fin).
    StartSample (0x10) : échantillon = (mot0 >> 8) & 0xFFFF.
sdir : entrées de 0x20 jusqu'à 0xFFFF : u16 id, u16 0, u32 position dans samp, u32, u8 note de
    base, u8, u16 fréquence, u32 nombre d'échantillons (octet haut = format, 0 = DSP-ADPCM),
    u32 début de boucle, u32 longueur de boucle, u32 position des paramètres ADPCM (dans sdir).
samp : données DSP-ADPCM.

Jeu (adresses de PsoV3.dol, GPOP8P, mesurées sur le C décompilé) :
- identifiant d'effet du jeu = (banque << 16) | numéro, bits 8-14 = atténuation, bit 30 = drapeau ;
  le jeu masque par 0xBFFF00FF avant de chercher l'effet ;
- banques 0, 1, 2, 5 : plage fixe d'ids MusyX (table 804CDAD0) ; banques 3, 4, 6 : plage du
  « jeu de sons » chargé (tables 804CDAEC, 804CDB44, 804CDB9C, 22 jeux) ; id MusyX = début + numéro ;
- zone -> jeu de sons : 8044C6D0 (s32[36]) ; jeu -> groupes : 804CDD98 (listes de u16 terminées
  par 0xFFFF ; ce sont les rangs des groupes dans sound.bin, entrées 4k..4k+3, pas les ids MusyX).
"""
import struct

from . import afs, dsp_adpcm

T_BANK_FIXED = 0x804CDAD0
T_BANK3 = 0x804CDAEC
T_BANK4 = 0x804CDB44
T_BANK6 = 0x804CDB9C
T_SET_GROUPS = 0x804CDD98
T_AREA_SET = 0x8044C6D0
N_SETS = 0x16
N_AREAS = 0x24

OPS = {0x00: 'End', 0x04: 'WaitTicks', 0x07: 'WaitMs', 0x08: 'PlayMacro', 0x0C: 'SetAdsr',
       0x0D: 'ScaleVolume', 0x0E: 'Panning', 0x10: 'StartSample', 0x11: 'StopSample',
       0x12: 'KeyOff', 0x13: 'SplitRnd', 0x17: 'RndNote', 0x18: 'AddNote', 0x19: 'SetNote',
       0x1C: 'Vibrato', 0x1D: 'PitchSweep1', 0x1E: 'PitchSweep2', 0x1F: 'SetPitch'}
PITCH_OPS = (0x17, 0x18, 0x19, 0x1D, 0x1E, 0x1F)


class Sfx:
    def __init__(self, sfx_id, macro, prio, voices, vel, pan, key, group):
        self.id, self.macro, self.prio, self.voices = sfx_id, macro, prio, voices
        self.vel, self.pan, self.key, self.group = vel, pan, key, group


class Sample:
    def __init__(self, sid, off, note, rate, nsamples, fmt, loop_start, loop_len, params, group):
        self.id, self.off, self.note, self.rate = sid, off, note, rate
        self.nsamples, self.fmt = nsamples, fmt
        self.loop_start, self.loop_len = loop_start, loop_len
        self.params, self.group = params, group


class Group:
    def __init__(self, index, gid, gtype):
        self.index, self.id, self.type = index, gid, gtype
        self.sfx = {}       # id d'effet -> Sfx
        self.macros = {}    # id de macro -> liste de (op, mot0, mot1)
        self.samples = {}   # id d'échantillon -> Sample
        self.samp = b''

    def decode(self, sid):
        s = self.samples[sid]
        assert s.fmt == 0, 'format %d non pris en charge' % s.fmt
        return dsp_adpcm.decode(self.samp, s.nsamples, s.params, s.off)


def _parse_proj(b, g):
    end, gid, gtype = struct.unpack_from('>IHH', b, 0)
    g.id, g.type = gid, gtype
    sfx_off = struct.unpack_from('>I', b, 0x1C)[0]
    if gtype == 1 and sfx_off:
        n = struct.unpack_from('>H', b, sfx_off)[0]
        for i in range(n):
            o = sfx_off + 4 + 10 * i
            sid, mac, prio, voices, vel, pan, key = struct.unpack_from('>HHBBBBB', b, o)
            g.sfx[sid] = Sfx(sid, mac, prio, voices, vel, pan, key, g)


def _parse_pool(b, g):
    mo, to, ko, lo = struct.unpack_from('>4I', b, 0)
    ends = sorted(x for x in (to, ko, lo, len(b)) if x > mo)
    stop = ends[0] if ends else len(b)
    p = mo
    while mo and p + 8 <= stop:
        size, mid = struct.unpack_from('>IH', b, p)
        if size == 0xFFFFFFFF or size < 8:
            break
        cmds = []
        for q in range(p + 8, p + size, 8):
            w0, w1 = struct.unpack_from('>II', b, q)
            cmds.append((w0 & 0xFF, w0, w1))
        g.macros[mid] = cmds
        p += size


def _parse_sdir(b, g):
    p = 0
    while p + 0x20 <= len(b) and struct.unpack_from('>H', b, p)[0] != 0xFFFF:
        sid, _, off, _, note, _, rate, ns, ls, ll, po = struct.unpack_from('>HHIIBBHIIII', b, p)
        params = dsp_adpcm.parse_musyx_params(b, po) if po else None
        g.samples[sid] = Sample(sid, off, note, rate, ns & 0xFFFFFF, ns >> 24, ls, ll, params, g)
        p += 0x20


def read_sound_bin(data):
    arc = afs.read(data)
    groups = []
    for k in range(0, len(arc.files) - 3, 4):
        proj, pool, sdir, samp = arc.files[k:k + 4]
        g = Group(k // 4, None, None)
        _parse_proj(proj, g)
        _parse_pool(pool, g)
        _parse_sdir(sdir, g)
        g.samp = samp
        groups.append(g)
    return groups


def macro_samples(g, mid, seen=None):
    """Ids d'échantillons lancés par une macro (StartSample), en suivant PlayMacro."""
    seen = seen or set()
    if mid in seen or mid not in g.macros:
        return []
    seen.add(mid)
    out = []
    for op, w0, w1 in g.macros[mid]:
        if op == 0x10:
            out.append((w0 >> 8) & 0xFFFF)
        elif op == 0x08:
            out += macro_samples(g, (w0 >> 8) & 0xFFFF, seen)
    return out


def resolve(groups, sfx_id):
    """(groupe, Sfx, [ids d'échantillons], [opcodes]) pour un id d'effet MusyX."""
    for g in groups:
        if sfx_id in g.sfx:
            s = g.sfx[sfx_id]
            ops = [op for op, _, _ in g.macros.get(s.macro, [])]
            return g, s, macro_samples(g, s.macro), ops
    return None


# --- tables du jeu (PsoV3.dol) ---------------------------------------------------------------

class Dol:
    def __init__(self, raw):
        self.raw = raw
        offs = struct.unpack('>18I', raw[0:72])
        addrs = struct.unpack('>18I', raw[72:144])
        sizes = struct.unpack('>18I', raw[144:216])
        self.secs = [(offs[i], addrs[i], sizes[i]) for i in range(18) if sizes[i]]

    def read(self, addr, n):
        for off, a, s in self.secs:
            if a <= addr and addr + n <= a + s:
                return self.raw[off + addr - a:off + addr - a + n]
        return None

    def s32(self, addr):
        b = self.read(addr, 4)
        return struct.unpack('>i', b)[0] if b else None

    def u32(self, addr):
        b = self.read(addr, 4)
        return struct.unpack('>I', b)[0] if b else None


class GameTables:
    """Banques, jeux de sons et zones lus dans PsoV3.dol."""

    def __init__(self, dol_raw):
        dol = Dol(dol_raw)
        self.fixed = {}
        for b in range(7):
            p = dol.u32(T_BANK_FIXED + 4 * b)
            if p and dol.read(p, 8):
                self.fixed[b] = (dol.s32(p), dol.s32(p + 4))
        self.per_set = {3: [], 4: [], 6: []}
        for bank, base in ((3, T_BANK3), (4, T_BANK4), (6, T_BANK6)):
            for i in range(N_SETS):
                p = dol.u32(base + 4 * i)
                self.per_set[bank].append((dol.s32(p), dol.s32(p + 4)) if p and dol.read(p, 8) else None)
        self.set_groups = []
        for i in range(N_SETS):
            p = dol.u32(T_SET_GROUPS + 4 * i)
            gl = []
            while p and dol.read(p, 2):
                v = struct.unpack('>H', dol.read(p, 2))[0]
                if v == 0xFFFF or len(gl) > 16:
                    break
                gl.append(v)
                p += 2
            self.set_groups.append(gl)
        self.area_set = [dol.s32(T_AREA_SET + 4 * i) for i in range(N_AREAS)]

    def bank_range(self, bank, sound_set=None):
        if bank in self.fixed:
            return self.fixed[bank]
        if bank in self.per_set and sound_set is not None and 0 <= sound_set < N_SETS:
            return self.per_set[bank][sound_set]
        return None

    def sfx_id(self, game_id, sound_set=None):
        """Identifiant de jeu (ex. 0x4003A801) -> id d'effet MusyX, comme le jeu GC."""
        game_id &= 0xBFFF00FF
        bank, num = (game_id >> 16) & 0xFFFF, game_id & 0xFFFF
        r = self.bank_range(bank, sound_set)
        if r is None or num > r[1] - r[0]:
            return None
        return r[0] + num
