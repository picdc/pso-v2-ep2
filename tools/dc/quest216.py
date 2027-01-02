#!/usr/bin/env python3
"""Phase 216 (docs/dc/334-quetes-labo-1.md) : traducteur de scripts de quête GC (V3) vers la Ver.2 DC.

  python3 -I tools/dc/quest216.py DOSSIER_DES_QUETES 421 [--rom decomp/build/baserom.bin]

Lit q<N>-gc-e.bin (PRS) d'une copie de quêtes et écrit le rapport de traduction (aucun fichier n'est écrit : les quêtes
construites restent hors du dépôt, c'est tools/dc/zone216.py qui les met dans l'image).

Le format est lu d'après des faits publics (noms d'opcodes, types d'arguments, codes). Aucun code d'un autre outil.

- En-tête : le même au GC et au DC (0x1D4 octets : code, étiquettes, taille, langue, numéro, titre, résumé, texte).
- Arguments : le GC (V3) empile les arguments de certains opcodes (arg_push* 0x48..0x4E) ; le DC les veut en ligne,
  au format de sa table (8C3235C8, lue dans l'image). Un registre empilé devient sa valeur, connue d'un leti du même bloc,
  d'un registre posé une seule fois dans tout le script, ou r250 (get_client_id : 0 hors ligne).
- Opcodes sans équivalent au DC : remplacés (fleti, caméras fixes, chat_box), retirés (set_episode, initial_floor), ou
  confiés à un opcode neuf de l'extension (get_player_room -> F8BC, ext/zone216). Un opcode inconnu arrête tout.
- map_designate_ex : zones et variantes du GC -> zone 0x12 et variantes du DC (Labo : zone 0, variante 1), plus le
  map_designate (C4) que les quêtes DC emploient (comme zone164).
- Drapeau de fin : posé à la réussite s'il manque (5-1 lit 0x213 sans jamais le poser ; les autres posent 0x213 + 2k).
"""
import argparse
import pathlib
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
EP2 = HERE.parents[1]

HEAD = 0x1D4
CLIENT_ID = 0                      # get_client_id hors ligne (local_slot, 8C0E7AB4 game_mode_offline_init)
FIRST_QUEST, END_FLAG = 421, 0x213 # 5-1 ; drapeau de fin de la quête k : 0x213 + 2k (newserv government-console-ep2)

# ---------------------------------------------------------------------------------------------
# Opcodes du GC (V3) employés par les quêtes du Labo : nom, arguments en ligne, arguments empilés.
#   B octet, W mot, L long, F flottant, S chaîne ; « Wn » : W puis n octets ; « Bn » : B puis n mots.
#   empilés : None si l'opcode ne lit pas la pile ; sinon les types attendus, dans l'ordre d'empilement.
# Registres écrits (pour le suivi des constantes) : liste de (rang de l'argument, nombre).
# ---------------------------------------------------------------------------------------------
def _op(name, inline="", pushed=None, writes=()):
    return dict(name=name, inline=inline, pushed=pushed, writes=None if writes is None else list(writes))


GC_OPS = {
    0x00: _op("nop"), 0x01: _op("ret"), 0x02: _op("sync"),
    0x05: _op("va_start"), 0x06: _op("va_end"), 0x07: _op("va_call", "W", pushed="*"),
    0x08: _op("let", "BB", writes=[(0, 1)]), 0x09: _op("leti", "BL", writes=[(0, 1)]),
    0x10: _op("set", "B", writes=[(0, 1)]), 0x11: _op("clear", "B", writes=[(0, 1)]), 0x12: _op("rev", "B", writes=[(0, 1)]),
    0x13: _op("gset", "W"), 0x14: _op("gclear", "W"), 0x15: _op("grev", "W"),
    0x16: _op("glet", "WB"), 0x17: _op("gget", "WB", writes=[(1, 1)]),
    **{k: _op(n, f, writes=[(0, 1)]) for k, n, f in (
        (0x18, "add", "BB"), (0x19, "addi", "BL"), (0x1A, "sub", "BB"), (0x1B, "subi", "BL"), (0x1C, "mul", "BB"),
        (0x1D, "muli", "BL"), (0x1E, "div", "BB"), (0x1F, "divi", "BL"), (0x20, "and", "BB"), (0x21, "andi", "BL"),
        (0x22, "or", "BB"), (0x23, "ori", "BL"), (0x24, "xor", "BB"), (0x25, "xori", "BL"))},
    0x28: _op("jmp", "W"), 0x29: _op("call", "W"), 0x2A: _op("jmp_on", "Wn"), 0x2B: _op("jmp_off", "Wn"),
    **{k: _op(n, f) for k, n, f in (
        (0x2C, "jmp_eq", "BBW"), (0x2D, "jmpi_eq", "BLW"), (0x2E, "jmp_ne", "BBW"), (0x2F, "jmpi_ne", "BLW"),
        (0x30, "ujmp_gt", "BBW"), (0x31, "ujmpi_gt", "BLW"), (0x32, "jmp_gt", "BBW"), (0x33, "jmpi_gt", "BLW"),
        (0x34, "ujmp_lt", "BBW"), (0x35, "ujmpi_lt", "BLW"), (0x36, "jmp_lt", "BBW"), (0x37, "jmpi_lt", "BLW"),
        (0x38, "ujmp_ge", "BBW"), (0x39, "ujmpi_ge", "BLW"), (0x3A, "jmp_ge", "BBW"), (0x3B, "jmpi_ge", "BLW"),
        (0x3C, "ujmp_le", "BBW"), (0x3D, "ujmpi_le", "BLW"), (0x3E, "jmp_le", "BBW"), (0x3F, "jmpi_le", "BLW"))},
    0x40: _op("switch_jmp", "Bn"), 0x41: _op("switch_call", "Bn"),
    0x48: _op("arg_pushr", "B"), 0x49: _op("arg_pushl", "L"), 0x4A: _op("arg_pushb", "B"), 0x4B: _op("arg_pushw", "W"),
    0x4E: _op("arg_pushs", "S"),
    0x50: _op("message", pushed="LS"), 0x51: _op("list", pushed="BS", writes=[("p0", 1)]),
    0x52: _op("fadein"), 0x53: _op("fadeout"), 0x54: _op("sound_effect", pushed="L"), 0x55: _op("bgm", pushed="L"),
    0x5A: _op("window_msg", pushed="S"), 0x5B: _op("add_msg", pushed="S"), 0x5C: _op("message_end"),
    0x5D: _op("gettime", "B", writes=[(0, 1)]), 0x5E: _op("window_msg_end"),
    0x64: _op("npc_talk_off"), 0x65: _op("npc_talk_on"), 0x6A: _op("p_dead", pushed="LL"),
    0x6B: _op("p_disablewarp"), 0x6C: _op("p_enablewarp"), 0x70: _op("p_action_disable"), 0x71: _op("p_action_enable"),
    0x72: _op("disable_movement1", pushed="L"), 0x73: _op("enable_movement1", pushed="L"),
    0x76: _op("set_player_start_position", pushed="LB"), 0x77: _op("p_return_guild"),
    0x80: _op("cam_quake"), 0x82: _op("cam_zmin"), 0x83: _op("cam_zmout"),
    0x87: _op("pos_pipe", "B"), 0x88: _op("if_zone_clear", "BB", writes=[(0, 1)]),
    0x8A: _op("construct_delayed_object", "B"), 0x8C: _op("at_coords_call", "B", writes=[(0, 1)]),
    0x8D: _op("at_coords_talk", "B", writes=[(0, 1)]),
    0x93: _op("set_mainwarp", pushed="L"), 0x95: _op("set_floor_handler", pushed="LL"),
    0x98: _op("hud_hide"), 0x99: _op("hud_show"), 0x9A: _op("cine_enable"), 0x9B: _op("cine_disable"),
    0xA2: _op("set_qt_success", "W"), 0xA8: _op("pl_walk", "B"), 0xB1: _op("thread_stg", "W"),
    0xB4: _op("item_create2", "BB", writes=[(1, 1)]), 0xC0: _op("particle", "B"), 0xC7: _op("show_timer"),
    0xC9: _op("winset_time", "B"), 0xCD: _op("particle_id", "B"),
    0xE1: _op("clear_mainwarp", pushed="L"), 0xE4: _op("warp_on"), 0xE5: _op("warp_off"),
    0xE6: _op("get_client_id", "B", writes=[(0, 1)]), 0xEE: _op("pl_add_meseta2", pushed="L"),
    0xEF: _op("sync_register2", pushed="LL"),
    0xF808: _op("get_difficulty_level_v2", "B", writes=[(0, 1)]), 0xF809: _op("get_number_of_players", "B", writes=[(0, 1)]),
    0xF80A: _op("get_coord_of_player", "BB", writes=[(0, 3)]), 0xF80D: _op("map_designate_ex", "B"),
    0xF828: _op("go_floor", "BB"), 0xF82B: _op("set_switch_flag_sync", pushed="LL"),
    0xF82D: _op("read_switch_flag", "B", writes=[(0, 2)]), 0xF87A: _op("get_chara_class", "BB", writes=[(1, 2)]),
    0xF88A: _op("get_player_state", "BB", writes=[(1, 1)]),
    0xF8BC: _op("set_episode", "L"), 0xF8C6: _op("qexit"), 0xF8D6: _op("fleti_fixed_camera", pushed="B"),
    0xF8D8: _op("default_camera_pos2"), 0xF8D9: _op("set_motion_blur"), 0xF8DF: _op("toggle_freeze_enemies"),
    0xF8E0: _op("unfreeze_enemies"), 0xF8F0: _op("turn_off_bgm_p2"), 0xF904: _op("fleti", "BF", writes=[(0, 1)]),
    0xF923: _op("get_player_room", pushed="LB", writes=[("p1", 2)]),
    0xF925: _op("read_counter", pushed="LB"), 0xF926: _op("write_counter", pushed="LL"),
    0xF92D: _op("add_color_overlay", pushed="LLLLL"), 0xF930: _op("chat_box", pushed="LLLLLS"),
    0xF934: _op("scroll_text", pushed="LLLLLFBS"), 0xF945: _op("initial_floor", pushed="L"),
    0xF94A: _op("olga_flow_is_dead", "B", writes=[(0, 1)]),
}
# Phase 341 (doc 540) : opcodes des quêtes hors ligne de l'épisode 1, présents dans les deux jeux. Noms : gestionnaires du DC
# (decomp, qop_XX). Formes lues dans les scripts GC et vérifiées sur les 21 quêtes que les deux disques ont en commun.
GC_OPS.update({
    0x04: _op("thread", "W"), 0x66: _op("npc_crp", "B"), 0x68: _op("create_pipe", pushed="L"),
    0x69: _op("p_hpstat", pushed="LL", writes=[("p0", 1)]), 0x6D: _op("p_move", "B"), 0x6E: _op("p_look", pushed="L"),
    0x79: _op("npc_talk_pl", "B"), 0x7D: _op("op_7d", "B"), 0x81: _op("cam_adj"), 0x8F: _op("col_npcinr", "B"),
    0x90: _op("switch_on", pushed="L"), 0x91: _op("switch_off", pushed="L"), 0x96: _op("clr_floor_handler", pushed="L"),
    0x97: _op("col_plinaw", "B"), 0xB7: _op("item_check", "BB", writes=[(1, 1)]), 0xB8: _op("setevt", pushed="L"),
    0xC1: _op("npc_text", pushed="LS"), 0xC2: _op("npc_chkwarp"), 0xC4: _op("map_designate", "B"),
    0xCE: _op("npc_crptalk_id", "B"), 0xCF: _op("npc_lang_clean"), 0xD4: _op("start_battlebgm"),
    0xD8: _op("set_eventflag", pushed="LL"), 0xDB: _op("set_returncity"),
    0xF883: _op("get_player_proximity", "BB", writes=[(1, 1)]),
})
# Phase 248 (doc 363) : opcodes de q201 « Dream Messenger » (Côte de nuit). Arguments en ligne : décodeurs de la table GC 804C6E78 ;
# arguments empilés : ceux de l'opcode du DC de même numéro.
GC_OPS.update({
    0x42: _op("stack_push", "B"), 0x43: _op("stack_pop", "B", writes=[(0, 1)]),
    0x78: _op("p_talk_guild", pushed="L"), 0x84: _op("cam_pan", "B"), 0x92: _op("playbgm_epi", pushed="L"),
    0xA1: _op("set_qt_failure", "W"), 0xC8: _op("winend_time"), 0xCB: _op("set_quest_board_handler", pushed="LLS"),
    0xCC: _op("clear_quest_board_handler", pushed="L"), 0xD5: _op("end_battlebgm"), 0xD6: _op("disp_msg_qb", pushed="S"),
    0xD7: _op("close_msg_qb"), 0xEB: _op("enable_bgmctrl", pushed="L"), 0xED: _op("create_bgmctrl"),
    0xF1: _op("leti_fixed_camera", "B"), 0xF2: _op("default_camera_pos1"), 0xF80B: _op("enable_map"),
    0xF80C: _op("disable_map"), 0xF82C: _op("lock_door2", pushed="LL"), 0xF82E: _op("if_switch_pressed", "B", writes=[(0, 3)]),
    0xF902: _op("ftoi", "BB", writes=[(0, 1)]), 0xF903: _op("let_f903", "BB", writes=[(0, 1)]),
    0xF908: _op("fadd", "BB", writes=[(0, 1)]), 0xF909: _op("faddi", "BF", writes=[(0, 1)]),
    0xF90B: _op("fsubi", "BF", writes=[(0, 1)]), 0xF928: _op("get_players_present", "B", writes=[(0, 4)]),
    0xF94B: _op("particle_id_f94b", "B"),
    # sans effet au DC (visuels) : registres écrits inconnus pour le suivi des constantes
    0xF8C7: _op("f8c7", "BB"), 0xF8C8: _op("f8c8", "B"), 0xF8DA: _op("f8da"), 0xF8DB: _op("camera_path_point", pushed="*", writes=[("p4", 4)]),
    0xF8DD: _op("f8dd", "BB", writes=[(1, 1)]), 0xF8F1: _op("f8f1"), 0xF91B: _op("f91b", pushed="*"),
    0xF91C: _op("f91c", pushed="*"), 0xF94C: _op("particle_on_entity", "B"),
})
# Phase 456 (doc 596) : opcodes présents dans les deux jeux, même numéro (formes : décodeurs des deux tables, newserv pour les noms).
# F8EF ne fait rien au GC (nop) : retiré.
GC_OPS.update({
    0xE7: _op("get_leader_id", "B", writes=[(0, 1)]), 0xE8: _op("set_eventflag2", pushed="LL"),
    0xEC: _op("update_switch_flag", "B"), 0xF855: _op("set_ult_map"), 0xF856: _op("unset_ult_map"),
    0xF873: _op("dark_falz_is_dead", "B", writes=[(0, 1)]), 0xF8EF: _op("nop_f8ef"),
})
# Phase 446 (doc 612) : opcodes du GC seul des quêtes E, et deux du DC à apprendre (B5, F838/F839).
OPS_446 = {
    0x26: _op("mod", "BB", writes=[(0, 1)]), 0xB5: _op("item_delete", "BB"),
    0xF838: _op("shrink", "B"), 0xF839: _op("unshrink", "B"),
    0xF8CB: _op("clear_slot_invincible", "B"), 0xF8E4: _op("restore_tp", "B"), 0xF90F: _op("fdivi", "BF", writes=[(0, 1)]),
    0xF8EE: _op("call_image_data", pushed="LW"),
    0xF914: _op("set_palettex_callback", pushed="LW"), 0xF915: _op("activate_palettex", pushed="L"),
    0xF916: _op("enable_palettex", pushed="L"), 0xF917: _op("restore_palettex", pushed="L"), 0xF918: _op("disable_palettex", pushed="L"),
    0xF91F: _op("get_slot_meseta", "B", writes=[(0, 2)]), 0xF92B: _op("prevent_item_select", "B"),
    0xF93D: _op("get_lang_setting", pushed="B", writes=[("p0", 1)]),
    0xF946: _op("sin", pushed="BL", writes=[("p0", 1)]), 0xF947: _op("cos", pushed="BL", writes=[("p0", 1)]),
}
GC_OPS.update(OPS_446)
PUSH = {0x48: "R", 0x49: "L", 0x4A: "B", 0x4B: "W", 0x4E: "S"}

