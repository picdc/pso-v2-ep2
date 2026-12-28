#!/usr/bin/env python3
"""Phase 417 (docs/dc/517-boutique-gallon.md) : q204 « Gallon's Shop », servie par newserv (écrite par tools/dc/quest416.py).

Retouches du script GC avant sa traduction (tools/dc/quest216.py, RETOUCHES), cherchées par motif, jamais par adresse :
- lots et disques de musique : trois leti r11, r12, r13 qui se suivent -> code du DC (tables du projet) ;
- quantité du lot : le script GC la laisse à 0, et au DC item_create2 la garde (« ×0 » dans le sac). Posée avec chaque lot fixe : 1 s'il
  s'empile, 0 sinon (phase 428c, doc 538 §7) ;
- armes de rang S : comparaisons de r111 avec les groupes du GC 0xA5 à 0xA9 -> 0x89 à 0x8D ;
- échange de tous les Photon Drops : le GC supprime en boucle jusqu'à -1. Au DC item_delete2 (B6) ne fait qu'envoyer 6x29, l'objet
  reste dans le sac pendant l'image : boucle sans fin, client déconnecté. Boucle comptée à la place (r141 = nombre lu par F911),
  sans pause : toutes les pièces partent dans la même image que le lot, et START n'en laisse pas la moitié (phase 428b, doc 538) ;
- emballage retiré des deux menus : le Ver.2 n'a pas d'objet emballé.
"""
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]


def _load(name):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


quest216 = _load("quest216")
EXT = EP2 / "ext" / "quest417" / "ext.json"
R = (11, 12, 13)                                          # registres du lot (type, groupe, numéro)
QUANTITE = 16                                             # registre de l'octet 5 du lot, mis à 0 avant le choix
DROPS = 141                                               # registre du nombre de Photon Drops
WEAPON = 111                                              # registre du groupe de l'arme choisie
# bornes et égalités du GC -> DC. 0x89..0xA4 : groupes hors rang S au GC ; plage vide au DC (0x89 suit 0x88).
SRANK = {0xA9: 0x8D, 0xA4: 0x88, 0xA8: 0x8C}
COMPARE = range(0x2D, 0x40)                               # jmpi_*
WRAP = "Wrap an item\n"
# 0xFD guichetier -> 0x1D, comme aux autres salles (quest323, zone194) ; 0x0B : même code au DC
NPCS = {(0x0B, 80): 0x0B, (0xFD, 40): 0x1D}


def empilable(d):
    """Règle du jeu avec la phase 415 (ext415_code_is_stackable) : outils de groupe < 9 sauf les disques, et le groupe 0x10."""
    return d[0] == 3 and (d[1] < 9 and d[1] != 2 or d[1] == 0x10)


def lots(ins, items):
    """Trois leti r11, r12, r13 : code GC -> DC. Disques : leti 3, 0x16 puis let r13, r : numéro ajouté à 030E50."""
    out, k, n = [], 0, 0
    while k < len(ins):
        a = ins[k:k + 3]
        regs = [x[2][0] for x in a if x[1] in (0x08, 0x09)]
        if len(a) == 3 and tuple(regs) == R and a[0][1] == a[1][1] == 0x09:
            fixe = a[2][1] == 0x09
            d = bytes([a[0][2][1], a[1][2][1], a[2][2][1] if fixe else 0]) + bytes(9)
            new = items(d)
            if new is None:
                raise quest216.Refus(f"lot {d[:3].hex()} absent du DC")
            out += [(a[0][0], 0x09, [R[0], new[0]]), (a[1][0], 0x09, [R[1], new[1]])]
            if fixe:
                out += [(a[2][0], 0x09, [R[2], new[2]]), (a[2][0] + 1, 0x09, [QUANTITE, int(empilable(new))])]
            else:
                out += [a[2], (a[2][0] + 1, 0x19, [R[2], new[2]])]
            k, n = k + 3, n + 1
            continue
        out.append(ins[k])
        k += 1
    return out, n


def srank(ins):
    out, n = [], 0
    for at, op, a in ins:
        if op in COMPARE and a[0] == WEAPON and a[1] in SRANK:
            a, n = [a[0], SRANK[a[1]], *a[2:]], n + 1
        out.append((at, op, a))
    return out, n


def suppression(ins):
    """« B6 ; si r149 != -1, recommencer » -> « B6 ; r141 -= 1 ; si r141 > 0, recommencer »."""
    out, n = [], 0
    for at, op, a in ins:
        if op == 0x2F and out[-1][1] == 0xB6 and a[0] == out[-1][2][1] and a[1] & 0xFFFFFFFF == 0xFFFFFFFF:
            out += [(at, 0x1B, [DROPS, 1]), (at + 1, 0x33, [DROPS, 0, a[2]])]
            n += 1
        else:
            out.append((at, op, a))
    return out, n


def sans_emballage(ins):
    """La ligne « Wrap an item » et son étiquette du switch_jmp qui suit la liste."""
    out, n, attend = [], 0, False
    for at, op, a in ins:
        if op == 0x4E and texte(a[0]).startswith(WRAP):
            a, attend = [coupe(a[0])], True
        elif attend and op == 0x40:
            a, attend, n = [a[0], a[1][1:]], False, n + 1
        out.append((at, op, a))
    return out, n


def texte(s):
    return s.decode("latin-1") if isinstance(s, (bytes, bytearray)) else s


def coupe(s):
    return s[len(WRAP):]


def retoucher(ins, menus=2, nom="q204"):
    ins, a = lots(ins, quest216.ITEMS)
    ins, b = srank(ins)
    ins, c = sans_emballage(ins)
    ins, d = suppression(ins)
    if (b, c, d) != (5, menus, 1) or not a:
        raise quest216.Refus(f"{nom} : retouches inattendues ({a} lots, {b} comparaisons, {c} menus, {d} boucles)")
    return ins


# Phase 456 (doc 596) : q219, autre « Gallon's Shop » au même numéro 459 (clé par fichier, quest216.FILE_KEYS) : mêmes retouches,
# « Wrap an item » dans trois menus.
Q219 = quest216.FILE_KEYS[("q219", quest216.Q204)]


def configure(zone154):
    zone154.INCLUDES.append(EXT)
    zone154.INCLUDES.append(EXT.parents[1] / "quest465" / "ext.json")   # phase 465 : F8EA quest_exit (doc 608)
    quest216.RETOUCHES[quest216.Q204] = retoucher
    quest216.RETOUCHES[Q219] = lambda ins: retoucher(ins, 3, "q219")
    quest216.COUNTERS.add(Q219)
    quest216.FORCE_323.add(Q219)
    quest216.SHOPS.add(Q219)
