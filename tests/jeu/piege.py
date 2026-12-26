"""Piège à exceptions (doc 561) : le vecteur du jeu (VBR 8C00F400 + 0x100) garde les registres puis tourne en rond, au lieu de « SH4 exception
when blocked » qui arrête l'émulateur sans rien dire. Le pont Lua répond encore : on peut lire la mémoire."""
import pathlib
import struct
import subprocess
import tempfile

VECTEUR, CODE, ETAT = 0x8C00F500, 0x8C002000, 0x8C002100     # 8C001100 à 8C007FFF : jamais écrit (0xFF)
NOMS = "spc ssr pr expevt tea r15 r8 r9 r10 r11 r12 r13 r14 r0 r1 r2 r3 r4 r5 r6 r7".split()
# le jeu tourne déjà sur le banc 1 : l'exception garde ses r0 à r7 ; r0 et r1 sont mis de côté dans le banc 0
ASM = f"""
  ldc r1,r1_bank
  mov.l etat,r0
  mov #{4 * len(NOMS)},r1
  add r1,r0
""" + "".join(f"  mov.l r{k},@-r0\n" for k in range(7, 1, -1)) + """  stc r1_bank,r1
  mov.l r1,@-r0
  stc r0_bank,r1
  mov.l r1,@-r0
""" + "".join(
    f"  mov.l r{k},@-r0\n" for k in (14, 13, 12, 11, 10, 9, 8, 15)) + """
  mov.l tea,r1
  mov.l @r1,r1
  mov.l r1,@-r0
  mov.l expevt,r1
  mov.l @r1,r1
  mov.l r1,@-r0
  sts pr,r1
  mov.l r1,@-r0
  stc ssr,r1
  mov.l r1,@-r0
  stc spc,r1
  mov.l r1,@-r0
fin: bra fin
  nop
  .align 2
etat: .long %d
tea: .long 0xFF00000C
expevt: .long 0xFF000024
""" % ETAT


def poser(p):
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "a.s").write_text(ASM)
        subprocess.run(["sh-elf-as", "--isa=sh4", "-little", "-o", d / "a.o", d / "a.s"], check=True)
        subprocess.run(["sh-elf-objcopy", "-O", "binary", "-j", ".text", d / "a.o", d / "a.bin"], check=True)
        b = (d / "a.bin").read_bytes()
    b += bytes(-len(b) % 4)
    # le vecteur : ldc r0,r0_bank ; mov.l @(4,PC),r0 ; jmp @r0 ; nop ; adresse
    for a, x in ((CODE, b), (ETAT, bytes(4 * len(NOMS))), (VECTEUR, struct.pack("<4HI", 0x408E, 0xD001, 0x402B, 9, CODE))):
        for k in range(0, len(x), 4):
            p.w32(a + k, struct.unpack_from("<I", x, k)[0])


def lu(p):
    """Les registres au moment de l'exception, avec le haut de la pile ; None si rien n'est arrivé."""
    v = dict(zip(NOMS, struct.unpack(f"<{len(NOMS)}I", p.lire(ETAT, 4 * len(NOMS)))))
    if not v["spc"]:
        return None
    r = {k: f"{x:08x}" for k, x in v.items()}
    if 0x8C000000 <= v["r15"] < 0x8D000000:
        r["pile"] = [f"{x:08x}" for x in struct.unpack("<128I", p.lire(v["r15"], 512))]
    return r


def memoire(p, f):
    """Les 16 Mo tels quels (le jeu est arrêté)."""
    f = pathlib.Path(f).resolve()
    p.lua(f"""local m = flycast.memory
      local h = assert(io.open("{f}", "wb"))
      for a = 0x8C000000, 0x8CFFFFFF, 0x1000 do
        local t = {{}}
        for i = 0, 1023 do t[i + 1] = string.pack("<I4", m.read32(a + 4 * i) & 0xFFFFFFFF) end
        h:write(table.concat(t))
      end
      h:close() return "ok" """, 60)