# Opcodes neufs du DC (ext/zone216) : opcode -> (nom, format DC, gestionnaire de l'extension, décodeur de l'image)
NEW_OPS = {0xF8BC: ("get_player_room", "LB", "ext216_op_get_player_room", 0x8C16C928),
           # phase 248 (ext/quest248) : pile, flottants, présence des joueurs (q201)
           0xF8BD: ("stack_push", "B", "ext248_op_push", 0x8C16C704), 0xF8BE: ("stack_pop", "B", "ext248_op_pop", 0x8C16C704),
           0xF8BF: ("ftoi", "BB", "ext248_op_ftoi", 0x8C16C730), 0xF8C0: ("fadd", "BB", "ext248_op_fadd", 0x8C16C730),
           0xF8C1: ("faddi", "BL", "ext248_op_faddi", 0x8C16C770), 0xF8C2: ("fsubi", "BL", "ext248_op_fsubi", 0x8C16C770),
           0xF8C3: ("players", "B", "ext248_op_players", 0x8C16C704),
           0xF8C4: ("p_dead_reg", "BB", "ext248_op_p_dead_reg", 0x8C16C730),
           # phase 305 : point d'un trajet de caméra (F8D7..F8E0 : phase 323)
           0xF8E8: ("camera_path", "BBW", "ext248_op_path", 0x8C16CA24)}
# GC -> opcode neuf du DC (phase 248)
GC_TO_NEW = {0x42: 0xF8BD, 0x43: 0xF8BE, 0xF902: 0xF8BF, 0xF908: 0xF8C0, 0xF909: 0xF8C1, 0xF90B: 0xF8C2, 0xF928: 0xF8C3}
FLOAT_OPS = {0xF902: 1, 0xF908: None, 0xF909: 0, 0xF90B: 0}   # opcode -> rang du registre flottant lu (None : les deux)
NO_EFFECT = {0xF8C7, 0xF8C8, 0xF8DA, 0xF8DD, 0xF8F1, 0xF91B, 0xF91C, 0xF94C, 0xF8EF}
# Phases 320 à 322 (docs 440 à 442) : q216, q239, q494 (Côte de nuit, sans le chat). Formats en ligne : décodeurs de la table
# GC 804C6E78 (801F2EEC = B W, les autres comme ci-dessus) ; arguments empilés : ceux de l'opcode DC de même numéro.
# « an » dans writes : nombre de registres = argument n (stack_popm).
OPS_320 = {
    0x27: _op("modi", "BL", writes=[(0, 1)]), 0x44: _op("stack_pushm", "BL"), 0x45: _op("stack_popm", "BL", writes=[(0, "a1")]),
    0x7E: _op("p_look_at", pushed="LL"), 0x89: _op("chk_ene_num", "B", writes=[(0, 1)]),
    0x94: _op("set_obj_param", "BB", writes=[(1, 1)]), 0xA5: _op("set_qt_cancel", "W"), 0xB0: _op("pl_add_meseta", pushed="LL"),
    0xB3: _op("item_create", "BB", writes=[(1, 1)]), 0xB6: _op("item_delete2", "BB", writes=[(1, 12)]),
    0xB9: _op("get_difflvl", "B", writes=[(0, 1)]), 0xBA: _op("set_qt_exit", "W"), 0xD2: _op("enable_mainmenu"),
    0xD3: _op("disable_mainmenu"), 0xE2: _op("pcam_param", "B"), 0xF80E: _op("disable_weapon_drop", pushed="L"),
    0xF879: _op("get_gender", "BB", writes=[(1, 1)]), 0xF881: _op("get_pl_name", "B"),
    0xF88C: _op("get_game_version", "B", writes=[(0, 1)]), 0xF898: _op("shift_left", "BB", writes=[(0, 1)]),
    0xF899: _op("shift_right", "BB", writes=[(0, 1)]), 0xF89A: _op("get_random", "BB", writes=[(1, 1)]),
    0xF8CA: _op("set_slot_invincible", "BB"), 0xF8DE: _op("get_pressed_buttons", "BB", writes=[(1, 1)]),
    0xF8E3: _op("restore_hp", "B"), 0xF8ED: _op("animation_check", "BB", writes=[(1, 1)]),
    0xF8F2: _op("bezier_point", pushed="*", writes=[("p4", 4)]), 0xF8F3: _op("particle2", pushed="*"),
    0xF901: _op("itof", "BB", writes=[(0, 1)]), 0xF90A: _op("fsub", "BB", writes=[(0, 1)]),
    0xF90C: _op("fmul", "BB", writes=[(0, 1)]), 0xF90E: _op("fdiv", "BB", writes=[(0, 1)]),
    0xF911: _op("get_item_count", "BB", writes=[(1, 1)]), 0xF920: _op("get_player_level", pushed="LB", writes=[("p1", 1)]),
    0xF921: _op("get_section_id", pushed="LB", writes=[("p1", 1)]),
    0xF922: _op("get_player_hp_tp", pushed="LB", writes=[("p1", 4)]),
    0xF924: _op("get_coord_player_detect", "BB", writes=[(1, 4)]), 0xF92E: _op("send_statistic", pushed="*"),
    0xF938: _op("add_damage_to", pushed="LL"), 0xF93E: _op("prepare_statistic", pushed="*"),
    0xF93F: _op("enable_keyword_detect"), 0xF940: _op("check_for_keyword", pushed="*", writes=[("p0", 1)]),
    0xF941: _op("get_guildcard_num", pushed="LB", writes=[("p1", 1)]),
}
GC_OPS.update(OPS_320)
# Opcodes neufs du DC (ext/quest320) : F8C5..F8D3. Arguments en ligne seulement ; « joueur » = registre qui le contient.
NEW_OPS.update({
    0xF8C5: ("modi", "BL", "ext320_op_modi", 0x8C16C770),
    0xF8C6: ("stack_pushm", "BL", "ext320_op_pushm", 0x8C16C770),
    0xF8C7: ("stack_popm", "BL", "ext320_op_popm", 0x8C16C770),
    0xF8C8: ("itof", "BB", "ext320_op_itof", 0x8C16C730), 0xF8C9: ("fsub", "BB", "ext320_op_fsub", 0x8C16C730),
    0xF8CA: ("fmul", "BB", "ext320_op_fmul", 0x8C16C730), 0xF8CB: ("fdiv", "BB", "ext320_op_fdiv", 0x8C16C730),
    0xF8CC: ("get_item_count", "BB", "ext320_op_item_count", 0x8C16C730),
    0xF8CD: ("get_player_level", "BB", "ext320_op_level", 0x8C16C730),
    0xF8CE: ("get_section_id", "BB", "ext320_op_section", 0x8C16C730),
    0xF8CF: ("get_player_hp_tp", "BB", "ext320_op_hp_tp", 0x8C16C730),
    0xF8D0: ("get_coord_player_detect", "BB", "ext320_op_detect", 0x8C16C730),
    0xF8D1: ("set_slot_invincible", "BB", "ext320_op_invincible", 0x8C16C730),
    0xF8D2: ("add_damage_to", "BB", "ext320_op_damage", 0x8C16C730),
    0xF8D3: ("restore_hp", "B", "ext320_op_restore_hp", 0x8C16C704),
    0xF8D4: ("fixed_camera_f", "BB", "ext320_op_fixed_camera", 0x8C16C730)})
GC_TO_NEW.update({0x27: 0xF8C5, 0x44: 0xF8C6, 0x45: 0xF8C7, 0xF901: 0xF8C8, 0xF90A: 0xF8C9, 0xF90C: 0xF8CA, 0xF90E: 0xF8CB,
                  0xF911: 0xF8CC, 0xF924: 0xF8D0, 0xF8CA: 0xF8D1, 0xF8E3: 0xF8D3})
PLAYER_OPS = {0xF920: 0xF8CD, 0xF921: 0xF8CE, 0xF922: 0xF8CF, 0xF938: 0xF8D2}   # empilés (joueur, registre ou valeur) -> B B
# Repli (phase 322, q494) : registre empilé connu à l'exécution seulement -> opcode neuf qui lit les registres
REG_OPS = {0xB0: 0xF8D5, 0xF923: 0xF8D6}
REG_ALWAYS = {0xF923}                                     # phase 467 : get_player_room d'un joueur en registre, hors de la phase 320 aussi
NEW_OPS.update({0xF8D5: ("pl_add_meseta_r", "BB", "ext320_op_add_meseta", 0x8C16C730),
                0xF8D6: ("get_player_room_r", "BB", "ext320_op_player_room", 0x8C16C730)})
TWO_REGS = {0xF938, 0xB0}                                # deux registres lus ; sinon joueur lu, puis registre de sortie
# Sans effet au DC (doc 440 §3) : registre écrit -> 0 (opcode -> rang de ce registre : entier en ligne, « pN » empilé)
ZERO_OPS = {0xF8DE: 1, 0xF8ED: 1, 0xF940: "p0", 0xF941: "p1"}
DROP_320 = {0xF8F3, 0xF92E, 0xF93E, 0xF93F}             # particule, statistiques du serveur, détecteur de mots
# Phase 323 (doc 443) : q222 « Seat of the Heart ». Mêmes règles ; formats en ligne : décodeurs de la table GC 804C6E78.
OPS_323 = {
    0x61: _op("npc_stop", pushed="L"), 0x62: _op("npc_play", pushed="L"), 0x63: _op("npc_kill", pushed="L"),
    0x7C: _op("npc_talk_pl", "B"), 0x7F: _op("npc_crptalk", "B"), 0x8B: _op("construct_delayed_enemy", "B"),
    0x8E: _op("npc_coords_call", "B", writes=[(0, 1)]), 0xB2: _op("particle_effect_nc", "B"), 0xC3: _op("create_pipe"),
    0xC5: _op("masterkey_on"), 0xC6: _op("masterkey_off"), 0xD0: _op("del_enemy_bullets"), 0xDF: _op("npc_param", pushed="LL"),
    0xF840: _op("load_npc_data"), 0xF841: _op("get_npc_data", "W"), 0xF85A: _op("equip_item", "B"),
    0xF85B: _op("unequip_item", pushed="LL"), 0xF8C9: _op("run_to_coord", "BB"), 0xF8CC: _op("set_slot_poison", "B"),
    0xF8CD: _op("set_slot_paralyze", "B"), 0xF8CE: _op("set_slot_shock", "B"), 0xF8CF: _op("set_slot_freeze", "B"),
    0xF8D0: _op("set_slot_slow", "B"), 0xF8D1: _op("set_slot_confuse", "B"), 0xF8D4: _op("set_slot_jellen", "B"),
    0xF8D5: _op("set_slot_zalure", "B"), 0xF8D7: _op("fleti_locked_camera", pushed="LB"), 0xF8DC: _op("npc_text_id", "BBW"),
    0xF8E1: _op("freeze_everything"), 0xF8E2: _op("unfreeze_everything"), 0xF90D: _op("fmuli", "BF", writes=[(0, 1)]),
    0xF912: _op("freeze_and_hide_equip"), 0xF913: _op("thaw_and_show_equip"), 0xF931: _op("chat_bubble", pushed="LS"),
}
GC_OPS.update(OPS_323)
# Opcodes neufs du DC (ext/quest323) : F8D7..F8E0.
NEW_OPS.update({
    0xF8D7: ("fmuli", "BL", "ext323_op_fmuli", 0x8C16C770), 0xF8D8: ("call1", "BB", "ext323_op_call1", 0x8C16C730),
    0xF8D9: ("call2", "BBW", "ext323_op_call2", 0x8C16CA24), 0xF8DA: ("message_r", "BS", "ext323_op_message", 0x8C16CD18),
    0xF8DB: ("chat_bubble", "BS", "ext323_op_bubble", 0x8C16CD18), 0xF8DC: ("run_to_coord", "B", "ext323_op_run", 0x8C16C704),
    0xF8DD: ("slot_status", "BB", "ext323_op_status", 0x8C16C730),
    0xF8DE: ("locked_camera", "BB", "ext323_op_lockcam", 0x8C16C730),
    0xF8DF: ("freeze_layers", "B", "ext323_op_freeze", 0x8C16C704),
    0xF8E0: ("npc_line", "BBW", "ext323_op_npc_line", 0x8C16CA24)})
# Phase 416 (doc 516) : compteurs de quête (ext/quest416), numéros internes des quêtes qui s'en servent. Les autres gardent
# l'ancienne traduction (lecture 0, écriture retirée) : leurs fichiers ne changent pas.
NEW_OPS.update({0xF8E1: ("counter_get", "BB", "ext416_op_get", 0x8C16C730), 0xF8E2: ("counter_set", "BB", "ext416_op_set", 0x8C16C730)})
Q204 = 459                                                # numéro de l'en-tête de q204 (newserv shops/q204)
COUNTERS = {479, 480, Q204}                               # q223 et q224 (tours Est et Ouest), q204 « Gallon's Shop »
# Phase 417 (doc 517) : q204. Opcodes neufs F8E3 à F8E7 et F8E9 (ext/quest417).
# F93B (emballer) : pas d'objet emballé au Ver.2 ; F944 rend 1 (« s'empile »), le script refuse alors l'objet.
OPS_417 = {
    0xF87B: _op("take_slot_meseta", "BB", writes=[(1, 2)]), 0xF91E: _op("get_guildcard_total", "B", writes=[(0, 1)]),
    0xF92A: _op("open_pack_select"), 0xF92C: _op("get_chosen_item_id", "B", writes=[(0, 1)]),
    0xF939: _op("item_delete_noreturn", pushed="L"), 0xF93A: _op("get_item_info", pushed="LB", writes=[("p1", 12)]),
    0xF93B: _op("wrap_item", pushed="L"), 0xF944: _op("get_item_stackability", pushed="LB", writes=[("p1", 1)]),
}
GC_OPS.update(OPS_417)
NEW_OPS.update({
    0xF8E3: ("item_pick", "B", "ext417_op_pick", 0x8C16C704), 0xF8E4: ("item_info", "BB", "ext417_op_info", 0x8C16C730),
    0xF8E5: ("item_remove", "B", "ext417_op_remove", 0x8C16C704), 0xF8E6: ("pad_held", "BB", "ext417_op_pad", 0x8C16C730),
    0xF8E7: ("guildcards", "B", "ext417_op_cards", 0x8C16C704), 0xF8E9: ("item_open", "B", "ext417_op_open", 0x8C16C704)})
