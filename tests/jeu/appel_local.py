"""Appel d'une fonction du jeu hors ligne, sans serveur (phase 310, docs/dc/430-campagne-essais.md).

Appel.s (tests/jeu/pilote.py, appel) passe par newserv : il faut être en ligne. Ici, un petit talon SH-4 est écrit en
mémoire et le mot du slot 1 de la vtable du joueur (TObjPlayer_update, 8C26C83C + 8 + 4) pointe dessus. À chaque image,
le talon regarde le mot FN : s'il n'est pas nul, il le remet à 0, appelle fn(a, b, c, d) (r4 à r7), range r0 et
compte l'appel ; puis il saute dans TObjPlayer_update comme d'habitude. Rien n'est écrit sur le disque : un essai
seulement. retirer() remet le slot d'origine.

Places (decomp/docs/arch/40-patch-sh4.md §1.3, zones libres « hypothèse » ; installer() vérifie qu'elles sont nulles) :
  TALON 8C2B7E00..8C2B7E48 (après le bloc des règles 8C2B7D40..60) ;
  DONNEES 8C2EC000 : fn, a, b, c, d, r0, nombre d'appels ; TAMPON 8C2EC040..8C2EC278 : arguments en mémoire.

  from appel_local import installer, appeler
  installer(p); r0 = appeler(p, 0x8C0AECD4, tech, 0, joueur)
"""
import struct

SLOT = 0x8C26C83C + 8 + 4                       # vtable de TObjPlayer, slot 1
UPDATE = 0x8C0216F4                             # TObjPlayer_update
TALON = 0x8C2B7E00
DONNEES = 0x8C2EC000
TAMPON = 0x8C2EC040
FIN_TAMPON = 0x8C2EC278

# Source (sh-elf-as -little) ; HEX en est l'assemblage (tests/test_appel_local.py le refait si l'assembleur est là).
SOURCE = """    .little
    .text
start:
    mov.l   L_data, r1
    mov.l   @r1, r0
    tst     r0, r0
    bt      orig
    sts.l   pr, @-r15
    mov.l   r4, @-r15
    mov.l   r5, @-r15
    mov.l   r6, @-r15
    mov.l   r7, @-r15
    mov.l   r8, @-r15
    mov.l   @(4,r1), r4
    mov.l   @(8,r1), r5
    mov.l   @(12,r1), r6
    mov.l   @(16,r1), r7
    mov     #0, r2
    mov.l   r2, @r1
    jsr     @r0
    nop
    mov.l   L_data, r1
    mov.l   r0, @(20,r1)
    mov.l   @(24,r1), r2
    add     #1, r2
    mov.l   r2, @(24,r1)
    mov.l   @r15+, r8
    mov.l   @r15+, r7
    mov.l   @r15+, r6
    mov.l   @r15+, r5
    mov.l   @r15+, r4
    lds.l   @r15+, pr
orig:
    mov.l   L_orig, r0
    jmp     @r0
    nop
    .align 2
L_data: .long 0x8C2EC000
L_orig: .long 0x8C0216F4
"""
HEX = ("0fd1126008201889224f462f562f662f762f862f115412551356145700e222210b40090006d10511165201722611f668f667f666f665f664"
       "264f02d02b40090000c02e8cf416028c")
CODE = bytes.fromhex(HEX)


class Refus(Exception):
    pass


def _mots(b):
    b = bytes(b) + bytes(-len(b) % 4)
    return [struct.unpack_from("<I", b, i)[0] for i in range(0, len(b), 4)]


def ecrire(p, adr, b):
    """Octets en mémoire, par mots (adr aligné sur 4)."""
    assert adr % 4 == 0
    m = _mots(b)
    for k in range(0, len(m), 64):
        p.lua(";".join(f"flycast.memory.write32({adr + 4 * (k + i)},{v})" for i, v in enumerate(m[k:k + 64])))


def installer(p):
    """Pose le talon et branche le slot 1 ; refuse si les zones ne sont pas libres ou si le slot a changé."""
    slot = p.r32(SLOT)
    if slot == TALON and p.lire(TALON, len(CODE)) == CODE:
        return
    if slot != UPDATE:
        raise Refus(f"slot 1 du joueur : {slot:08X}, {UPDATE:08X} attendu")
    for a, n in ((TALON, len(CODE)), (DONNEES, FIN_TAMPON - DONNEES)):
        if any(p.lire(a, n)):
            raise Refus(f"zone {a:08X}..{a + n:08X} non nulle : pas libre dans cette image")
    ecrire(p, TALON, CODE)
    p.lua(f"flycast.memory.write32({SLOT},{TALON})")


def retirer(p):
    if p.r32(SLOT) == TALON:
        p.lua(f"flycast.memory.write32({SLOT},{UPDATE})")


def appeler(p, fn, *args, delai=600):
    """fn(args) au prochain passage du joueur ; rend r0 (32 bits). Panne si rien n'est appelé en `delai` images."""
    if len(args) > 4:
        raise Refus("quatre arguments au plus (r4 à r7)")
    a = [v & 0xFFFFFFFF for v in (*args, 0, 0, 0, 0)[:4]]
    n0 = p.r32(DONNEES + 24)
    r = p.lua(f"""local m = flycast.memory
      for i, v in ipairs({{{','.join(map(str, a))}}}) do m.write32({DONNEES} + 4 * i, v) end
      m.write32({DONNEES}, {fn & 0xFFFFFFFF})
      return function(k)
        if m.read32({DONNEES} + 24) ~= {n0} then return true, string.format("%08x", m.read32({DONNEES} + 20) & 0xFFFFFFFF) end
        if k > {delai} then m.write32({DONNEES}, 0); error("appel jamais fait : le joueur n'est pas mis à jour") end
        return false
      end""", 10 + delai / 20)
    return int(r, 16)
