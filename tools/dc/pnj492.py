#!/usr/bin/env python3
"""Phase 492 (docs/dc/638-pnj-places-reservees.md) : places de l'équipe que les scripts de quête prennent pour leurs PNJ.

  python3 -I tools/dc/pnj492.py inventaire --gdi DISC.gdi [--quetes DIR] [--json SORTIE]
      PNJ créés par chaque script : disque (/PSO/QUEST/*_E.BIN) et quêtes DC servies (DIR : *-dc-*.bin/.bind, newserv).
  python3 -I tools/dc/pnj492.py servies DIR
      table des quêtes servies, à comparer à SERVIES (ci-dessous) ; code de sortie 1 si elle diffère.
  python3 -I tools/dc/pnj492.py modeles [--gdi DISC.gdi] [--quetes DIR]
      phase 499 : modèles de npcplayerchar.dat employés par les scripts (disque, quêtes servies) ; libres ; SERVIES_MODELES.
  python3 -I tools/dc/pnj492.py opcodes --out custom-quest-opcodes.json
      nos opcodes de quête (tools/dc/quest216.py NEW_OPS), au format de newserv (system/tables/custom-quest-opcodes.json) :
      sans eux, newserv lit mal la suite d'un script qui en contient.

Opcodes DC qui créent un joueur PNJ (table 8C3235C8 ; doc 637 §2) :
  0x60 npc_crt, 0x66 npc_crp, 0x7B npc_crtpk : place 1 ; 0x7D npc_crptalk : place 3 ;
  0x7C npc_crppk : place = registre +6 ; 0x7F npc_crp_id : registre +5 ; 0xCE npc_crptalk_id : registre +6.
Valeur d'un registre : dernière écriture plus haut dans la même étiquette (leti, let suivi, set, clear) ; sinon toutes les
valeurs écrites dans le script (union) ; un calcul (add, pop…) : inconnue, donc les trois places.

Table du jeu (ext/guichet406, ext492_places) : numéro de l'en-tête du script (+0x12) -> masque des places 1 à 3 (bit k = place k).
Deux scripts au même numéro : union. tools/dc/guichet406.py l'écrit à la construction (BEFORE_CODE de zone154) : quêtes du disque
de l'image construite, plus les quêtes servies (--quetes-servies DIR, sinon SERVIES).
"""
import argparse
import collections
import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]

# opcode : (nom, registre de la place (décalage) ou place fixe négative, registre du modèle)
OPS = {0x60: ("npc_crt", -1, None), 0x66: ("npc_crp", -1, 5), 0x7B: ("npc_crtpk", -1, None),
       0x7D: ("npc_crptalk", -3, 5), 0x7C: ("npc_crppk", 6, 5), 0x7F: ("npc_crp_id", 5, 6),
       0xCE: ("npc_crptalk_id", 6, 5)}
PK = {0x7B, 0x7C}
TALK = {0x7D, 0xCE}                                        # QNpcPlayer, type 6, créé sur place (pas de 6x69)
CALLS = {0xF8D8, 0xF8D9}                                   # call1, call2 (ext/quest323) : opcode donné en premier argument
WRITE_ARITH = set(range(0x0A, 0x28)) - {0x13, 0x14, 0x15, 0x16, 0x17}   # écrivent args[0] (calculs) : valeur inconnue
TOUTES = 0b1110                                            # places 1, 2, 3
FIN = 0xFFFF                                               # fin de la table du jeu

# Quêtes servies (DC, newserv) : numéro de l'en-tête -> masque. Relu par « servies DIR » (tests/test_pnj492.py) ; doc 638 §3.
SERVIES = {
    1: 0b1010, 2: 0b1000, 4: 0b1010, 5: 0b0010, 8: 0b0010, 9: 0b1010, 11: 0b1010, 12: 0b1110, 13: 0b1110, 14: 0b1110,
    16: 0b1010, 17: 0b1110, 18: 0b1010, 19: 0b0010, 20: 0b0110, 21: 0b1110, 22: 0b1110, 23: 0b0010, 24: 0b1110, 25: 0b1110,
    70: 0b1010, 71: 0b1110, 72: 0b1110, 73: 0b1110, 81: 0b1110, 82: 0b1010, 295: 0b1000, 477: 0b1110, 486: 0b1110,
}