# Phase 465 (doc 608) : F8EA quest_exit, sans code d'extension (ext/quest465 : deux mots de la table F8). Décodeur sans
# argument 8C16C6F0 (celui de 77 et F85C), gestionnaire 8C2087E0 sub6x73_handler : fondu, puis is_in_quest = 0 et ville
# rechargée, comme la sortie au guichet. Pour les quêtes servies (quest452 met QEXIT à F8EA) ; l'image garde 77.
QUEST_EXIT, SUB6X73 = 0xF8EA, 0x8C2087E0
NEW_OPS[QUEST_EXIT] = ("quest_exit", "", SUB6X73, 0x8C16C6F0)
QEXIT = 0x77                                              # traduction de qexit (F8C6 du GC)
FORCE_323 = {Q204}                                        # règles de la phase 323 (joueur dans un registre) sans opcode de q222
SHOPS = {Q204}                                            # boutiques de Gallon (F8DE -> F8E6) ; phase 456 : q219 aussi (quest417)
# Phase 446 (doc 612) : ext/quest446, F8EB à F8F2. F8EE : bits du bouton X, 0x10 = effacer.
NEW_OPS.update({
    0xF8F2: ("sincos", "BBW", "ext446_op_sincos", 0x8C16CA24), 0xF8EB: ("restore_tp", "B", "ext446_op_restore_tp", 0x8C16C704),
    0xF8EC: ("get_slot_meseta", "B", "ext446_op_meseta", 0x8C16C704), 0xF8ED: ("xbtn_call", "BL", "ext446_op_xcall", 0x8C16C770),
    0xF8EE: ("xbtn_set", "BL", "ext446_op_xset", 0x8C16C770), 0xF8EF: ("image", "LL", "ext446_op_image", 0x8C16C810),
    0xF8F0: ("keyword", "BS", "ext446_op_keyword", 0x8C16CD18), 0xF8F1: ("fparticle", "B", "ext446_op_fparticle", 0x8C16C704)})
# Phase 449 (doc 621) : ext/voile449, F8F3 voile de couleur (GC F92D). Rendu pour les quêtes servies seulement (quest452.served_exit pose
# VEILS) ; l'image, hors ligne, le garde retiré : ses scripts ne changent pas.
NEW_OPS[0xF8F3] = ("veil", "B", "ext449_op_veil", 0x8C16C704)
VEILS = False
KEYWORDS = {485, "q203"}                                  # q229, q232 et q203 : mots tapés ; ailleurs F940 reste à 0 (q216, un secret)
GC_TO_NEW.update({0xF8E4: 0xF8EB, 0xF91F: 0xF8EC})
# Quêtes servies en ligne dont le numéro du joueur local (get_client_id) reste dans son registre. Les autres le figent à 0 (CLIENT_ID,
# hérité du hors ligne) : à plusieurs, leur console B vise le joueur 0 (doc 612 §5). Clés : q203, q087, q211, q229/q232, q230, q235/q236, q488.
LIVE_CLIENT = {"q203", 341, 469, 485, 486, 491, 488}
FPARTICLE = set(LIVE_CLIENT)                             # F8F3 rendu (F8F1) ; ailleurs il reste retiré, comme déjà servi (doc 612 §4)
FORCE_323 |= LIVE_CLIENT
# Phase 447 (doc 614) : quêtes déjà servies où seul le joueur local change (rempli par quest452.served_exit, vide pour l'image). Elles gardent
# leur façon de sauver r1..rn autour d'un va_call (registres libres, ou pile de n mots).
LIVE_ONLY = set()
XBTN = {0xF915: 1, 0xF916: 3, 0xF917: 0x13, 0xF918: 0x12}
NO_EFFECT.add(0xF92B)                                     # grise une ligne de la liste d'objets ; q207 refuse elle-même un doublon
# Phase 456 (doc 596) : (fichier newserv, numéro de l'en-tête) -> clé des tables. q210 et q219 portent le numéro 459 de q204 : sans
# clé, les retouches de q204 s'y appliquaient. q219 est une autre boutique de Gallon (quest417 lui donne ses règles), q210 un événement.
FILE_KEYS = {("q210", Q204): "q210", ("q219", Q204): "q219", ("q203", Q204): "q203", ("q185", 161): "q185"}
# Retouches du script GC avant traduction : numéro -> fonction(instructions) -> instructions (tools/dc/quest417.py)
RETOUCHES = {}
STATUS_323 = {0xF8CC: 0, 0xF8CD: 1, 0xF8CE: 2, 0xF8CF: 3, 0xF8D0: 4, 0xF8D1: 5, 0xF8D4: 8, 0xF8D5: 9}   # rang k de F8DD
CALL_323 = {0x61, 0x62, 0x63, 0x76, 0x7E}                # joueur (ou plus) dans un registre connu à l'exécution : F8D8, F8D9
# Caméra fixe (F8D6) : registres flottants (closure par let et F903) -> F8D4 base, masque des registres qui tiennent les bits
# d'un flottant (les autres : entiers arrondis, comme au Labo). Le Labo n'a aucun opcode flottant : sa traduction ne change pas.
# Phase 305 (doc 425) : q201 aussi (quatre caméras lisaient des bits de flottant comme des entiers).


def float_closure(ins, regs):
    """regs, étendu aux registres reliés par let (08) ou F903 : ils tiennent la même représentation."""
    out, links = set(regs), [tuple(a[:2]) for _at, op, a in ins if op in (0x08, 0xF903)]
    grew = True
    while grew:
        grew = False
        for a, b in links:
            if (a in out) != (b in out):
                out |= {a, b}
                grew = True
    return out


def routine(ins, labels, label):
    """Instructions atteintes depuis une étiquette, sans entrer dans les appels."""
    rank, todo, seen = {at: k for k, (at, _o, _a) in enumerate(ins)}, [label], set()
    while todo:
        n = todo.pop()
        k = rank.get(labels[n]) if n < len(labels) else None
        while k is not None and k < len(ins) and k not in seen:
            seen.add(k)
            _at, op, a = ins[k]
            if op in (0x28, 0x2C, 0x2D, 0x2E, 0x2F) or 0x30 <= op <= 0x3F:      # jmp, jmp_*, jmpi_* : étiquette en dernier
                todo.append(a[-1])
            elif op == 0x40:                                                   # switch_jmp
                todo += a[1]
            if op in (0x01, 0x28, 0x40):
                break
            k += 1
    return [ins[k] for k in sorted(seen)]


def float_arguments(ins, labels, regs, part=False):
    """Registres empilés pour va_call dont la fonction appelée fait un flottant (r1..rn) : même représentation que l'argument.
    Phase 324 (doc 443 §10) : les travellings de q222 passaient l'entier de r219..r224 à fsub, la caméra devenait NaN."""
    out, args, known = set(), [], {}
    for _at, op, a in ins:
        if op in PUSH:
            args.append((op, a[0]))
            continue
        if op == 0x07:
            if a[0] not in known:
                body = routine(ins, labels, a[0])
                known[a[0]] = float_closure(body, float_registers(body) | (fparticle_registers(body) if part else set()))
            out |= {r for k, (push, r) in enumerate(args) if push == 0x48 and k + 1 in known[a[0]]}
        args = []
    return set(regs) | out


# Opcodes du GC sans équivalent : traduction (rapport « remplacés » ou « retirés »)
REPLACED = {0xF904: "leti (valeur arrondie)", 0xF8D6: "F1 leti_fixed_camera", 0xF8D8: "F2 default_camera_pos1",
            0xF930: "5A window_msg (texte seul)", 0xF923: "F8BC get_player_room (ext/zone216)",
            0xF80D: "C4 map_designate + F80D (zones du DC)", 0xA8: "A8 pl_walk (L L : registre, 0)",
            0xC0: "C0 particle (L L : registre, 0)", 0xCD: "CD particle_id (L L : registre, 0)",
            0xF934: "leti r, 1 (fin du défilement ; texte non montré : les fenêtres du DC attendent un bouton)"}
DROPPED = {0xF8BC: "set_episode (F80D vers 0x12 met le mode 2)", 0xF945: "initial_floor (toujours 0)",
           0xF8DF: "toggle_freeze_enemies (fin du temps : le joueur part aussitôt)", 0xF8E0: "unfreeze_enemies",
           0xF8D9: "set_motion_blur (effet d'image seul ; 8-2)"}
# va_start, arguments empilés, va_call L, va_end (8-3) : les arguments vont dans r1, r2… le temps de l'appel. Au DC : copie de
# r1..rn dans des registres libres, leti r1..rn, call L, puis remise de r1..rn.
# olga_flow_is_dead r (8-3) : gget 0x57 (posé à la mort d'Olga Flow, ext/enemy193, phase 193). La quête efface 0x56 au départ ;
# 0x57 l'est aussi à ce point (sinon une victoire du jeu libre compterait) ; la garde des drapeaux (phase 216) le rend à la fin.
OLGA_DEAD, OLGA_SEEN = 0x57, 0x56
REPLACED[0xF94A] = "gget 0x57 (mort d'Olga Flow, phase 193) ; gclear 0x57 avec celui de 0x56"
# Fin de la 8-3 (phase 219) : compteurs de quête (F925, F926 : une case par difficulté, rien ne la lit au DC), voile noir
# (F92D), arrêt de la musique (F8F0), qexit (F8C6 : fin de quête, retour au Labo).
REPLACED[0xF925] = "read_counter -> leti r, 0 (pas de compteurs de quête au DC)"
REPLACED[0xF8C6] = "qexit -> 77 p_return_guild (retour à l'étage 0, le Labo)"
DROPPED[0xF926] = "write_counter (pas de compteurs de quête au DC)"
DROPPED[0xF92D] = "add_color_overlay (voile noir avant « To be continued... »)"
DROPPED[0xF8F0] = "turn_off_bgm_p2 (la quête joue bgm 0 juste après)"
REPLACED[0x05] = "va_start : rien (la copie de r1..rn se fait à va_call)"
REPLACED[0x07] = "va_call : let (copie), leti r1..rn, call"
REPLACED[0x06] = "va_end : let (remise de r1..rn)"
# Opcodes à registre de base : B au GC, « L L » au DC dont le gestionnaire ne lit que le premier (qop_A8_pl_walk, qop_C0_particle,
# qop_CD_particle_id, qop_87_pos_pipe : un seul paramètre, l'indice du registre ; quest_opcodes.cpp de decomp).
REG_LL = {0x66: "npc_crp", 0x6D: "p_move", 0x7D: "op_7d", 0xCE: "npc_crptalk_id",          # phase 341
          0x7C: "npc_talk_pl", 0x7F: "npc_crptalk", 0xA8: "pl_walk", 0xC0: "particle", 0xCD: "particle_id", 0x87: "pos_pipe", 0x84: "cam_pan"}
# Défauts d'origine relevés à la main (phase 217), par numéro de quête :
# - REG_HINTS : registre empilé sans leti dans son bloc, posé plusieurs fois ailleurs. 6-4 (429), 0x2641 : r115 est
#   l'interrupteur 0x73 posé au début (la 5-4, même passage, l'écrit juste avant) ;
# - LABEL_FIXES : étiquette absente visée par un saut. 5-3 (423), menu des fiches d'ennemis : la 8e ligne « Indi Belra »
#   vise 0x8A9 (hors table) ; son texte est à l'étiquette 0x84F, qui suit 0x849..0x84E.
# - LABEL_ADD : étiquette visée mais absente de la table (phase 218). 7-2 (432) : set_qt_success vise 0x14, qui n'existe pas ;
#   la récompense (switch_call r252 des méseta, comme 0x14 dans 7-1 et 7-3) est à 0x00ED, sans étiquette.
REG_HINTS = {429: {115: 0x73}}
LABEL_FIXES = {423: {0x8A9: 0x84F},
               16: {255: 1}}     # phase 341 : « si r253 = 1 », jamais posé ; étiquette 255 absente -> 1 (ret)
LABEL_ADD = {432: {0x14: 0x00ED},
             "q185": {0x14: 0x00F9}}   # phase 467 : 4-1 de l'épisode 1 (numéro 161 dans son en-tête), même défaut ; récompense à 0x00F9
# Clés de la jungle (phase 218). Au GC, le grand bouton (TOKeyJungleMain, param4 k = 0..2) pose le drapeau de quête 0x46 + k ;
# au DC (phase 163) il pose l'interrupteur KEY_SWITCH + k de son étage, sans rien écrire dans la sauvegarde. KEYS : numéro de
# quête -> {drapeau: étage du bouton}, rempli d'après le .dat (zone218). Chaque gget d'un de ces drapeaux lit aussi
# l'interrupteur : gget F, r ; leti t, étage ; leti t+1, interrupteur ; F82E t (t+2 = posé ?) ; or r, t+2.
KEY_FLAG, KEY_SWITCH = 0x46, 0xF0
KEYS = {}
# Récompenses (phase 218) : fonction(12 octets GC) -> 12 octets DC, ou None si l'objet n'existe pas au DC. None : codes gardés.
ITEMS = None
FLOOR_PUSHED = {0x95: 0, 0xF82B: 0}                        # opcode -> rang de l'argument empilé qui est un étage
FLOOR_REG = {0x88: 1, 0xF828: 1}                           # opcode -> rang de l'argument registre qui pointe l'étage
# Arguments dont la largeur change (GC -> DC) sans changer de sens : opcodes gardés tels quels
SAME_LIMIT = 0xF8BC

