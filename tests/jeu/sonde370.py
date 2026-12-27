"""Mémoire en ligne (phases 363 à 370, docs/dc/542 §6) : la sonde de charge343.s (syMalloc et tas des objets), déplacée dans la zone libre
8C003000, et le remplissage du tampon des paquets (8C09CE50). poser(p) ; puis creux(p) rend ce qui s'est passé depuis le dernier relevé."""
import pathlib
import struct
import subprocess
import tempfile

ICI = pathlib.Path(__file__).resolve().parent
CODE, ETAT, JOURNAL = 0x8C003000, 0x8C003800, 0x8C003900
OBJETS, MALLOC, TABLE = 0x8C122AC8, 0x8C379C6A, 0x8C379CC4  # THeap_heap_alloc, syMalloc d'origine, sa table
TAMPON, TAILLE_TAMPON = 0x8C47F724, 0xA000                  # octets rejoués après le dernier chargement ; 40 Ko (phase 372)
VIDE = struct.pack("<8I", 0, 0, 0, 0, 0xFFFFFFFF, 0xFFFFFFFF, 0, 0) * 2 + bytes(0x40)


def assembler():
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "c.s").write_text((ICI / "charge343.s").read_text().replace("0x8DF41000", hex(ETAT)).replace("0x8DF41100", hex(JOURNAL)))
        subprocess.run(["sh-elf-as", "--isa=sh4", "-little", "-o", d / "c.o", d / "c.s"], check=True)
        subprocess.run(["sh-elf-objcopy", "-O", "binary", "-j", ".text", d / "c.o", d / "c.bin"], check=True)
        nm = subprocess.run(["sh-elf-nm", d / "c.o"], check=True, capture_output=True, text=True).stdout
        y = {x.split()[2]: int(x.split()[0], 16) for x in nm.splitlines()}
        return (d / "c.bin").read_bytes()[:y["copie"]].ljust(y["copie"], b"\0"), y


def ecrire(p, a, b):
    b += bytes(-len(b) % 4)
    p.lua("local m = flycast.memory " + " ".join(f"m.write32({a + k},{struct.unpack_from('<I', b, k)[0]})" for k in range(0, len(b), 4)))


def poser(p):
    c, y = assembler()
    avant = p.lire(OBJETS, 0x44)
    t = p.r32(p.r32(TABLE))
    assert struct.unpack_from("<H", avant)[0] == 0x5142 and p.r32(t) == MALLOC, "sonde : le jeu n'est pas celui attendu"
    assert len(c) + 0x44 < ETAT - CODE
    ecrire(p, CODE, c + avant)
    ecrire(p, JOURNAL, bytes(0x410))
    ecrire(p, ETAT, VIDE)
    ecrire(p, OBJETS, struct.pack("<4HI", 0xD001, 0x402B, 9, 9, CODE + y["ob"]))
    p.w32(t, CODE + y["sy"])


def creux(p):
    """dict(refus, tas, bloc, tampon) depuis le dernier appel ; tas None si rien n'a été réservé."""
    w = struct.unpack("<17I", p.lire(ETAT, 68))
    r = dict(refus=w[0] + w[8], tas=w[4] * 32 if w[3] else None, bloc=w[5] * 32 if w[3] else None, tampon=p.r32(TAMPON))
    ecrire(p, ETAT, VIDE)
    return r