# Phase 499 (doc 645) : modèles de npcplayerchar.dat employés par les quêtes servies (créations et npc_param), relus par
# « modeles DIR » ; le guichet réécrit trois modèles hors de cette liste et hors de celle des quêtes du disque.
SERVIES_MODELES = frozenset({
    0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32,
    33, 34, 36, 37, 38, 39, 41, 42, 43, 45, 47, 48, 49, 50, 52, 53, 54, 59, 60, 61, 63,
})


def _load(n):
    if n not in sys.modules:
        s = importlib.util.spec_from_file_location(n, HERE / f"{n}.py")
        sys.modules[n] = importlib.util.module_from_spec(s)
        s.loader.exec_module(sys.modules[n])
    return sys.modules[n]


class Contexte:
    def __init__(self, rom=None):
        self.q216, self.q452, self.q450, z = (_load(n) for n in ("quest216", "quest452", "quest450", "zone144"))
        rom = rom if rom is not None else (EP2 / "decomp/build/baserom.bin").read_bytes()
        self.fmts = z.op_formats(rom)
        self.full = dict(self.fmts)
        for op, (_n, f, _h, _d) in self.q216.NEW_OPS.items():
            self.full.setdefault(self.q216.dc_index(op), (f, None))


def _resolve(prog, label_of, k, lab, n, depth=0):
    """Valeur(s) du registre n avant l'instruction k : int (même étiquette), frozenset (valeurs écrites ailleurs), None (inconnue)."""
    for i in range(k - 1, -1, -1):
        b, op, args = prog[i]
        if label_of(b) != lab:
            break
        if args and args[0] == n:
            if op == 0x09:
                return args[1]
            if op == 0x10:
                return 1
            if op == 0x11:
                return 0
            if op == 0x08:
                return _resolve(prog, label_of, i, lab, args[1], depth + 1) if depth < 4 else None
            if op in WRITE_ARITH:
                return None
    vals = set()
    for i, (b, op, args) in enumerate(prog):
        if not args or args[0] != n:
            continue
        if op == 0x09:
            vals.add(args[1])
        elif op in (0x10, 0x11):
            vals.add(int(op == 0x10))
        elif op == 0x08:
            if depth >= 4:
                return None
            w = _resolve(prog, label_of, i, label_of(b), args[1], depth + 1)
            if w is None:
                return None
            vals |= set(w) if isinstance(w, frozenset) else {w}
        elif op in WRITE_ARITH:
            return None
    return frozenset(vals) if vals else None


def _programme(raw, ctx):
    """(Quest, instructions (adresse, opcode, arguments), étiquette d'une adresse)."""
    q216 = ctx.q216
    q = q216.Quest(raw)
    code = bytes(q.code)
    prog = q216.disasm(code, q.labels, ctx.full, ctx.q452.data_spans(code, q.labels, ctx.fmts))
    starts = sorted((o, i) for i, o in enumerate(q.labels) if o != 0xFFFFFFFF)

    def label_of(a):
        lab = None
        for o, i in starts:
            if o > a:
                break
            lab = i
        return lab
    return q, prog, label_of