# Zones du GC (map_designate_ex : zone, variante) -> (zone DC, variante DC). Étude §1.1 ; MAPS des phases 175 à 199.
GC_AREAS = {(0x12, 0): (0x00, 1),                                     # Labo : variante 1 de la ville (phase 194)
            (0x13, 0): (0x12, 9), (0x13, 1): (0x12, 10), (0x14, 0): (0x12, 11), (0x14, 1): (0x12, 12),
            (0x15, 0): (0x12, 13), (0x15, 1): (0x12, 14), (0x16, 0): (0x12, 15), (0x16, 1): (0x12, 16),
            (0x17, 0): (0x12, 3), (0x18, 0): (0x12, 2), (0x19, 0): (0x12, 4), (0x1A, 0): (0x12, 0), (0x1A, 1): (0x12, 1),
            (0x1B, 0): (0x12, 5), (0x1C, 0): (0x12, 19), (0x1C, 1): (0x12, 20), (0x1D, 0): (0x12, 21), (0x1D, 1): (0x12, 22),
            (0x1E, 0): (0x12, 6), (0x1F, 0): (0x12, 18), (0x20, 0): (0x12, 7), (0x21, 0): (0x12, 8),
            # phase 233 (Lieux) : cartes _02 du Temple et du Vaisseau, pour 5-3 et 6-3 seulement (phase 217)
            (0x13, 2): (0x12, 23), (0x14, 2): (0x12, 24), (0x15, 2): (0x12, 25), (0x16, 2): (0x12, 26),
            # phase 248 : Côte de nuit (q201), variante 27 (doc 359 §4)
            (0x22, 0): (0x12, 27),
            # phase 339 : Fonds marins haut, carte _02 (q224), variante 28 (doc 499)
            (0x1C, 2): (0x12, 28),
            # phase 381 : Fonds marins bas, carte _02 (q497 à q500), variante 29 (doc 608)
            (0x1D, 2): (0x12, 29),
            # phase 322 : la Tour (q494), variante 17 (phase 184 ; les cinq cartes du GC sont identiques)
            (0x23, 0): (0x12, 17), (0x23, 1): (0x12, 17),      # phase 446 : q236 a deux étages de Tour
            # phase 456 (doc 596) : épisode 1, même zone et même variante au DC (cartes des deux jeux identiques, doc 590 §3)
            **{(z, v): (z, v) for z in range(0x12) for v in range(8)}}
# Étages du GC renumérotés au DC (phase 217) : l'étage 15 du DC est le salon (on n'y attaque pas) ; le Gol Dragon y est à 0x10
# en jeu libre (zone190.GOL). Appliqué partout où le script nomme un étage : map_designate_ex, set_floor_handler,
# set_switch_flag_sync, et le registre d'étage de if_zone_clear et de go_floor (leti du même bloc).
FLOOR_MAP = {0xF: 0x10}
Q222 = 477                                                # numéro de l'en-tête de q222 (newserv vr/q222)
# Phase 323 : q222 emploie aussi l'étage 0x10 (Côte de nuit) ; son étage 15 (arène du Gol Dragon) va au 0xE, libre dans la quête.
FLOOR_MAPS = {Q222: {0xF: 0xE}}
# Phase 323 : quête qui garde sa progression par drapeaux si get_game_version rend 4, par compteurs du serveur sinon (sans effet au
# DC). q222 (seul emploi : l'étiquette 6) : 4, donc ses drapeaux 270 à 275, qu'aucune quête du disque DC ne nomme.
GAME_VERSION = {Q222: 4}


class Refus(SystemExit):
    """Traduction impossible : message en clair."""


# ---------------------------------------------------------------------------------------------
# Lecture
# ---------------------------------------------------------------------------------------------

class Quest:
    def __init__(self, raw):
        if len(raw) < HEAD:
            raise Refus("quête : en-tête tronqué")
        code_at, tab_at, size, _u = struct.unpack_from("<4I", raw, 0)
        if code_at != HEAD or not code_at <= tab_at <= size <= len(raw) or (size - tab_at) % 4:
            raise Refus(f"quête : en-tête {code_at:#x} {tab_at:#x} {size:#x} (fichier {len(raw)} octets)")
        self.lang, self.number = raw[0x10], struct.unpack_from("<H", raw, 0x12)[0]
        txt = lambda a, n: raw[a:a + n].split(b"\0")[0].decode("latin-1")      # noqa: E731
        self.title, self.short, self.long = txt(0x14, 0x20), txt(0x34, 0x80), txt(0xB4, 0x120)
        self.code = raw[code_at:tab_at]
        self.labels = list(struct.unpack_from(f"<{(size - tab_at) // 4}I", raw, tab_at))

    @property
    def key(self):
        """Clé des tables de retouches : le numéro de l'en-tête, sauf fichier nommé dans FILE_KEYS (phase 456)."""
        return self.__dict__.get("file_key", self.number)


def gc_quest(raw, name=None):
    """Quest d'un .bin GC, compressé (PRS) ou non. name : nom du fichier newserv (« q219 »), pour FILE_KEYS."""
    if len(raw) >= 4 and struct.unpack_from("<I", raw)[0] == HEAD:
        q = Quest(raw)
    else:
        sys.path.insert(0, str(EP2 / "tools"))
        from convert import prs                         # noqa: E402
        q = Quest(prs.decompress(raw))
    if (name, q.number) in FILE_KEYS:
        q.file_key = FILE_KEYS[(name, q.number)]
    return q


def read_args(code, pc, fmt, float_ok=True):
    out = []
    i = 0
    while i < len(fmt):
        f = fmt[i]
        if f == "B":
            out.append(code[pc]); pc += 1
        elif f == "W":
            out.append(struct.unpack_from("<H", code, pc)[0]); pc += 2
        elif f in "LF":
            out.append(struct.unpack_from("<I" if f == "L" else "<f", code, pc)[0]); pc += 4
        elif f == "S":
            e = code.index(0, pc)
            out.append(bytes(code[pc:e])); pc = e + 1
        elif f == "n":
            n = code[pc]; pc += 1
            w = 1 if fmt[i - 1] == "W" else 2
            out.append([code[pc + k] if w == 1 else struct.unpack_from("<H", code, pc + 2 * k)[0] for k in range(n)])
            pc += w * n
        i += 1
    return out, pc


def decode(q):
    """[(offset, opcode, arguments)] du script GC (balayage linéaire ; le bourrage final de nop est gardé).
    Si le balayage échoue (données entre les fonctions, q201) : découpage par étiquettes (phase 248), q.data = {offset: octets}
    des blocs [étiquette, suivante) qui ne se décodent pas jusqu'à leur fin exacte."""
    q.data = {}
    try:
        return broken_blocks(q, decode_linear(q, q.code, 0, len(q.code)))
    except (Refus, IndexError, struct.error):            # le dernier bloc peut être une donnée (q22 de l'épisode 1)
        pass
    starts = sorted({o for o in q.labels if o != 0xFFFFFFFF} | {0, len(q.code)})
    out = []
    for a, b in zip(starts, starts[1:]):
        try:
            out += decode_linear(q, q.code, a, b, check_labels=False)
        except (Refus, IndexError, struct.error):
            q.data[a] = bytes(q.code[a:b])
    # Phase 320 (q216) : une table de points du trajet de caméra (F8F2, étiquette empilée en dernier) peut se décoder par hasard ;
    # son bloc est une donnée.
    ends = dict(zip(starts, starts[1:]))
    pend, tables = [], set()
    for _at, op, args in out:
        if op == 0xF8F2 and len(pend) == 6 and pend[-1][0] == 0x4B and pend[-1][1] < len(q.labels):
            tables.add(q.labels[pend[-1][1]])
        pend = pend + [(op, args[0])] if op in PUSH else []
    for a in sorted(tables & {x for x, _o, _y in out}):
        out = [x for x in out if not a <= x[0] < ends[a]]
        q.data[a] = bytes(q.code[a:ends[a]])
    # Phase 323 (q222) : textes des répliques (F8DC) et fiches de PNJ (F841) : des données, même décodées par hasard.
    named = tables                                       # données désignées par une instruction : leur forme n'est pas à prouver
    tables = {q.labels[a[-1]] for _at, op, a in out if op in (0xF8DC, 0xF841) and a[-1] < len(q.labels)}
    for a in sorted(tables & {x for x, _o, _y in out}):
        out = [x for x in out if not a <= x[0] < ends[a]]
        q.data[a] = bytes(q.code[a:ends[a]])
    # Phase 446 (q211) : image de call_image_data (F8EE), étiquette empilée en dernier : GVR du GC compressé -> PVR du DC.
    pend, q.images = [], {}
    for _at, op, args in out:
        if op == 0xF8EE and len(pend) == 2 and pend[1][0] in (0x49, 0x4A, 0x4B) and pend[1][1] < len(q.labels):
            q.images[q.labels[pend[1][1]]] = b""
        pend = pend + [(op, args[0])] if op in PUSH else []
    for a in q.images:
        out = [x for x in out if not a <= x[0] < ends[a]]
        q.data[a] = q.images[a] = board_image(bytes(q.code[a:ends[a]]))
        tables.add(a)
    # Phase 446 (q230) : répliques de PNJ dont le numéro d'étiquette passe par un registre (va_call) : un bloc fait de caractères
    # affichables puis de zéros est un texte, même décodé par hasard (« No, … » : 4E empile une chaîne). Du code finit par 01 ou un saut.
    for a in sorted({x for x, _o, _y in out} & set(ends)):
        b = bytes(q.code[a:ends[a]])
        if b[:4].isascii() and b.find(0) >= 4 and data_kind(b) == "texte":
            out = [x for x in out if not a <= x[0] < ends[a]]
            q.data[a] = b
    # Phase 456 (q234) : dernier bloc du script, de forme flottante, sous une étiquette qu'aucun argument ne nomme (ni saut, ni
    # empilement, ni leti) : jamais exécuté, recopié tel quel.
    said = set()                                         # étiquettes possibles : arguments W, listes, valeurs empilées ou posées (L)
    for _at, op, args in out:
        for f, x in zip("L" if op in (0x49, 0x4A, 0x4B) else "" if op in PUSH else GC_OPS[op]["inline"], args):
            if f in "WLn":
                said.update(x if isinstance(x, list) else [x])
    orphans = {a for a in q.data if ends.get(a) == len(q.code) and small_floats(q.data[a])
               and not any(o == a and i in said for i, o in enumerate(q.labels))}
    for a, b in sorted(q.data.items()):
        if a not in named | tables | orphans | getattr(q, "broken", set()) and data_kind(b) is None:
            raise Refus(f"bloc {a:#06x} ({len(b)} octets) : opcode inconnu, et ni du code connu, ni une donnée reconnue")
    out = broken_blocks(q, out)
    starts = {a for a, _o, _x in out} | set(q.data)
    bad = [i for i, o in enumerate(q.labels) if o != 0xFFFFFFFF and o not in starts]
    if bad:
        raise Refus(f"étiquettes hors d'une instruction : {bad[:8]}")
    return out


def board_image(b):
    """Phase 446 : image GVR (PRS) du panneau de la ville (TObjSinBoard, objet 0x1A) -> PVR carré en VQ, comme les textures du DC."""
    sys.path.insert(0, str(EP2 / "tools"))
    from convert import gvm2pvm, prs                      # noqa: E402
    return gvm2pvm.convert_gvr(prs.decompress(b), mips="never")[0]

def named_labels(ins):
    """Étiquettes qu'une instruction peut nommer : arguments W, listes, valeurs empilées ou posées (L)."""
    said = set()
    for _at, op, args in ins:
        for f, x in zip("L" if op in (0x49, 0x4A, 0x4B) else "" if op in PUSH else GC_OPS[op]["inline"], args):
            if f in "WLn":
                said.update(x if isinstance(x, list) else [x])
    return said


def broken_blocks(q, ins):
    """Phase 468 (q180) : un bloc [étiquette, suivante) jamais nommé dont un saut, un appel, un fil ou un switch vise une étiquette
    au-delà de la table est fait d'octets abîmés, lus par hasard comme du code. Il devient une donnée, recopiée telle quelle."""
    starts = sorted({o for o in q.labels if o != 0xFFFFFFFF} | {len(q.code)})
    ends = dict(zip(starts, starts[1:]))
    said = named_labels(ins)
    fixes = LABEL_FIXES.get(getattr(q, "key", None), {})
    broken = set()
    for at, op, args in ins:
        if 0x2C <= op <= 0x3F:
            ts = [args[2]]
        elif op in (0x04, 0x28, 0x29, 0xB1):
            ts = [args[0]]
        elif op in (0x40, 0x41):
            ts = args[1]
        else:
            continue
        if any(fixes.get(x, x) >= len(q.labels) for x in ts):     # LABEL_FIXES (5-3) : étiquette corrigée, pas un bloc abîmé
            a = max((x for x in starts if x <= at), default=None)
            if a is not None and a in ends and not any(o == a and i in said for i, o in enumerate(q.labels)):
                broken.add(a)
    for a in sorted(broken):
        ins = [x for x in ins if not a <= x[0] < ends[a]]
        q.data[a] = bytes(q.code[a:ends[a]])
    q.broken = getattr(q, "broken", set()) | broken
    return ins


def small_floats(b):
    """Phase 456 (q234) : quelques flottants de taille courante (au moins 2), suivis d'au plus 3 octets nuls."""
    n = len(b) // 4
    v = struct.unpack_from(f"<{n}f", b) if n else ()
    return n >= 2 and not any(b[4 * n:]) and all(x == 0 or 1e-3 < abs(x) < 1e5 for x in v)


def data_kind(b):
    """Forme d'un bloc recopié tel quel : « fiche » (PNJ), « texte », « flottants », ou None. Phase 341 (doc 540) : avant, un bloc de
    code à opcode inconnu passait pour une donnée, sans refus."""
    name = b.split(b"\0")[0]
    if len(b) in (80, 84) and 0 < len(name) < 16 and all(0x20 <= c < 0x7F for c in name) and not any(b[len(name):16]):
        return "fiche"
    if len(b) < 256 and name and not any(b[len(name):]) and all(0x20 <= c < 0x7F or c == 0x0A for c in name):
        return "texte"
    n = len(b) // 4
    v = struct.unpack_from(f"<{n}f", b)
    # points de caméra : presque tout est un nombre de taille courante (quelques entiers ou zéros se mêlent aux flottants)
    if n >= 8 and sum(x == 0 or 1e-3 < abs(x) < 1e5 for x in v) >= 0.9 * n:
        return "flottants"
    return None


def decode_linear(q, code, pc, end, check_labels=True):
    out = []
    while pc < end:
        at, op = pc, code[pc]
        pc += 1
        if op in (0xF8, 0xF9):
            op = (op << 8) | code[pc]
            pc += 1
        if op not in GC_OPS:
            raise Refus(f"opcode GC {op:#x} inconnu à {at:#06x} : traduction refusée")
        args, pc = read_args(code, pc, GC_OPS[op]["inline"])
        out.append((at, op, args))
    if pc != end:
        raise Refus(f"instruction à cheval sur {end:#06x}")
    if not check_labels:
        return out
    starts = {a for a, _o, _x in out}
    bad = [i for i, o in enumerate(q.labels) if o != 0xFFFFFFFF and o not in starts]
    if bad:
        raise Refus(f"étiquettes hors d'une instruction : {bad[:8]}")
    return out


# ---------------------------------------------------------------------------------------------
# Registres
# ---------------------------------------------------------------------------------------------

def written(op, args, pushed=()):
    """Registres écrits par une instruction GC (None : inconnu, tous)."""
    d = GC_OPS[op]
    if d["writes"] is None:
        return None
    regs = set()
    for at, n in d["writes"]:
        if isinstance(at, str):
            v = pushed[int(at[1:])]
            if v[0] not in "BL":
                return None
            base = v[1]
        else:
            base = args[at]
        n = args[int(n[1:])] if isinstance(n, str) else n            # phase 320 : stack_popm (« a1 »)
        regs.update((base + k) & 0xFF for k in range(n))
    return regs


