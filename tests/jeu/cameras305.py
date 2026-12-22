#!/usr/bin/env python3
"""Phase 305 (docs/dc/425-cameras-q201.md) : les quatre caméras de q201 en jeu (Flycast), étage 16.

  python3 -I tests/jeu/cameras305.py SORTIE ECRAN NUP DISC.gdi COEURS      NUP : nombre de UP jusqu'à « Dream Messenger »

Les scènes sont lancées par leur étiquette (TQuestThread_create_stage), le joueur posé sur leur lieu."""
import json, math, pathlib, struct, sys
R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / "tests/jeu"), str(R / "tools")]
import appel_local as al, banc_gc_dc as B, pilote, visite  # noqa
nomp, ecran, nup, gdi, coeurs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), pathlib.Path(sys.argv[4]), sys.argv[5]
OUT = pathlib.Path(nomp).resolve()
OUT.mkdir(parents=True, exist_ok=True)
FIL = 0x8C173A88                                         # TQuestThread_create_stage(étiquette)
res = {}

def photo(p, n): p.photo(n).replace(OUT / f"{n}.png")
def nom(p, o):
    a = p.r32(o)
    return p.lire(a, 24).split(b"\0")[0].decode(errors="replace") if 0x8C010000 <= a < 0x8D000000 else "?"

with pilote.Partie(gdi, "cameras305-" + OUT.name, ecran, coeurs) as p:
    try:
        p.images(60); p.accelerer(); B.dc_menu_ep2(p, visite); p.images(120)
        ent = [o for o in (p.r32(B.DC_ENTITES + 4 * k) for k in range(min(p.r32(B.DC_NB), 600))) if 0x8C010000 <= o < 0x8D000000]
        g = next(o for o in ent if "Cloakroom" in nom(p, o))
        x, y, z = struct.unpack("<3f", p.lire(g + B.DC["pos"], 12)); a = p.r32(g + 0x64) * math.pi / 0x8000
        j = p.r32(visite.JOUEUR)
        B.dc_ecrire(p, j + B.DC["pos"], struct.pack("<3f", x + 22 * math.sin(a), y, z + 22 * math.cos(a)))
        B.dc_ecrire(p, j + 0x64, struct.pack("<I", (p.r32(g + 0x64) + 0x8000) & 0xFFFF))
        p.images(60); p.bouton("A", apres=90)
        for k in range(2): p.bouton("A", apres=60)
        for k in range(nup): p.bouton("UP", apres=20)
        photo(p, "0-liste")
        for k in range(6): p.bouton("A", apres=60)
        for k in range(60):
            p.images(60)
            if p.r32(visite.MODE + 16) == 0 and p.r32(visite.JOUEUR): break
        p.images(300)
        p.lua("local fm=flycast.memory; fm.write32(0x8C4809CC,16); fm.write32(0x8C4809D8,27); fm.write32(0x8C42D640,1)")
        for k in range(90):
            p.images(60)
            if p.r32(visite.ETAGE) == 16 and p.r32(visite.MODE + 16) == 0 and p.r32(visite.JOUEUR): break
        p.images(500)
        regs = p.r32(0x8C4EBF08); print("étage", p.r32(visite.ETAGE), "registres", hex(regs), flush=True)
        res["quete"] = hex(p.r32(0x8C4EBF00))
        al.installer(p)
        def reg(n): return p.r32(regs + 4 * n)
        def fl(n, k=1): return [round(v, 1) for v in struct.unpack(f"<{k}f", p.lire(regs + 4 * n, 4 * k))]
        def poser(n, v): p.lua(f"flycast.memory.write32({regs + 4 * n},{v})")
        def cam():
            m = p.r32(0x8C47FAC8) & 0xFF; o = p.r32(0x8C30ED28 + 4 * m)
            return [m] + [round(v, 1) for v in struct.unpack("<6f", p.lire(o + 0x40, 24))]
        def aller(x, y, z):
            B.dc_ecrire(p, p.r32(visite.JOUEUR) + B.DC["pos"], struct.pack("<3f", x, y, z)); p.images(120)
        def fil(n): al.appeler(p, FIL, n)
        photo(p, "1-depart"); res["départ"] = cam()
        aller(-1254, 30, 276); photo(p, '1b-lieu')
        fil(281); fil(534); p.images(20); fil(560); p.images(60)
        res["cam1"] = [cam(), fl(212, 6)]; photo(p, "2-cam1")
        poser(218, 1); p.images(60); res["cam2"] = [cam(), fl(219, 6)]; photo(p, "3-cam2")
        poser(211, 1); p.images(60); res["fin12"] = cam()
        aller(-1389, 175, 326)
        fil(187); p.images(20); fil(128); p.images(60); res["cam3"] = [cam(), fl(212, 6)]; photo(p, "4-cam3")
        poser(211, 1); p.images(60); res["fin3"] = cam(); print(json.dumps(res, ensure_ascii=False), flush=True)
        aller(-986, 171, 194)                              # étiquette 129
        poser(98, 0); poser(81, struct.unpack("<I", struct.pack("<f", 3.0))[0])
        fil(635); p.images(20); s = res["cam4"] = []
        for k in range(26):
            s.append([cam(), fl(95, 3), fl(87)[0], reg(98), reg(211)])
            if k in (0, 4, 8, 12, 16, 20): photo(p, f"5-cam4-{k:02d}")
            if reg(211) == 1: break
            p.images(240)
        photo(p, "6-fin")
        print(json.dumps(res, ensure_ascii=False), flush=True)
    except Exception as e:  # noqa
        res["panne"] = repr(e); print(res["panne"], flush=True); photo(p, "panne")
(OUT / "r.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