def scan(raw, ctx):
    """(Quest, PNJ créés) ; un PNJ : dict(at, op, label, slot (int, liste triée ou None), modele, pk, parle)."""
    q, prog, label_of = _programme(raw, ctx)
    out = []
    for k, (a, op, args) in enumerate(prog):
        if op in CALLS and args and args[0] in OPS:
            out.append(dict(at=a, op=OPS[args[0]][0], label=label_of(a), slot=None, modele=None, pk=args[0] in PK,
                            parle=args[0] in TALK))
            continue
        if op not in OPS:
            continue
        name, sreg, treg = OPS[op]
        lab = label_of(a)
        slot = -sreg if sreg < 0 else _resolve(prog, label_of, k, lab, args[0] + sreg)
        tmpl = (args[1] if len(args) > 1 else None) if treg is None else _resolve(prog, label_of, k, lab, args[0] + treg)
        slot = sorted(slot) if isinstance(slot, frozenset) else slot
        tmpl = sorted(tmpl) if isinstance(tmpl, frozenset) else tmpl
        out.append(dict(at=a, op=name, label=lab, slot=slot, modele=tmpl, pk=op in PK, parle=op in TALK))
    return q, out


NPC_PARAM = 0xDF                                           # npc_param (réglages d'IA, 8C111B90) : arguments poussés (étiquette, modèle)


def modeles(raw, ctx):
    """Phase 499 (doc 645) : modèles de npcplayerchar.dat qu'un script emploie : créations (npc_crt…), npc_param.
    Rend (ensemble, inconnu) ; inconnu : une création ou un npc_param dont le modèle n'est pas lisible (tous possibles)."""
    q, prog, label_of = _programme(raw, ctx)
    vus, inconnu = set(), False
    for k, (a, op, args) in enumerate(prog):
        if op in CALLS and args and args[0] in OPS:
            inconnu = True
            continue
        if op == NPC_PARAM:
            if len(args) == 2 and isinstance(args[1], int):
                vus.add(args[1])
            else:
                inconnu = True
            continue
        if op not in OPS:
            continue
        _n, _s, treg = OPS[op]
        m = (args[1] if len(args) > 1 else None) if treg is None else _resolve(prog, label_of, k, label_of(a), args[0] + treg)
        if m is None:
            inconnu = True
        else:
            vus |= set(m) if isinstance(m, frozenset) else {m}
    return vus, inconnu


def modeles_des_quetes(fichiers, servies, ctx):
    """{modèle : [quêtes]} pour les scripts du disque ({chemin : octets}) et les quêtes DC servies (dossier ou None) ;
    et la liste des quêtes au modèle illisible."""
    out, floues = collections.defaultdict(list), []
    todo = [(p.split("/")[-1], raw) for p, raw in sorted(fichiers.items())]
    if servies:
        for (cat, name), p in fichiers_servis(servies).items():
            raw = p.read_bytes()
            todo.append((f"{cat}/{name}", ctx.q450.unprs(raw) if p.suffix == ".bin" else raw))
    for nom, raw in todo:
        vus, inconnu = modeles(raw, ctx)
        for m in vus:
            out[m].append(nom)
        if inconnu:
            floues.append(nom)
    return dict(out), floues


def masque(pnj):
    """Places 1 à 3 que ces créations peuvent prendre ; une place inconnue : les trois."""
    m = 0
    for o in pnj:
        s = o["slot"]
        if s is None:
            return TOUTES
        for v in (s if isinstance(s, list) else [s]):
            if 1 <= v <= 3:
                m |= 1 << v
    return m


def fusion(*tables):
    out = collections.defaultdict(int)
    for t in tables:
        for n, m in t.items():
            out[n] |= m
    return {n: m for n, m in sorted(out.items()) if m}


def table_fichiers(fichiers, ctx):
    """{chemin du disque : octets} (fichiers /PSO/QUEST/*_E.BIN) -> ({numéro : masque}, {nom : (numéro, titre, pnj)})."""
    t, detail = {}, {}
    for p, raw in sorted(fichiers.items()):
        q, pnj = scan(raw, ctx)
        detail[p.split("/")[-1][:-6]] = (q.number, q.title.strip(), pnj)
        t[q.number] = t.get(q.number, 0) | masque(pnj)
    return t, detail


def quetes_du_disque(liste, lire):
    """Chemins /PSO/QUEST/*_E.BIN parmi liste, lus par lire(chemin)."""
    return {p: lire(p) for p in sorted(liste) if re.fullmatch(r"/?PSO/QUEST/\w+_E\.BIN", p)}