def script_constants(ins):
    """{registre: valeur} des registres posés une seule fois dans tout le script, par un leti ; r250 = get_client_id."""
    count, value, client = {}, {}, set()
    pend = []
    for _at, op, args in ins:
        if op in PUSH:
            pend.append((PUSH[op], args[0]))
            continue
        w = written(op, args, pend)
        pend = [] if GC_OPS[op]["pushed"] is not None else pend
        if w is None:
            raise Refus(f"{GC_OPS[op]['name']} : registres écrits inconnus")
        for r in w:
            count[r] = count.get(r, 0) + 1
        if op == 0x09:
            value[args[0]] = args[1]
        if op == 0xE6:
            client.add(args[0])
    out = {r: value[r] for r, n in count.items() if n == 1 and r in value and r not in client}
    out.update({r: CLIENT_ID for r in client if count[r] == 1})
    return out


# ---------------------------------------------------------------------------------------------
# Écriture DC
# ---------------------------------------------------------------------------------------------

def dc_index(op):
    return op if op < 0x100 else 0x100 + (op & 0xFF)


def encode(op, fmt, args):
    out = bytearray([op] if op < 0x100 else [0xF8, op & 0xFF])
    i, k = 0, 0
    while i < len(fmt):
        f = fmt[i]
        if i + 1 < len(fmt) and fmt[i + 1] == "n":
            out += struct.pack("<H" if f == "W" else "<B", args[k])          # tête : W (jmp_on) ou B (switch)
            lst = args[k + 1]
            out.append(len(lst))
            for v in lst:
                out += struct.pack("<B" if f == "W" else "<H", v)           # liste : registres ou étiquettes
            i, k = i + 2, k + 2
            continue
        a = args[k]
        if f == "S":
            if 0 in a or len(a) >= 1024:
                raise Refus(f"chaîne invalide ({len(a)} octets)")
            out += a + b"\0"
        else:
            lim = {"B": 0xFF, "W": 0xFFFF, "L": 0xFFFFFFFF}[f]
            if not (0 <= a <= lim or (f == "L" and -0x80000000 <= a < 0)):
                raise Refus(f"opcode {op:#x} : argument {a:#x} hors du format {f}")
            out += struct.pack({"B": "<B", "W": "<H", "L": "<I"}[f], a & lim)
        i, k = i + 1, k + 1
    if k != len(args):
        raise Refus(f"opcode {op:#x} : {len(args)} arguments pour {fmt}")
    return bytes(out)


def fmt_len(fmt):
    """Nombre d'arguments d'un format (une liste compte pour deux : tête et liste)."""
    return len(fmt)


class Translation:
    """Script DC : code, table des étiquettes, rapport."""

    def __init__(self, q, dc_formats, end_flag=None):
        self.q, self.fmts = q, dict(dc_formats)
        for op, (_n, f, _h, _d) in NEW_OPS.items():
            self.fmts[dc_index(op)] = (f, None)
        self.code = bytearray()
        self.data = []
        self.report = {"traduits": {}, "remplacés": {}, "retirés": {}, "neufs": {}, "recopiés": {}, "ajoutés": {}, "empilements": 0,
                       "registres résolus": {}}
        self.end_flag = end_flag

    def note(self, kind, key):
        self.report[kind][key] = self.report[kind].get(key, 0) + 1

    def emit(self, op, *args):
        f = self.fmts.get(dc_index(op))
        if f is None:
            raise Refus(f"opcode DC {op:#x} absent de la table de l'image")
        self.code += encode(op, f[0], list(args))

    def dc_format(self, op):
        f = self.fmts.get(dc_index(op))
        if f is None:
            raise Refus(f"{GC_OPS[op]['name']} ({op:#x}) : aucun opcode DC")
        return f[0]


def resolve(reg, block, glob, where, hints=None):
    if reg in block:
        return block[reg], "bloc"
    if reg in glob:
        return glob[reg], "script"
    if hints and reg in hints:
        return hints[reg], "relevé"
    raise Refus(f"{where} : registre r{reg} empilé, valeur inconnue")


def designate(t, base, block, glob):
    vals = [resolve((base + k) & 0xFF, block, glob, "map_designate_ex")[0] for k in range(5)]
    floor, zone, kind, var, _v2 = vals
    floor = FLOOR_MAPS.get(t.q.key, FLOOR_MAP).get(floor, floor)
    vals[0] = floor
    if kind != 0 or (zone, var) not in GC_AREAS:
        raise Refus(f"map_designate_ex : étage {floor}, zone GC {zone:#x}, type {kind}, variante {var} sans équivalent DC")
    dz, dv = GC_AREAS[(zone, var)]
    for k, v in enumerate((floor, 0, dv, 0)):                # map_designate (C4) : étage, type 0, variante
        t.emit(0x09, (base + k) & 0xFF, v)
    t.emit(0xC4, base)
    for k, v in enumerate((floor, dz, 0, dv, 0)):            # map_designate_ex (F80D) : étage, zone, type 0, variante
        t.emit(0x09, (base + k) & 0xFF, v)
    t.emit(0xF80D, base)
    for k, v in enumerate(vals):                             # registres rendus tels que le GC les laissait
        t.emit(0x09, (base + k) & 0xFF, v)
    return floor, (zone, var), (dz, dv)


def push_values(op, pend, want, block, glob, t):
    """Valeurs DC des arguments empilés, au format DC want."""
    name = GC_OPS[op]["name"]
    if len(pend) != len(want):
        raise Refus(f"{name} : {len(pend)} empilements pour {want}")
    out = []
    for (kind, v), f in zip(pend, want):
        if kind == "R":
            if f == "S":
                raise Refus(f"{name} : registre empilé pour une chaîne")
            v, how = resolve(v, block, glob, name, REG_HINTS.get(t.q.key))
            t.report["registres résolus"][how] = t.report["registres résolus"].get(how, 0) + 1
        elif (kind == "S") != (f == "S"):
            raise Refus(f"{name} : {kind} empilé pour {f}")
        out.append(v)
    return out


def asked(ins):
    """Offsets GC des fenêtres (window_msg 5A, chat_box F930) dont la fermeture (window_msg_end 5E) est suivie d'un choix
    (list 0x51), et de ces fermetures. Phase 217 : au DC, après une fenêtre 5A, le menu du choix ne s'est pas vu (essai Flycast
    de la 5-1) ; les quêtes du disque posent leurs questions par une bulle : message (50), message_end (5C), list (51)."""
    out, opened = set(), None
    for i, (at, op, _a) in enumerate(ins):
        if op in (0x5A, 0xF930):
            opened = at
        elif op == 0x5E:
            j = i + 1
            while j < len(ins) and ins[j][1] in PUSH:
                j += 1
            if opened is not None and j < len(ins) and ins[j][1] == 0x51:
                out |= {opened, at}
            opened = None
    return out


def floor_letis(ins, starts):
    """Offsets GC des leti qui posent un registre d'étage (if_zone_clear, go_floor), dans le même bloc."""
    out, last = set(), {}
    for at, op, args in ins:
        if at in starts:
            last = {}
        if op == 0x09:
            last[args[0]] = at
        elif op in FLOOR_REG:
            r = args[FLOOR_REG[op]]
            if r in last:
                out.add(last[r])
        elif op in (0x29, 0x41):
            last = {}
    return out


def free_regs(ins, n):
    """n registres consécutifs que le script GC ne nomme nulle part (marge de 8 après chaque registre de base nommé)."""
    used = set()
    pend = []
    for _at, op, args in ins:
        if op in PUSH:
            pend.append((PUSH[op], args[0]))
            continue
        bases = [a for f, a in zip(GC_OPS[op]["inline"], args) if f == "B"]
        bases += [v for k, v in pend if k in "RB"]
        pend = []
        for b in bases:
            used.update((b + k) & 0xFF for k in range(8))
    for r in range(0x100 - n, -1, -1):
        if not used & set(range(r, r + n)) and r + n <= 0xF0:
            return r
    raise Refus("aucun registre libre")


def fparticle_registers(ins):
    """Phase 446 : registres de F8F3 (x, y, z, puis le compte s'il est dans un registre) : des flottants."""
    out, pend = set(), []
    for _at, op, args in ins:
        if op in PUSH:
            pend.append((op, args[0]))
            continue
        if op == 0xF8F3 and len(pend) == 3:
            out |= {(pend[0][1] + k) & 0xFF for k in range(3)} | ({pend[2][1]} if pend[2][0] == 0x48 else set())
        pend = []
    return out


def float_registers(ins):
    """Registres lus ou écrits par un opcode flottant (F902, F908, F909, F90B) : un fleti y garde les bits du flottant."""
    out, pend = set(), []
    fleti = {args[0] for _at, op, args in ins if op == 0xF904}
    for _at, op, args in ins:
        if op in PUSH:
            pend.append(args[0])
            continue
        if op == 0xF8DB and len(pend) == 6:                 # phase 305 : trajet ; vitesse, temps, point écrit
            out |= {pend[1], pend[2]} | {(pend[4] + k) & 0xFF for k in range(3)}
        if op in (0xF946, 0xF947) and pend:                 # phase 446 : sinus et cosinus écrits
            out.add(pend[0])
        if op == 0xF8D7 and len(pend) == 2 and {(pend[1] + k) & 0xFF for k in range(3)} <= fleti:   # phase 446 (q127) : œil
            out |= {(pend[1] + k) & 0xFF for k in range(3)}
        pend = []
        if op == 0xF902:
            out.add(args[1])
        elif op == 0xF908:
            out.update(args[:2])
        elif op in (0xF909, 0xF90B, 0xF901):                # F901 (phase 320) : écrit un flottant
            out.add(args[0])
        elif op in (0xF90A, 0xF90C, 0xF90E):                # phase 320 : fsub, fmul, fdiv
            out.update(args[:2])
        elif op in (0xF90D, 0xF90F):                        # phase 323 : fmuli ; phase 446 : fdivi
            out.add(args[0])
    return out


def add_labels(q):
    """Étiquettes ajoutées (LABEL_ADD) : la table du GC, complétée."""
    add = LABEL_ADD.get(q.key)
    if not add:
        return
    q.labels = list(q.labels) + [0xFFFFFFFF] * max(0, max(add) + 1 - len(q.labels))
    for k, at in add.items():
        if q.labels[k] not in (0xFFFFFFFF, at):
            raise Refus(f"étiquette {k:#x} déjà définie")
        q.labels[k] = at


def void_targets(q, ins):
    """Phase 456 (q237) : étiquettes vides visées par un saut, un appel, un fil ou un switch. Au DC, un saut y met
    le compteur à 0xFFFFFFFF et TQuestThread_create_stage (8C173A88) boucle sans fin. Elles visent alors un ret ajouté : le fil
    s'arrête. q237 : sauts sur r253, posé après p_return_guild seulement, et trois fils de comptage jamais lancés par leur numéro."""
    out = set()
    for _at, op, args in ins:
        if 0x2C <= op <= 0x3F:
            ts = [args[2]]
        elif op in (0x04, 0x28, 0x29, 0xB1):
            ts = [args[0]]
        elif op in (0x40, 0x41):
            ts = args[1]
        else:
            continue
        out.update(x for x in ts if x < len(q.labels) and q.labels[x] == 0xFFFFFFFF)
    return out


HUMANS = 0x504E4A                                           # = HUMANS d'ext/quest248


def human_waits(ins, labels):
    """Phase 381 (doc 608) : attentes de tous les joueurs ; les PNJ recrutés n'y répondent jamais. Rend ({adresse de F928},
    {adresse de F809 : registre de F928}). « Retour » : saut vers une étiquette posée peu avant F928, sans ret ni saut entre les deux.
    1. joueur k présent (2D r+k 0) puis, avant l'étiquette qui le passe, un retour ;
    2. le compte des prêts comparé à F809 par un retour ;
    3. joueur k absent -> routine qui le déclare (2F r+k 0, 29), puis retour tant qu'un état manque (q237, q494) ;
    4. présents additionnés (18 x r+k), puis retour (q201) ;
    5. présents additionnés dans r et comparés aux prêts (18 r r+k, 36 x r) : routine appelée par la boucle (q201, q222).
    Les autres emplois (place libre, premier joueur, menus) voient toujours les PNJ."""
    at = {}
    for n, o in enumerate(labels):
        at.setdefault(o, set()).add(n)
    hop = [(at.get(a, set()), x[0]) for a, op, x in ins if op == 0x28]
    waits, counts = set(), {}
    for i, (a, op, x) in enumerate(ins):
        if op != 0xF928:
            continue
        r, back = x[0], set(at.get(a, ()))
        for b, o, _y in reversed(ins[max(0, i - 14):i]):
            if o in (0x01, 0x28):
                break
            back |= at.get(b, set())
        for src, dst in hop:                                # étiquette qui ne fait que sauter à la boucle
            if dst in back:
                back = back | src
        skip = num = None
        absent, total, own = set(), set(), set()
        for b, o, y in ins[i + 1:i + 60]:
            if skip in at.get(b, ()):
                skip = None
            if o in (0x01, 0xF928):
                break
            if o == 0x2D and y[1] == 0 and r <= y[0] <= r + 3:
                skip = y[2]
            elif o == 0x2F and y[1] == 0 and r <= y[0] <= r + 3:
                absent.add(y[0])
            elif o == 0x18 and r <= y[1] <= r + 3:
                (own if y[0] == r else total).add(y[1])
            elif o == 0xF809:
                num = (b, y[0])
            elif o == 0x36 and y[1] == r and len(own) == 3:
                waits.add(a)
            elif (o == 0x28 and y[0] in back) or (0x2C <= o <= 0x3B and y[2] in back):
                if skip is not None or len(absent) == 4 or len(total) == 4:
                    waits.add(a)
                if num and o in (0x2E, 0x36) and y[1] == num[1]:
                    waits.add(a)
                    counts[num[0]] = r
    return waits, counts


# Phase 483 (doc 629) : drapeaux renumérotés, décision de l'utilisateur. Les drapeaux posés en ligne vont aussi sur la VMU (ext/progress483) :
# q073 (clé 73) et q222 (clé 477) du GC posent des drapeaux de quêtes hors ligne du DC (0x73 : q608 faite ; 0x87 : q618 faite ; 0xD9 :
# posé par q613). Pose, effacement et lecture (0x13 à 0x17) vont vers des numéros libres partout (tools/dc/drapeaux483.py).
FLAG_REMAP = {73: {0x73: 0x3E0}, 477: {0x87: 0x3E2, 0xD9: 0x3E4}}
FLAG_OPS = (0x13, 0x14, 0x15, 0x16, 0x17)


def remap_flags(key, ins):
    m = FLAG_REMAP.get(key)
    if not m:
        return ins
    return [(a, op, [m.get(x[0], x[0]), *x[1:]] if op in FLAG_OPS else x) for a, op, x in ins]


