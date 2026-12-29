#!/usr/bin/env python3
"""Phase 163 (docs/dc/266-montagne-objets.md) : la Montagne de la phase 161 avec ses objets GC : porte à faisceau,
grand bouton, pièges, barrières infrarouges, caisses de la jungle, nids fumants, anneau de soin, ordinateurs.

Même construction que tools/dc/zone161.py (importé) ; le code des objets est dans ext/zone163.

  python3 -I tools/dc/zone163.py selftest --work DIR
  python3 -I tools/dc/zone163.py build --cdi IN_EP.cdi --gc-files GC_FILES_DIR --gdi DIR [--work DIR]
Les sorties contiennent les deux jeux : hors du dépôt.
"""
import importlib.util
import pathlib
import re
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]


def _load(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


zone161 = _load("zone161")
zone154 = zone161.zone154
zone152, enemy154b = zone154.zone152, zone154.enemy154b
SRCS = [EP2 / "ext" / "zone163" / "objects163.cpp"]
LOAD = 0x8C010000

# type GC -> fabrique (nom de l'extension, ou adresse DC). Les types 0x200.. n'existent pas dans le jeu DC.
CREATE = [(0x0013, 0x8C1A0448),                  # TOHealGeneral_create
          (0x0167, 0x8C14DAB8),                  # TOTrapAncient02R_create
          (0x0202, "ext163_door_create"), (0x0205, "ext163_key_create"), (0x0228, "ext163_trap_create"),
          (0x0210, "ext163_saw_create"), (0x0200, "ext163_box_create"), (0x0203, "ext163_box_ex_create"),
          (0x02B0, "ext163_nest_create")]
TEMPLE_ASSETS = 0x8C2F8C00                       # area_object_asset_lists[0x11]
ASSET_TABLE = "ext163_object_assets"
OWN_ASSETS = ["door", "key", "trap", "saw", "box", "nest"]                       # ext163_NOM_load_assets, ou nom complet
DC_ASSETS = [(0x8C1A03E4, 0x8C1A0428), (0x8C14D180, 0x8C14D1E8)]
KEY_SWITCH = 0xF0                                # premier interrupteur d'étage des grands boutons (libre : contrôlé)
# sons GC (jeu 12) : SE_BREAK .. SE_HUM de objects163.cpp, 0x30070 et suivants
EXTRA_SE = [(0x4BC16, "caisse ou piège brisé"), (0x4B71E, "piège suspendu"), (0x4C611, "grand bouton"),
            (0x4C122, "alarme de la barrière"), (0x4BC21, "ronron de la barrière")]
NEST_SE = (0x16, 0x4BC1C)                        # TContainerAncient01 joue 0x40016 : entrée absente de la banque du Temple
# modèles DC libres repris d'une autre zone (chargés par les classes DC 0x13 et 0x167)
DC_FILES = {"bm_fe_obj_kaifuku_moto.bml": "PSO/GSL_FOREST01.GSL", "bm_fs_obj_o_torabasami.bml": "PSO/GSL_ANCIENT01.GSL",
            # phase 484 : textures de l'anneau de soin et du piège à mâchoires, chargées à part par le jeu (docs/dc/630)
            "fe_obj_kaifuku_moto.pvm": "PSO/GSL_FOREST01.GSL", "fs_obj_o_torabasami.pvm": "PSO/GSL_ANCIENT01.GSL",
            # phase 379 : terminal des arènes, dont l'archive ne l'a pas (docs/dc/585)
            "fe_obj_tanmatu02.bml": "PSO/GSL_FOREST01.GSL", "fe_obj_computer.pvm": "PSO/GSL_FOREST01.GSL"}
DOOR_BOTH = ("--double-names", "singo")          # lampes et faisceau vus de dos : le GC dessine à deux faces (phase 344)
DOOR_TEX = {1: "ts032_beamdoa_singo_aka", 2: "ts032_beamdoa_singo_ao", 7: "ts064_beamdoa_aka", 8: "ts064_beamdoa_ao"}


def key_rule(x):
    """Grand bouton : param4 GC = numéro du drapeau de quête (0..2) -> interrupteur d'étage libre."""
    k = struct.unpack_from("<i", x, 0x34)[0]
    struct.pack_into("<i", x, 0x34, KEY_SWITCH + min(max(k, 0), 2))


def used_switches(objs, evt):
    """Interrupteurs cités par les événements (opcodes 0xA, 0xB) et par les objets placés (param4, param5)."""
    out = {struct.unpack("<H", a)[0] for e in zone152.evt_check(evt) for op, a in e[4] if op in (0xA, 0xB)}
    for x in objs:
        if struct.unpack_from("<H", x)[0] not in (0x0205, 0x008B):      # 0x8B : param4 n'est pas un interrupteur (220 à 280)
            out |= {v & 0xFF for v in struct.unpack_from("<2I", x, 0x34) if v < 0x100}
    return out


def check_assets(u32, img, sym, say):
    a, k = sym[ASSET_TABLE], 0
    while struct.unpack_from("<I", img, TEMPLE_ASSETS - LOAD + 8 * k)[0]:
        k += 1
    same = all(u32(a + 4 * i) == struct.unpack_from("<I", img, TEMPLE_ASSETS - LOAD + 4 * i)[0] for i in range(2 * k))
    want = DC_ASSETS + [(sym[f"{n}_load_assets"], sym[f"{n}_release_assets"])
                         for n in (n if n.startswith("ext") else "ext163_" + n for n in OWN_ASSETS)]
    got = [(u32(a + 8 * (k + i)), u32(a + 8 * (k + i) + 4)) for i in range(len(want))]
    ok = same and got == want and u32(a + 8 * (k + len(want))) == 0
    say(f"- {ASSET_TABLE} ({a:08X}) : {k} paires identiques à {TEMPLE_ASSETS:08X} : {'oui' if same else 'NON'} ; "
        f"{len(want)} ajouts et fin : {'oui' if ok else 'NON'}")
    return ok


def nest_sound(mlt, m, gt, groups, tpl, say):
    from convert import aica, sebank                     # noqa: E402
    S, (entry, gid) = m.bank(4).sosb, NEST_SE
    n0 = len(S.entries)
    if n0 > entry:
        raise SystemExit(f"banque 4 : {n0} entrées, 0x{entry:X} déjà prise")
    while len(S.entries) < entry:
        mlt.add_sample(S, tpl, [0] * zone154.SILENT)
    pcm, rate, _ = sebank.gc_sfx_pcm(groups, gt.sfx_id(gid, zone154.SE_SET))
    pcm = aica.resample(pcm, rate, tpl.rate)
    pcm = pcm[:min(max(aica.active_length(pcm, 256), 1), 0xFFFF)]
    if mlt.add_sample(S, tpl, pcm) != entry:
        raise SystemExit("banque 4 : numéro inattendu")
    say(f"  banque 4 : {n0} -> {len(S.entries)} entrées ; 0x{0x40000 | entry:X} <- GC {gid:#x} (nid fumant, {len(pcm)} éch.)")
    return {4}


def source_text():
    return "\n".join(p.read_text(encoding="utf-8") for p in SRCS)


def bml_list():
    return [l.split() for l in re.findall(r"^// @bml163 (.+)$", source_text(), re.M)]


def njtl(pvm):
    """Liste de textures (NJTL + POF0) faite avec les noms d'un PVM, dans son ordre."""
    flags, n = struct.unpack_from("<HH", pvm, 8)
    step = 2 + 28 * (flags >> 3 & 1) + 2 * (flags >> 2 & 1) + 2 * (flags >> 1 & 1) + 4 * (flags & 1)
    if pvm[:4] != b"PVMH" or not flags & 8:
        raise SystemExit("PVM sans noms")
    names = [pvm[12 + k * step + 2:12 + k * step + 30].split(b"\0")[0] + b"\0" for k in range(n)]
    at, body = 8 + 12 * n, struct.pack("<2I", 8, n)
    for nm in names:
        body += struct.pack("<3I", at, 0, 0)
        at += len(nm)
    body += b"".join(names)
    body += bytes(-len(body) % 4)
    rel = bytes([0x40, 0x42] + [0x43] * (n - 1))         # pointeurs : mot 0, mot 2, puis un tous les trois mots
    rel += bytes(-len(rel) % 4)
    return b"NJTL" + struct.pack("<I", len(body)) + body + b"POF0" + struct.pack("<I", len(rel)) + rel


def free_beam(x):
    """Faisceau de la porte (texture 7) : sans le blocage au bord (0x3000), sinon il disparaît pendant le défilement."""
    old = struct.pack("<2H", 0x3408, 0x4007)
    if x.count(old) != 1:
        raise SystemExit("porte : texture du faisceau introuvable")
    return x.replace(old, struct.pack("<2H", 0x0408, 0x4007))


def models(gc, iso, work, say):
    from convert import bml, gsl, prs                    # noqa: E402
    src = {e.name: e for e in gsl.read((gc / enemy154b.GSL).read_bytes())}
    out = {}

    def conv(name, dst, *opts):
        (work / name).write_bytes(src[name].payload())
        zone152.cli("conv", work / name, dst, "--log", str(dst) + ".log.json", *opts)
        return dst.read_bytes()

    for name, dc, *tex in bml_list():
        arc = bml.read(conv(name, work / ("conv_" + dc), *(DOOR_BOTH if dc == "zone163_door.bml" else ())), False)
        for e in arc.entries:
            if e.name.endswith(".gj"):
                e.name = e.name[:-3] + ".nj"
        if tex:                                          # texture GC à part : mise dans le BML, au premier modèle
            pvm = conv(tex[0], work / (tex[0][:-4] + ".pvm"))
            arc.entries[0].tex, arc.entries[0].tex_dsize = prs.compress(pvm), len(pvm)
            x = arc.entries[0].payload()
            if x[:4] != b"NJCM":
                raise SystemExit(f"{dc} : premier modèle {x[:4]}, attendu NJCM seul")
            x = njtl(pvm) + x                            # sans liste, TBinModel_load_bml saute la lecture des textures
            arc.entries[0].data, arc.entries[0].dsize = prs.compress(x), len(x)
        want = [n for n in re.findall(r'"([\w]+\.njm?)"', source_text()) if n in [e.name for e in arc.entries]]
        if want != [e.name for e in arc.entries]:
            raise SystemExit(f"{dc} : entrées {[e.name for e in arc.entries]}, descripteur {want}")
        if dc == "zone163_door.bml":
            names = [n.decode() for n in re.findall(rb"ts\d{3}_\w+", arc.entries[0].texture()[:1024])]
            if any(names[i] != n for i, n in DOOR_TEX.items()):
                raise SystemExit(f"{dc} : ordre des textures {names}")
            x = free_beam(arc.entries[1].payload())
            arc.entries[1].data, arc.entries[1].dsize = prs.compress(x), len(x)
        data = bml.write(arc, False)
        out["/PSO/" + dc.upper()] = data
        say(f"objet : {name} -> /PSO/{dc.upper()} {len(data)} octets ({len(arc.entries)} entrées)")
    for name, pack in DC_FILES.items():
        data = {e.name: e for e in gsl.read(iso.read_file(pack))}[name].payload()
        out["/PSO/" + name.upper()] = data
        say(f"objet : {name} (DC, {pack}) -> /PSO/{name.upper()} {len(data)} octets")
    for p, data in out.items():                          # lus par le calcul de budget
        (work / p.split("/")[-1]).write_bytes(data)
    return out


def configure(work, gc=None):
    zone161.configure(work, gc)
    zone154.INCLUDES.append(EP2 / "ext" / "zone163" / "core.json")
    zone154.OBJ_CREATE = CREATE
    zone154.OBJ_ASSETS = (ASSET_TABLE, check_assets)
    zone154.EXTRA_SE, zone154.EDIT_MLT, zone154.EXTRA_MODELS = EXTRA_SE, nest_sound, models
    zone152.OBJECTS.update({t: (t, "keep") for t in (0x0013, 0x008B, *(t for t, _ in CREATE))})
    zone152.OBJECTS[0x0205] = (0x0205, key_rule)
    enemy154b.BOX_TYPES = {0x0200, 0x0203, 0x02B0}
    files = enemy154b.quest_files

    def quest_files(z, iso, rom, mapdir, objs, enes, evt, exits, quest):
        busy = used_switches(objs, evt) & set(range(KEY_SWITCH, KEY_SWITCH + 3))
        if busy:
            raise SystemExit(f"interrupteurs {sorted(busy)} déjà pris")
        return files(z, iso, rom, mapdir, objs, enes, evt, exits, quest)

    enemy154b.quest_files = quest_files
    zone154.QUEST.long = ("Take the warp near the\ntelepipe gate: foes, door,\ntraps and boxes of the\n"
                          "Mountain (phase 163).")


if __name__ == "__main__":
    work = zone161.arg("--work") or (zone161.arg("--gdi") and zone161.arg("--gdi").parent / "zone163-work")
    if work and len(sys.argv) > 1 and sys.argv[1] in ("build", "selftest"):
        if "--work" not in sys.argv:
            sys.argv += ["--work", str(work)]
        if EP2 in work.parents or zone154.ROOT in work.parents:
            raise SystemExit(f"{work} : les sorties contiennent le jeu, les garder hors du dépôt")
        work.mkdir(parents=True, exist_ok=True)
        configure(work, zone161.arg("--gc-files"))
    sys.exit(zone154.main())