def fichiers_servis(d):
    """{(catégorie, nom) : chemin} : première langue (ordre e, j, g, f, s) de chaque quête DC servie."""
    files = collections.defaultdict(list)
    for p in sorted(pathlib.Path(d).rglob("*-dc-*.bin*")):
        m = re.match(r"(.+)-dc-([a-z])\.(bin|bind)$", p.name)
        if m:
            files[(p.parent.name, m.group(1))].append((m.group(2), p))
    return {k: sorted(v, key=lambda x: "ejgfs".find(x[0]) if x[0] in "ejgfs" else 9)[0][1] for k, v in sorted(files.items())}


def table_servies(d, ctx):
    t, detail = {}, {}
    for (cat, name), p in fichiers_servis(d).items():
        raw = p.read_bytes()
        if p.suffix == ".bin":
            raw = ctx.q450.unprs(raw)
        q, pnj = scan(raw, ctx)
        detail[f"{cat}/{name}"] = (q.number, q.title.strip(), pnj)
        t[q.number] = t.get(q.number, 0) | masque(pnj)
    return t, detail


def source_c(table):
    """Initialiseur C de ext492_places (numéro, masque), terminé par FIN."""
    rows = [f"{{{n}, 0x{m:X}}}" for n, m in sorted(table.items()) if m] + [f"{{0x{FIN:X}, 0}}"]
    return ", ".join(rows)


# --- opcodes pour newserv -------------------------------------------------------------------------------------------
F_DC_V2 = 0x20
# Sens de chaque argument « B » (registre) : W écrit, RW lu puis écrit, R lu ; « T<n> » écrit n registres à partir de lui.
# Autres lettres : L I32, W I16, S CSTRING (formats de NEW_OPS). Lu dans les sources ext/ de chaque opcode.
SENS = {
    "get_player_room": "W", "stack_push": "R", "stack_pop": "W", "ftoi": "W R", "fadd": "RW R", "faddi": "RW",
    "fsubi": "RW", "players": "T4", "p_dead_reg": "W R", "modi": "RW", "stack_pushm": "R", "stack_popm": "W",
    "itof": "W R", "fsub": "RW R", "fmul": "RW R", "fdiv": "RW R", "get_item_count": "R W", "get_player_level": "R W",
    "get_section_id": "R W", "get_player_hp_tp": "R T4", "get_coord_player_detect": "R T4", "set_slot_invincible": "R R",
    "add_damage_to": "R R", "restore_hp": "R", "fixed_camera_f": "R R", "pl_add_meseta_r": "R R",
    "get_player_room_r": "R T2", "fmuli": "RW", "call1": "I R", "call2": "I R", "message_r": "R", "chat_bubble": "R",
    "run_to_coord": "R", "slot_status": "R W", "locked_camera": "R R", "freeze_layers": "R", "npc_line": "R R",
    "counter_get": "R W", "counter_set": "R R", "item_pick": "W", "item_info": "R T12", "item_remove": "R",
    "pad_held": "R W", "guildcards": "W", "camera_path": "R R", "item_open": "R", "quest_exit": "", "restore_tp": "R",
    "get_slot_meseta": "T2", "xbtn_call": "R", "xbtn_set": "R", "image": "", "keyword": "W", "fparticle": "R",
    "sincos": "W R", "veil": "R",
}
TYPES = {"R": "R_REG", "W": "W_REG", "RW": "RW_REG", "I": "I8"}


def opcodes():
    q216 = _load("quest216")
    out = []
    for op, (name, fmt, _h, _d) in sorted(q216.NEW_OPS.items()):
        sens = SENS[name].split()
        args = []
        for c in fmt:
            if c == "B":
                s = sens.pop(0)
                if s.startswith("T"):
                    args.append({"Type": "W_REG_TUPLE_FIXED", "RegCount": int(s[1:])})
                else:
                    args.append({"Type": TYPES[s]})
            else:
                args.append({"Type": {"L": "I32", "W": "I16", "S": "CSTRING"}[c]})
        if sens:
            raise SystemExit(f"{name} : sens en trop {sens}")
        out.append({"Opcode": op, "Flags": F_DC_V2, "Names": [name], "Arguments": args})
    return out