def translate(q, dc_formats, end_flag=None):
    """Translation (code DC, étiquettes inchangées en numéro). dc_formats : zone144.op_formats(image)."""
    add_labels(q)
    ins = remap_flags(q.key, decode(q))
    if q.key in RETOUCHES:
        ins = RETOUCHES[q.key](ins)
    void = void_targets(q, ins)
    if void:                         # phase 456 : étiquettes vides visées -> un ret ajouté en fin de script
        end = len(q.code)
        ins = ins + [(end, 0x01, [])]
        q.labels = [end if i in void else o for i, o in enumerate(q.labels)]
    keys = KEYS.get(q.key, {})
    tmp = free_regs(ins, 3) if keys else None
    try:
        vsave = free_regs(ins, 8) if any(op == 0x07 for _a, op, _x in ins) else None
    except Refus:                    # phase 320 (q494) : aucun registre libre -> r1..rn sur la pile (F8C6, F8C7), comme le GC
        vsave = None
    olga = any(op == 0xF94A for _a, op, _x in ins)
    save7 = q.key in FORCE_323 or any(op in OPS_323 for _a, op, _x in ins)
    p323 = save7 or q.key in LIVE_ONLY
    if save7:                        # phase 323 : r1..r7 sauvés sur la pile (F8C6, F8C7), comme va_start et va_end au GC
        vsave = None
        npc_sheets(q, ins)
    p320 = p323 or any(op in OPS_320 for _a, op, _x in ins)
    fmap = FLOOR_MAPS.get(q.key, FLOOR_MAP)
    regs2 = p320 and any(op in PLAYER_OPS or op in REG_OPS or op in OPS_323 or (q.key in LIVE_CLIENT | LIVE_ONLY and op in CALL_323)
                         for _a, op, _x in ins)            # phase 320 (hors de vsave)
    try:
        ptmp = free_regs(ins + ([(0, 0x09, [vsave, 0])] if vsave is not None else []), 2) if regs2 else None
    except Refus:                    # phase 447 : pas de place pour les deux -> r1..rn sur la pile, vsave rendu
        if vsave is None or q.key not in LIVE_ONLY:
            raise
        vsave, ptmp = None, free_regs(ins, 2)
    counters = q.key in COUNTERS
    if counters and ptmp is None:                         # phase 416 : numéro ou valeur immédiats
        ptmp = free_regs(ins + ([(0, 0x09, [vsave, 0])] if vsave is not None else []), 2)
    va = None
    hints = REG_HINTS.get(q.key, {})
    late_tmp = []                                         # phase 456 : 3 registres libres, pris au premier besoin

    def ltmp():
        if not late_tmp:
            taken = [(0, 0x09, [r, 0]) for r in (vsave, ptmp, tmp) if r is not None]
            late_tmp.append(free_regs(ins + taken, 3))
        return late_tmp[0]
    waits, counts = human_waits(ins, q.labels)               # phase 381 : attentes sans les PNJ
    glob = script_constants(ins)
    if q.key in LIVE_CLIENT:                              # phase 446 : joueur local lu à l'exécution
        live = {x[0] for _a, op, x in ins if op == 0xE6}
        glob = {r: v for r, v in glob.items() if r not in live}
    if counters:                                          # un registre lu dans un compteur n'est pas une constante
        for (_a, o1, x), (_b, o2, _y) in zip(ins, ins[1:]):
            if o2 == 0xF925:
                glob.pop(x[0], None)
    t = Translation(q, dc_formats, end_flag)
    starts = {o for o in q.labels if o != 0xFFFFFFFF}
    where = {}                       # offset GC -> offset DC
    pend, block = [], {}
    success = None
    bubble = asked(ins)
    floors = floor_letis(ins, starts)
    part = q.key in FPARTICLE
    fregs = float_closure(ins, float_arguments(ins, q.labels, float_registers(ins) | (fparticle_registers(ins) if part else set()), part))
    dblocks = sorted(getattr(q, "data", {}).items())
    t.data = []                      # (offset DC, longueur) des blocs de données recopiés
    for at, op, args in ins:
        while dblocks and dblocks[0][0] < at:
            if pend:
                raise Refus(f"données à {dblocks[0][0]:#06x} au milieu d'empilements")
            where[dblocks[0][0]] = len(t.code)
            t.data.append((len(t.code), len(dblocks[0][1])))
            t.code += dblocks[0][1]
            t.note("recopiés", "bloc de données")
            dblocks.pop(0)
        if at in starts:
            if pend:
                raise Refus(f"étiquette à {at:#06x} au milieu d'empilements")
            block = {}
        where[at] = len(t.code)
        d = GC_OPS[op]
        name = d["name"]
        if op in PUSH:
            pend.append((PUSH[op], args[0]))
            t.report["empilements"] += 1
            continue
        if pend and d["pushed"] is None:
            raise Refus(f"{name} à {at:#06x} : arguments empilés laissés")
        fix = LABEL_FIXES.get(q.key, {})
        if fix and op in (0x40, 0x41) and any(x in fix for x in args[1]):
            args = [args[0], [fix.get(x, x) for x in args[1]]]
            t.note("remplacés", "étiquette absente réparée")
        elif fix and op in (0x28, 0x29) and args[0] in fix:
            args = [fix[args[0]]]
            t.note("remplacés", "étiquette absente réparée")
        elif fix and 0x2C <= op <= 0x3F and args[2] in fix:
            args = [args[0], args[1], fix[args[2]]]
            t.note("remplacés", "étiquette absente réparée")
        w = written(op, args, pend)
        if op == 0x09 and at in floors and args[1] in fmap:
            args = [args[0], fmap[args[1]]]
            t.note("remplacés", f"étage 15 -> {args[1]:#x}")
        if op in FLOOR_PUSHED:
            k = FLOOR_PUSHED[op]
            if k < len(pend) and pend[k][0] != "R" and pend[k][1] in fmap:
                pend[k] = (pend[k][0], fmap[pend[k][1]])
                t.note("remplacés", f"étage 15 -> {pend[k][1]:#x}")
        if p323 and op_323(t, at, op, args, pend, block, glob, ptmp, fregs):    # phase 323 (doc 443)
            pass
        elif op == 0xF8BC:                                  # set_episode
            t.note("retirés", name)
        elif op == 0xF945:                                  # initial_floor
            if [v for _k, v in pend] != [0]:
                raise Refus(f"initial_floor {pend}")
            t.note("retirés", name)
        elif op == 0xF904 and args[0] in fregs:             # fleti d'un registre flottant (phase 248) : bits du flottant
            t.emit(0x09, args[0], struct.unpack("<I", struct.pack("<f", args[1]))[0])
            t.note("remplacés", "fleti -> leti (bits du flottant)")
        elif op == 0xF904:                                  # fleti -> leti arrondi (F1 lit des entiers)
            t.emit(0x09, args[0], int(round(args[1])))
            block[args[0]] = int(round(args[1]))
            t.note("remplacés", name)
            pend = []
            continue
        elif op in OPS_417 and op != 0xF87B or (op == 0xF8DE and q.key in SHOPS):    # phase 417
            if op == 0xF92A:
                t.emit(0xF8E9, 0)
            elif op == 0xF92C:
                t.emit(0xF8E3, args[0])
            elif op == 0xF91E:
                t.emit(0xF8E7, args[0])
            elif op == 0xF8DE:
                t.emit(0xF8E6, *args)
            elif op == 0xF944:
                t.emit(0x09, pend[1][1], 1)
            elif op in (0xF939, 0xF93A):
                if pend[0][0] != "R" or (op == 0xF93A and pend[1][0] not in "BL"):
                    raise Refus(f"{name} à {at:#06x} : {pend}")
                t.emit(*((0xF8E5, pend[0][1]) if op == 0xF939 else (0xF8E4, pend[0][1], pend[1][1])))
            t.note("retirés" if op == 0xF93B else "remplacés" if op == 0xF944 else "neufs", name)
        elif op in PLAYER_OPS or ((p320 or op in REG_ALWAYS) and op in REG_OPS and any(
                k == "R" and v not in block and v not in glob for k, v in pend)):
            # phase 320 : joueur (et valeur) empilés -> registres en ligne
            if len(pend) != 2 or pend[1][0] == "S" or (op not in TWO_REGS and pend[1][0] == "R"):
                raise Refus(f"{name} à {at:#06x} : {pend}")
            regs = []
            for k, (kind, v) in enumerate(pend if op in TWO_REGS else pend[:1]):
                if kind == "R":
                    regs.append(v)
                else:                                       # valeur : dans un registre libre
                    t.emit(0x09, ptmp + k, v)
                    regs.append(ptmp + k)
            t.emit({**PLAYER_OPS, **REG_OPS}[op], *(regs if op in TWO_REGS else regs + [pend[1][1]]))
            t.note("neufs", name)
        elif op in ZERO_OPS and not (op == 0xF940 and q.key in KEYWORDS):                                # phase 320 : sans effet, registre écrit -> 0
            k = ZERO_OPS[op]
            reg = args[k] if isinstance(k, int) else pend[int(k[1:])][1]
            if not isinstance(k, int) and pend[int(k[1:])][0] not in "BL":
                raise Refus(f"{name} à {at:#06x} : registre de sortie {pend}")
            t.emit(0x09, reg, 0)
            t.note("remplacés", f"{name} -> 0")
        elif op == 0xF8F2:                                  # trajet de caméra : fini d'emblée (4e registre = 1)
            if len(pend) != 6 or pend[4][0] not in "BL":
                raise Refus(f"{name} à {at:#06x} : {pend}")
            t.emit(0x09, (pend[4][1] + 3) & 0xFF, 1)
            t.note("remplacés", f"{name} -> fin du trajet")
        elif op == 0xF8F3 and q.key in FPARTICLE:           # phase 446 : r..r+2 position, r+3 genre, r+4 compte (flottants)
            if len(pend) != 3 or pend[0][0] not in "BL" or any(k == "S" for k, _v in pend):
                raise Refus(f"{name} à {at:#06x} : {pend}")
            b = pend[0][1]
            todo = [(b + 3 + i, k, v) for i, (k, v) in enumerate(pend[1:]) if (k, v) != ("R", b + 3 + i)]
            if any(k == "R" and v in (b + 3, b + 4) for _d, k, v in todo) or b + 4 > 0xFF:
                raise Refus(f"{name} à {at:#06x} : registres {pend}")
            if todo:                                        # genre et compte rangés à la suite, le temps de l'appel
                t.emit(0xF8C6, b + 3, 2)
                for d, k, v in todo:
                    t.emit(0x08 if k == "R" else 0x09, d, v)
            t.emit(0xF8F1, b)
            if todo:
                t.emit(0xF8C7, b + 3, 2)
            t.note("neufs", name)
        elif op in DROP_320:                                # phase 320 : sans effet au DC
            t.note("retirés", name)
        elif at in counts:                                  # phase 381 : nombre de joueurs sans les PNJ, du F8C3 de la boucle
            t.emit(0x08, args[0], counts[at])
            for k in (1, 2, 3):
                t.emit(0x18, args[0], counts[at] + k)
            t.note("remplacés", "get_number_of_players -> joueurs sans PNJ")
        elif op in GC_TO_NEW:                               # phase 248 : opcode neuf du DC (ext/quest248)
            if at in waits:
                t.emit(0x09, args[0], HUMANS)
                t.note("remplacés", "attente sans les PNJ")
            if op in (0xF909, 0xF90B):
                t.emit(GC_TO_NEW[op], args[0], struct.unpack("<I", struct.pack("<f", args[1]))[0])
            else:
                t.emit(GC_TO_NEW[op], *args)
            t.note("neufs", name)
        elif op == 0xF940 and q.key in KEYWORDS:            # phase 446 : mot tapé par le joueur local
            if [k for k, _v in pend][1:] != ["R", "S"] or pend[0][0] not in "BL" or not any(
                    o == 0xE6 and x[0] == pend[1][1] for _a, o, x in ins):
                raise Refus(f"{name} à {at:#06x} : {pend}")
            t.emit(0xF8F0, pend[0][1], pend[2][1])
            t.note("neufs", name)
        elif op == 0x26:                                    # phase 446 : reste signé, a - (a / b) x b (div du DC : signée)
            r = ltmp()
            t.emit(0x08, r, args[0])
            t.emit(0x1E, r, args[1])
            t.emit(0x1C, r, args[1])
            t.emit(0x1A, args[0], r)
            t.note("remplacés", "mod -> div, mul, sub")
        elif op == 0xF90F:                                  # phase 446 : fdivi -> fdiv par un registre libre
            t.emit(0x09, ltmp(), struct.unpack("<I", struct.pack("<f", args[1]))[0])
            t.emit(0xF8CB, args[0], ltmp())
            t.note("neufs", name)
        elif op == 0xF8CB:                                  # phase 446 : minuteur à 0 = F8D1 avec 0
            t.emit(0x09, ltmp(), 0)
            t.emit(0xF8D1, args[0], ltmp())
            t.note("neufs", name)
        elif op == 0xF93D:                                  # phase 446 : langue = celle du fichier, que newserv choisit pour le client
            if pend[0][0] not in "BL":
                raise Refus(f"{name} à {at:#06x} : {pend}")
            t.emit(0x09, pend[0][1], q.lang)
            t.note("remplacés", name)
        elif op in (0xF946, 0xF947):                        # phase 446 : angle dans un registre ou une valeur
            if len(pend) != 2 or pend[0][0] not in "BL" or pend[1][0] == "S":
                raise Refus(f"{name} à {at:#06x} : {pend}")
            src = pend[1][1]
            if pend[1][0] != "R":
                t.emit(0x09, ltmp(), src)
                src = ltmp()
            t.emit(0xF8F2, pend[0][1], src, op - 0xF946)
            t.note("neufs", name)
        elif op == 0xF8EE:                                  # phase 446 : image du panneau de la ville
            if len(pend) != 2 or any(k in "RS" for k, _v in pend):
                raise Refus(f"{name} à {at:#06x} : {pend}")
            t.emit(0xF8EF, len(q.images[q.labels[pend[1][1]]]), pend[1][1])
            t.note("neufs", name)
        elif op == 0xF914 or op in XBTN:                    # phase 446 : bouton X de la palette ; joueur dans un registre
            if len(pend) != 1 + (op == 0xF914) or pend[0][0] != "R" or pend[-1][0] not in ("RWL" if op == 0xF914 else "R"):
                raise Refus(f"{name} à {at:#06x} : {pend}")
            if op == 0xF914:
                if pend[1][0] == "R" or pend[1][1] >= len(q.labels) or q.labels[pend[1][1]] == 0xFFFFFFFF:
                    raise Refus(f"{name} à {at:#06x} : étiquette {pend[1]}")
                t.emit(0xF8ED, pend[0][1], pend[1][1])
            else:
                t.emit(0xF8EE, pend[0][1], XBTN[op])
            t.note("neufs", name)
        elif op == 0xF903:                                  # même gestionnaire GC que let
            t.emit(0x08, *args)
            t.note("remplacés", "let_f903 -> let")
        elif op == 0xF94B:                                  # même gestionnaire GC que particle_id
            t.emit(0xCD, args[0], 0)
            t.note("remplacés", "particle_id_f94b -> particle_id")
        elif op in NO_EFFECT:                               # visuels du GC seul (doc 363 §2) : rien
            t.note("retirés", name)
        elif op == 0xF8D6:                                  # fleti_fixed_camera -> F1 leti_fixed_camera L
            (base,) = push_values(op, pend, "B", block, glob, t)
            mask = sum(1 << k for k in range(6) if (base + k) & 0xFF in fregs)
            if mask:                                        # flottants -> F8D4 (ext/quest320)
                t.emit(0xF8D4, base, mask)
                t.note("neufs", "fixed_camera_f")
            else:
                t.emit(0xF1, base)
                t.note("remplacés", name)
        elif op == 0xF8DB:                                  # phase 305 : point d'un trajet -> F8E8 (ext/quest248)
            regs = [v for _k, v in pend]
            if [k for k, _v in pend] != ["R"] * 4 + ["B", "W"] or regs[1:4] != [regs[0] + k for k in (1, 2, 3)]:
                raise Refus(f"{name} à {at:#06x} : {pend}")
            t.emit(0xF8E8, regs[0], regs[4], regs[5])
            t.note("neufs", name)
        elif op == 0xF8D8:
            t.emit(0xF2)
            t.note("remplacés", name)
        elif op == 0xF94A:                                  # olga_flow_is_dead
            t.emit(0x17, OLGA_DEAD, args[0])
            t.note("remplacés", name)
        elif op == 0x14 and olga and args[0] == OLGA_SEEN:  # gclear 0x56 : et 0x57
            t.emit(0x14, OLGA_SEEN)
            t.emit(0x14, OLGA_DEAD)
            t.note("remplacés", "gclear 0x56 (+ 0x57)")
        elif op == 0x05:                                    # va_start
            if va is not None:
                raise Refus(f"va_start à {at:#06x} : imbriqué")
            va = 0
            t.note("remplacés", name)
        elif op == 0x07:                                    # va_call : arguments empilés -> r1..rn
            if va is None or not pend or len(pend) > 8:
                raise Refus(f"va_call à {at:#06x} : {len(pend)} arguments hors de va_start")
            try:
                vals = push_values(op, pend, "L" * len(pend), block, glob, t)
                regs = [None] * len(vals)
            except Refus:                                   # registre connu à l'exécution seulement (q201) : copie
                vals = [v if kind != "R" else None for kind, v in pend]
                regs = [v if kind == "R" else None for kind, v in pend]
                t.note("remplacés", "va_call : registre empilé copié (let)")
            for k in range(len(vals)):
                if vsave is not None:
                    t.emit(0x08, vsave + k, 1 + k)
            if vsave is None:                               # phase 320 : sauvegarde sur la pile de l'extension
                t.emit(0xF8C6, 1, 7 if save7 else len(vals))
            for k, v in enumerate(vals):
                if regs[k] is None:
                    t.emit(0x09, 1 + k, v)
                else:                                       # r1..rn déjà sauvés en vsave : y lire l'ancienne valeur
                    src = regs[k]
                    if vsave is None and 1 <= src <= k:
                        raise Refus(f"va_call à {at:#06x} : r{src} déjà remplacé (pile)")
                    t.emit(0x08, 1 + k, vsave + src - 1 if vsave is not None and 1 <= src <= len(vals) else src)
            t.emit(0x29, args[0])
            va = len(vals)
            t.note("remplacés", name)
        elif op == 0x06:                                    # va_end
            if vsave is None and va:                        # phase 320 : remise depuis la pile
                t.emit(0xF8C7, 1, 7 if save7 else va)
            for k in range(va or 0 if vsave is not None else 0):
                t.emit(0x08, 1 + k, vsave + k)
            va = None
            t.note("remplacés", name)
        elif op in (0xF925, 0xF926) and counters:           # phase 416 : compteurs de la sauvegarde
            if len(pend) != 2 or any(k == "S" for k, _v in pend) or (op == 0xF925 and pend[1][0] == "R"):
                raise Refus(f"{name} à {at:#06x} : {pend}")
            regs = []
            for k, (kind, v) in enumerate(pend if op == 0xF926 else pend[:1]):
                if kind != "R":
                    t.emit(0x09, ptmp + k, v)
                    v = ptmp + k
                regs.append(v)
            t.emit(*((0xF8E1, regs[0], pend[1][1]) if op == 0xF925 else (0xF8E2, *regs)))
            if op == 0xF925:
                block.pop(pend[1][1], None)
            t.note("neufs", name)
        elif op == 0xF925:                                  # read_counter : 0
            if len(pend) != 2 or pend[1][0] not in "BL":
                raise Refus(f"read_counter à {at:#06x} : {pend}")
            t.emit(0x09, pend[1][1], 0)
            t.note("remplacés", name)
        elif op == 0xF8C6:                                  # qexit : 77 (image), F8EA (quêtes servies, phase 465)
            t.emit(QEXIT)
            t.note("remplacés", name)
        elif op == 0xF92D and VEILS:                        # phase 449 : r..r+4 = rouge, vert, bleu, alpha, durée
            if len(pend) != 5 or any(k not in ("R", "L", "B", "W") for k, _v in pend):
                raise Refus(f"{name} à {at:#06x} : {pend}")
            if all(k == "R" for k, _v in pend) and [v for _k, v in pend] == list(range(pend[0][1], pend[0][1] + 5)):
                t.emit(0xF8F3, pend[0][1])                  # déjà à la suite
            else:                                           # cinq registres empruntés le temps de l'appel, hors de ceux qu'on lit
                read = {v for k, v in pend if k == "R"}
                b = next(b for b in range(1, 32) if not read & set(range(b, b + 5)))
                t.emit(0xF8C6, b, 5)
                for i, (k, v) in enumerate(pend):
                    t.emit(0x08 if k == "R" else 0x09, b + i, v)
                t.emit(0xF8F3, b)
                t.emit(0xF8C7, b, 5)
            t.note("neufs", name)
        elif op in (0xF926, 0xF92D):                        # compteurs, voile : arguments empilés laissés
            t.note("retirés", name)
        elif op in (0xF8DF, 0xF8E0, 0xF8D9, 0xF8F0):        # gel des ennemis, flou de mouvement, musique : rien
            t.note("retirés", name)
        elif op == 0xF934:                                  # scroll_text -> le registre de fin vaut 1
            try:
                vals = push_values(op, pend, "LLLLLLBS", block, glob, t)
            except Refus:                                   # phase 320 : vitesse dans un registre flottant ; seul le 7e compte
                if len(pend) != 8 or pend[6][0] not in "BL":
                    raise
                vals = [v for _k, v in pend]
            t.emit(0x09, vals[6], 1)
            t.note("remplacés", name)
        elif op == 0xF930 or (op == 0x5A and at in bubble):
            # chat_box -> window_msg (texte seul) ; avant un choix : message de la bulle du joueur local (50)
            vals = push_values(op, pend, "LLLLLS" if op == 0xF930 else "S", block, glob, t)
            if at in bubble:
                t.emit(0x50, CLIENT_ID, vals[-1])
                t.note("remplacés", f"{name} avant un choix")
            else:
                t.emit(0x5A, vals[-1])
                t.note("remplacés", name)
        elif op == 0x5E and at in bubble:                   # sa fermeture : message_end (5C)
            t.emit(0x5C)
            t.note("remplacés", "window_msg_end avant un choix")
        elif op == 0xF923:                                  # get_player_room -> opcode neuf
            cid, reg = push_values(op, pend, "LB", block, glob, t)
            t.emit(0xF8BC, cid, reg)
            t.note("neufs", name)
        elif op == 0xF80D:
            designate(t, args[0], block, glob)
            t.note("remplacés", name)
        elif op == 0x17 and args[0] in keys:                # clé de la jungle : drapeau, ou interrupteur du bouton
            t.emit(0x17, *args)
            k = args[0] - KEY_FLAG
            t.emit(0x09, tmp, keys[args[0]])
            t.emit(0x09, tmp + 1, KEY_SWITCH + k)
            t.emit(0xF82E, tmp)
            t.emit(0x22, args[1], tmp + 2)
            t.note("remplacés", "gget d'une clé + interrupteur")
        elif op == 0xB4 and ITEMS is not None and p320 and None in [block.get((args[0] + k) & 0xFF) for k in range(3)]:
            t.emit(0xB4, *args)                             # phase 320 : objet connu à l'exécution (bibliothèque) : codes gardés
            t.note("remplacés", "item_create2 : objet connu à l'exécution, codes gardés")
        elif op == 0xB4 and ITEMS is not None:              # récompense : code GC -> code DC
            data = [block.get((args[0] + k) & 0xFF) for k in range(12)]
            if None in data and p320 and None not in data[:3]:
                # phase 320 : octets non posés dans le bloc (posés à 0 plus haut, avant un appel) -> 0 ; écrits tels quels
                for k in range(12):
                    if data[k] is None:
                        data[k] = 0
                        t.emit(0x09, (args[0] + k) & 0xFF, 0)
                t.note("remplacés", "item_create2 : octets non posés -> 0")
            if None in data:
                raise Refus(f"item_create2 à {at:#06x} : objet inconnu (registres hors du bloc)")
            new = ITEMS(bytes(v & 0xFF for v in data))
            if new is None and p320:                        # phase 320 : objet du GC seul -> pas d'objet (échec, -1)
                t.emit(0x09, args[1], 0xFFFFFFFF)
                t.note("retirés", f"item_create2 {bytes(v & 0xFF for v in data[:3]).hex()} (absent du DC)")
                pend = []
                block.pop(args[1], None)
                continue
            if new is None:
                raise Refus(f"item_create2 à {at:#06x} : {bytes(v & 0xFF for v in data).hex()} absent du DC")
            for k in range(12):
                if new[k] != data[k] & 0xFF:
                    t.emit(0x09, (args[0] + k) & 0xFF, new[k])
                    block[(args[0] + k) & 0xFF] = new[k]
                    t.note("remplacés", "objet GC -> DC (octet)")
            t.emit(0xB4, *args)
            t.note("traduits", name)
        elif op in (0xB6, 0xB7) and ITEMS is not None and None not in [block.get((args[0] + k) & 0xFF) for k in range(3)]:
            data = [block[(args[0] + k) & 0xFF] & 0xFF for k in range(3)]      # phase 341 : objet cherché ou retiré, GC -> DC
            new = ITEMS(bytes(data) + bytes(9))
            if new is None:
                raise Refus(f"{name} à {at:#06x} : {bytes(data).hex()} absent du DC")
            for k in range(3):
                if new[k] != data[k]:
                    t.emit(0x09, (args[0] + k) & 0xFF, new[k])
                    block[(args[0] + k) & 0xFF] = new[k]
                    t.note("remplacés", "objet GC -> DC (octet)")
            t.emit(op, *args)
            t.note("traduits", name)
        elif op == 0x6A and len(pend) == 2 and pend[0][0] in "BL" and pend[1][0] == "R" and not (
                pend[1][1] in block or pend[1][1] in glob):
            # p_dead r, joueur d'un registre connu à l'exécution seulement (q201) : opcode neuf F8C4
            t.emit(0xF8C4, pend[0][1], pend[1][1])
            t.note("neufs", "p_dead (joueur dans un registre)")
        elif op == 0xEF and len(pend) == 2 and pend[0][0] in "BL" and pend[1][0] == "R":
            # sync_register2 n, valeur d'un registre (q201) : le DC lit son 2e argument comme un numéro de registre
            t.emit(0xEF, pend[0][1], pend[1][1])
            t.note("traduits", "sync_register2 (registre)")
        elif op in REG_LL:                                  # pl_walk, particle… : B (GC) -> L L (DC : registre, 0)
            if t.dc_format(op) != "LL":
                raise Refus(f"{name} : format DC inattendu")
            t.emit(op, args[0], 0)
            t.note("remplacés", name)
        elif op in (0xF82B, 0xF82C) and any(k == "R" and v not in block and v not in glob and v not in hints for k, v in pend):
            # phase 456 : interrupteur ou étage connus à l'exécution -> update_switch_flag (EC) R[r] interrupteur, R[r+1] étage,
            # R[r+2] 1 (F82B) ou 0 (F82C) : même sous-commande 6x05 au DC (8C170034, 8C17069C, 8C1706E0)
            if len(pend) != 2 or any(k == "S" for k, _v in pend):
                raise Refus(f"{name} à {at:#06x} : {pend}")
            r = ltmp()
            for k, (kind, v) in enumerate((pend[1], pend[0])):
                t.emit(0x08 if kind == "R" else 0x09, r + k, v)
            t.emit(0x09, r + 2, int(op == 0xF82B))
            t.emit(0xEC, r)
            t.note("remplacés", f"{name} (registre) -> update_switch_flag")
        elif op == 0xE8:                                    # phase 456 : set_eventflag2 : le DC lit la valeur dans un registre
            if len(pend) != 2 or pend[1][0] == "S":
                raise Refus(f"{name} à {at:#06x} : {pend}")
            (flag,) = push_values(op, pend[:1], "L", block, glob, t)
            if pend[1][0] == "R":
                src = pend[1][1]
            else:
                src = ltmp()
                t.emit(0x09, src, pend[1][1])
            t.emit(0xE8, flag, src)
            t.note("traduits", name)
        elif op < 0x100 and d["pushed"] is not None and t.dc_format(op) in ("L", "LL") and len(pend) == len(t.dc_format(op)) \
                and any(k == "R" and v not in block and v not in glob and v not in hints for k, v in pend) \
                and all(k != "S" for k, _v in pend):
            # phase 456 : registre empilé connu à l'exécution seulement -> F8D8 call1, F8D9 call2 (ext/quest323, dans l'image)
            regs = []
            for k, (kind, v) in enumerate(pend):
                if kind != "R":
                    t.emit(0x09, ltmp() + k, v)
                    v = ltmp() + k
                regs.append(v)
            t.emit(0xF8D8 if len(regs) == 1 else 0xF8D9, op, *regs)
            t.note("neufs", f"{name} (registre)")
        elif op < SAME_LIMIT and d["pushed"] is not None:  # même opcode, arguments en ligne
            f = t.dc_format(op)
            vals = push_values(op, pend, f, block, glob, t)
            t.emit(0xD9 if op == 0xEF and pend[1][0] != "R" else op, *vals)  # 285 : EF du GC = D9 (valeur immédiate)
            t.note("traduits", name)
        elif op < SAME_LIMIT and d["pushed"] is None:
            f = t.dc_format(op)
            g = d["inline"]
            if len(f) != len(g) or any(a != b and not (a in "BW" and b == "L") for a, b in zip(g, f)):
                raise Refus(f"{name} ({op:#x}) : format GC {g!r}, DC {f!r}")
            t.emit(op, *args)
            if op == 0xA2:
                success = args[0]
            t.note("traduits", name)
        else:
            raise Refus(f"{name} ({op:#x}) : pas de traduction DC (opcode du GC seul)")
        pend = []
        if op == 0x09:
            block[args[0]] = args[1]
        elif op in (0x29, 0x41, 0x07, 0x06):                # un appel peut tout changer
            block = {}
        elif w is None:
            block = {}
        else:
            for r in w:
                block.pop(r, None)
            if p320 and op == 0x11:                         # phase 320 : clear r -> r vaut 0 (objets de item_create2)
                block[args[0]] = 0
    if pend:
        raise Refus("empilements en fin de script")
    for off, b in dblocks:
        where[off] = len(t.code)
        t.data.append((len(t.code), len(b)))
        t.code += b
        t.note("recopiés", "bloc de données")
    labels = [where[o] if o != 0xFFFFFFFF else 0xFFFFFFFF for o in q.labels]
    code = bytes(t.code)
    if end_flag is not None:
        code, labels = add_end_flag(t, code, labels, success, end_flag)
    t.code = bytearray(code)
    t.labels = labels
    return t