def texte_opcodes():
    """Le fichier de newserv : une définition par ligne, opcode et drapeaux en hexadécimal (JSON de phosg)."""
    rows = []
    for d in opcodes():
        s = json.dumps(d, separators=(", ", ": "))
        s = s.replace(f'"Opcode": {d["Opcode"]}', f'"Opcode": 0x{d["Opcode"]:04X}').replace('"Flags": 32', '"Flags": 0x00000020')
        rows.append("  " + s)
    return ("[\n  // Opcodes of the modified DC v2 disc (V2.5), from pso-v2-ep2 tools/dc/pnj492.py (quest216.NEW_OPS). Without them,\n"
            "  // the disassembler reads the rest of a label that uses one as data.\n" + ",\n".join(rows) + "\n]\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("inventaire")
    a1.add_argument("--gdi", required=True)
    a1.add_argument("--quetes")
    a1.add_argument("--json", type=pathlib.Path)
    a2 = sub.add_parser("servies")
    a2.add_argument("quetes")
    a4 = sub.add_parser("modeles")
    a4.add_argument("--gdi")
    a4.add_argument("--quetes")
    a3 = sub.add_parser("opcodes")
    a3.add_argument("--out", type=pathlib.Path, required=True)
    a = ap.parse_args()
    if a.cmd == "opcodes":
        a.out.write_text(texte_opcodes())
        print(f"{len(opcodes())} opcodes -> {a.out}")
        return 0
    ctx = Contexte()
    if a.cmd == "modeles":
        disque = {}
        if a.gdi:
            iso = _load("gdi_build").GdiIso(a.gdi)
            disque = quetes_du_disque(iso.files, iso.read_file)
        m, floues = modeles_des_quetes(disque, a.quetes, ctx)
        for k in sorted(m):
            print(f"  {k:2} : {len(m[k])} quêtes ({', '.join(sorted(m[k])[:4])}{'…' if len(m[k]) > 4 else ''})")
        print(f"libres : {[k for k in range(64) if k not in m]} ; illisibles : {floues}")
        if a.quetes and not a.gdi:
            print("identique à SERVIES_MODELES" if set(m) == SERVIES_MODELES else "DIFFÉRENT de SERVIES_MODELES")
        return 0
    if a.cmd == "servies":
        t, _d = table_servies(a.quetes, ctx)
        t = fusion(t)
        print("SERVIES = {" + ", ".join(f"{n}: 0b{m:04b}" for n, m in t.items()) + "}")
        same = t == SERVIES
        print("identique à SERVIES" if same else "DIFFÉRENT de SERVIES")
        return 0 if same else 1
    iso = _load("gdi_build").GdiIso(a.gdi)
    td, dd = table_fichiers(quetes_du_disque(iso.files, iso.read_file), ctx)
    res = {"disque:" + k: dict(numero=n, titre=ti, pnj=p) for k, (n, ti, p) in dd.items()}
    ts = SERVIES
    if a.quetes:
        ts, ds = table_servies(a.quetes, ctx)
        res.update({"servie:" + k: dict(numero=n, titre=ti, pnj=p) for k, (n, ti, p) in ds.items()})
    t = fusion(td, ts)
    for k, v in res.items():
        if v["pnj"]:
            print(f"  {k:36} {v['numero']:5} {v['titre'][:30]:30} masque {masque(v['pnj']):04b}")
    print(f"{len(res)} quêtes, {sum(1 for v in res.values() if v['pnj'])} avec des PNJ ; table : {len(t)} numéros")
    print(source_c(t))
    if a.json:
        a.json.write_text(json.dumps(dict(quetes=res, table={str(n): m for n, m in t.items()}), indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