# Fiches de PNJ (F841, 0x50 octets ; phase 323). La Ver.2 n'a que les classes 0 à 8 et les bornes de tenue ci-dessous (costume,
# peau, visage, tête, coiffure ; 0 = champ sans objet) : une classe de l'épisode 2 devient la plus proche, une tenue hors bornes est
# prise modulo la borne. Fiches à modèle ou classe trop différents : non transmises, le DC charge sa fiche de même numéro
# (NPCPLAYERCHAR.DAT, identique au GC), qui a le bon modèle : 864 ELLY (fiche 4), 1628 KAREN (fiche 42).
SHEET = 0x50
CLASS_LIMITS = [(9, 4, 5, 0, 7), (9, 4, 5, 0, 10), (0, 9, 0, 5, 0), (9, 4, 5, 0, 7), (0, 9, 0, 5, 0), (0, 9, 0, 5, 0),
                (9, 4, 5, 0, 10), (9, 4, 5, 0, 7), (9, 4, 5, 0, 10)]
CLASS_DC = {9: 5, 10: 7, 11: 8}                          # HUcaseal -> RAcaseal, FOmar -> FOnewm, RAmarl -> FOnewearl
CLASS_FLAGS = {5: 0x52, 7: 0x89, 8: 0x8A}                # drapeaux de classe (relevés dans NPCPLAYERCHAR.DAT)
SHEET_DROP = {Q222: {864, 1628}}


def npc_sheet(b):
    """Fiche GC (0x50 octets, suite gardée) -> fiche pour la Ver.2 ; même longueur."""
    b = bytearray(b)
    cls = b[0x31]
    if cls in CLASS_DC:
        cls = b[0x31] = CLASS_DC[cls]
        struct.pack_into("<I", b, 0x34, CLASS_FLAGS[cls])
    if cls >= len(CLASS_LIMITS):
        raise Refus(f"fiche de PNJ : classe {cls}")
    b[0x1C] = b[0x32] = 0                                # modèle spécial, somme de la fiche
    for k, lim in enumerate(CLASS_LIMITS[cls]):
        v = struct.unpack_from("<H", b, 0x38 + 2 * k)[0]
        struct.pack_into("<H", b, 0x38 + 2 * k, v % lim if lim else 0)
    return bytes(b)


def npc_sheets(q, ins):
    """Convertit dans q.data les fiches que vise F841."""
    for _at, op, args in ins:
        if op == 0xF841 and args[0] not in SHEET_DROP.get(q.key, ()):
            a = q.labels[args[0]]
            if len(q.data.get(a, b"")) < SHEET:
                raise Refus(f"fiche de PNJ {args[0]} : pas un bloc de données de {SHEET} octets")
    for lab in sorted({a[0] for _at, op, a in ins if op == 0xF841}):
        q.data[q.labels[lab]] = npc_sheet(q.data[q.labels[lab]])
    q.sheets = {at: (nx[1] == 0xF841 and nx[2][0] in SHEET_DROP.get(q.key, ()))
                for (at, op, _a), nx in zip(ins, ins[1:]) if op == 0xF840}


def op_323(t, at, op, args, pend, block, glob, tmp, fregs):
    """Opcodes de la phase 323 (q222) dont la traduction diffère des autres quêtes : vrai si l'instruction est écrite."""
    name = GC_OPS[op]["name"]

    def late(k):
        return pend[k][0] == "R" and pend[k][1] not in block and pend[k][1] not in glob

    def reg(k):
        """Registre qui tient l'argument empilé k (une valeur va dans un registre libre)."""
        kind, v = pend[k]
        if kind == "R":
            return v
        if kind == "S":
            raise Refus(f"{name} à {at:#06x} : chaîne empilée {pend}")
        t.emit(0x09, tmp + k, v)
        return tmp + k
    if op in CALL_323 and any(late(k) for k in range(len(pend))):
        if len(pend) != (1 if op < 0x70 else 2):
            raise Refus(f"{name} à {at:#06x} : {pend}")
        if len(pend) == 1:
            t.emit(0xF8D8, op, reg(0))
        else:
            t.emit(0xF8D9, op, reg(0), reg(1))
        t.note("neufs", f"{name} (registre)")
    elif op == 0x50 and len(pend) == 2 and pend[1][0] == "S" and late(0):
        t.emit(0xF8DA, pend[0][1], pend[1][1])
        t.note("neufs", "message (registre)")
    elif op == 0xF931:
        if len(pend) != 2 or pend[1][0] != "S":
            raise Refus(f"{name} à {at:#06x} : {pend}")
        t.emit(0xF8DB, reg(0), pend[1][1])
        t.note("neufs", name)
    elif op == 0xF8C9:                                   # le 2e registre n'est pas lu par le GC
        t.emit(0xF8DC, args[0])
        t.note("neufs", name)
    elif op in STATUS_323:
        t.emit(0xF8DD, args[0], STATUS_323[op])
        t.note("neufs", name)
    elif op == 0xF8D7:
        if len(pend) != 2 or pend[1][0] not in "BL":
            raise Refus(f"{name} à {at:#06x} : {pend}")
        if not {(pend[1][1] + k) & 0xFF for k in range(3)} <= fregs:
            raise Refus(f"{name} à {at:#06x} : œil hors des registres flottants")
        t.emit(0xF8DE, reg(0), pend[1][1])
        t.note("neufs", name)
    elif op in (0xF8E1, 0xF8E2):
        t.emit(0xF8DF, int(op == 0xF8E1))
        t.note("neufs", name)
    elif op == 0xF8DC:
        t.emit(0xF8E0, *args)
        t.note("neufs", name)
    elif op == 0xF90D:
        t.emit(0xF8D7, args[0], struct.unpack("<I", struct.pack("<f", args[1]))[0])
        t.note("neufs", name)
    elif op in (0xF912, 0xF913):                         # couche des équipements du GC, absente du DC
        t.note("retirés", name)
    elif op == 0xF85B:                                   # le DC lit le joueur dans un registre (8C170D3C), le GC sa valeur
        if len(pend) != 2 or pend[1][0] not in "BL":
            raise Refus(f"{name} à {at:#06x} : {pend}")
        t.emit(0xF85B, reg(0), pend[1][1])
        t.note("traduits", f"{name} (registre du joueur)")
    elif op == 0xF85A:                                   # objet GC -> DC (R[r] joueur, R[r+1..r+3] code)
        data = [block.get((args[0] + k) & 0xFF) for k in (1, 2, 3)]
        if None in data:
            raise Refus(f"{name} à {at:#06x} : objet inconnu {data}")
        new = ITEMS(bytes(v & 0xFF for v in data) + bytes(9)) if ITEMS is not None else bytes(data)
        if new is None:
            raise Refus(f"{name} à {at:#06x} : {bytes(data).hex()} absent du DC")
        for k in range(3):
            if new[k] != data[k]:
                t.emit(0x09, (args[0] + 1 + k) & 0xFF, new[k])
                block[(args[0] + 1 + k) & 0xFF] = new[k]
                t.note("remplacés", "objet GC -> DC (octet)")
        t.emit(0xF85A, args[0])
        t.note("traduits", name)
    elif op == 0xF840 and t.q.sheets.get(at) or op == 0xF841 and args[0] in SHEET_DROP.get(t.q.key, ()):
        t.note("retirés", f"{name} (fiche du DC employée)")
    elif op == 0xF88C and t.q.key in GAME_VERSION:
        t.emit(0x09, args[0], GAME_VERSION[t.q.key])
        t.note("remplacés", f"{name} -> {GAME_VERSION[t.q.key]} (progression par drapeaux)")
    else:
        return False
    return True


def add_end_flag(t, code, labels, success, flag):
    """gset FLAG à la réussite, s'il manque : juste avant le premier ret de l'étiquette de réussite."""
    if success is None or labels[success] == 0xFFFFFFFF:
        raise Refus("réussite : étiquette absente")
    prog = disasm(code, labels, t.fmts, t.data)
    at = labels[success]
    i = next(k for k, x in enumerate(prog) if x[0] == at)
    while prog[i][1] != 0x01:
        if prog[i][1] in (0x13,) and prog[i][2] == [flag]:
            t.report["ajoutés"]["drapeau de fin"] = f"{flag:#x} déjà posé"
            return code, labels
        if prog[i][1] in (0x28, 0x29) or i + 1 >= len(prog):
            raise Refus("réussite : pas de ret en ligne droite")
        i += 1
    ret = prog[i][0]
    ins = encode(0x13, "W", [flag])
    code = code[:ret] + ins + code[ret:]
    labels = [o + len(ins) if o != 0xFFFFFFFF and o > ret else o for o in labels]
    t.data = [(a + len(ins) if a > ret else a, n) for a, n in t.data]
    t.report["ajoutés"]["drapeau de fin"] = f"gset {flag:#x} (étiquette {success})"
    return code, labels


def disasm(code, labels, fmts, data=()):
    """[(offset, opcode DC, arguments)] d'un code DC ; refuse un opcode absent de fmts. data : (offset, longueur) à sauter."""
    out, pc = [], 0
    skip = dict(data)
    while pc < len(code):
        if pc in skip:
            pc += skip[pc]
            continue
        at, op = pc, code[pc]
        pc += 1
        if op == 0xF8:
            op = 0xF800 | code[pc]
            pc += 1
        f = fmts.get(dc_index(op))
        if f is None:
            raise Refus(f"DC : opcode {op:#x} inconnu à {at:#06x}")
        args, pc = read_args(code, pc, f[0])
        out.append((at, op, args))
    return out


# Opcodes du jeu qui lisent leur étiquette par mots de 32 bits (phase 501, doc 647). F841 n'y est plus : ext/quest501 accepte toute adresse.
WORD_DATA = (0xF892, 0xF893, 0xF894, 0xF895)


def check(code, labels, fmts, data=()):
    """Relecture : opcodes connus de la table, étiquettes sur des débuts d'instruction, sauts vers des étiquettes définies.
    Rend le nombre d'instructions."""
    full = dict(fmts)
    for op, (_n, f, _h, _d) in NEW_OPS.items():
        full.setdefault(dc_index(op), (f, None))
    prog = disasm(code, labels, full, data)
    starts = {a for a, _o, _x in prog} | {a for a, _n in data}
    if any(o != 0xFFFFFFFF and o not in starts for o in labels):
        raise Refus("DC : étiquette hors d'une instruction")
    defined = {i for i, o in enumerate(labels) if o != 0xFFFFFFFF}
    for at, op, args in prog:
        refs = []
        if op in (0x28, 0x29, 0xB1, 0x04, 0xA2, 0x07):
            refs = [args[0]]
        elif 0x2C <= op <= 0x3F:
            refs = [args[2]]
        elif op in (0x2A, 0x2B):
            refs = [args[0]]
        elif op in (0x40, 0x41):
            refs = list(args[1])
        elif op == 0x95:
            refs = [args[1]]
        if op in WORD_DATA and args[0] < len(labels) and labels[args[0]] & 3:
            raise Refus(f"DC : {op:#x} à {at:#06x} lit par mots l'étiquette {args[0]}, à {labels[args[0]]:#x}")
        missing = [r for r in refs if r not in defined]
        if missing:
            raise Refus(f"DC : {op:#x} à {at:#06x} vise l'étiquette vide {missing}")
    return len(prog)


def dc_bin(code, labels, lang, q, number=None):
    """.bin DC : en-tête 0x1D4, code (aligné à 4), étiquettes."""
    def text(s, n):
        b = s.encode("latin-1")
        if len(b) >= n:
            raise Refus(f"texte trop long ({len(b)} >= {n})")
        return b + bytes(n - len(b))
    code = bytes(code) + bytes(-len(code) % 4)
    tab = b"".join(struct.pack("<I", o) for o in labels)
    h = struct.pack("<4I", HEAD, HEAD + len(code), HEAD + len(code) + len(tab), 0xFFFFFFFF)
    h += bytes([lang, 0]) + struct.pack("<H", q.number if number is None else number)
    h += text(q.title, 0x20) + text(q.short, 0x80) + text(q.long, 0x120)
    assert len(h) == HEAD
    return h + code + tab


# Drapeaux de fin manquants (défauts d'origine relevés, étude §2.1) : 5-1 lit 0x213 et ne le pose jamais ; 5-2 à 6-5 posent
# 0x213 + 2k à la réussite. La série 7 et la série 8 ont leurs propres drapeaux : rien n'est ajouté sans relevé.
END_FIXES = {421: END_FLAG}


def end_flag(number):
    return END_FIXES.get(number)


def say_report(t, say):
    r = t.report
    for k in ("traduits", "remplacés", "retirés", "neufs", "recopiés"):
        say(f"  {k} : " + (", ".join(f"{n}×{v}" for n, v in sorted(r[k].items())) or "aucun"))
    say(f"  empilements absorbés : {r['empilements']} ; registres empilés résolus : "
        + (", ".join(f"{k} {v}" for k, v in sorted(r["registres résolus"].items())) or "aucun"))
    for k, v in r["ajoutés"].items():
        say(f"  ajouté : {k} {v}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dossier")
    ap.add_argument("numero", type=int)
    ap.add_argument("--rom", default=str(EP2 / "decomp" / "build" / "baserom.bin"))
    a = ap.parse_args()
    import importlib.util
    spec = importlib.util.spec_from_file_location("zone144", HERE / "zone144.py")
    zone144 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(zone144)
    q = gc_quest((pathlib.Path(a.dossier) / f"q{a.numero}-gc-e.bin").read_bytes())
    fmts = zone144.op_formats(open(a.rom, "rb").read())
    t = translate(q, fmts, end_flag(a.numero))
    n = check(bytes(t.code), t.labels, fmts, t.data)
    print(f"q{a.numero} « {q.title} » : GC {len(q.code)} octets -> DC {len(t.code)} octets, {n} instructions, "
          f"{sum(o != 0xFFFFFFFF for o in t.labels)} étiquettes")
    say_report(t, print)
    return 0


if __name__ == "__main__":
    sys.exit(main())
