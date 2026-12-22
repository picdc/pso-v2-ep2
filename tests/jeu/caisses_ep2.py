"""Caisses à contenu fixe de l'épisode 2, butin tiré par newserv (phase 269, docs/dc/388).

  PSO_NEWSERV=../scratch/p269/ns python3 tests/jeu/caisses_ep2.py IMAGE.gdi NOM [--ecran 151]
  PSO_NEWSERV=../scratch/p269/ns-sans-cartes python3 tests/jeu/caisses_ep2.py IMAGE.gdi NOM --sans-cartes   (témoin)

newserv local de la phase 269, avec les tables de l'image dans system/tables et ses cartes de l'épisode 2 dans
system/maps/dc-v25-ep2 (tools/dc/newserv_export.py --maps). Partie « Ver.2 Episode 2 », `$dropmode shared`.

Les caisses viennent de la mémoire du jeu : map_object_sets (8C47F750), entrées de l'étage après son arrivée, dont le
jeu a déjà mis la position en coordonnées monde (object_sets_to_world_coords, 8C09DD58). La demande 6x60 reprend ce que
box_request_item_drop (8C163278) mettrait : étage, index, position, salle, ignore_def = « au hasard » (param1 > 0,
TObjContainerBase 8C084208). Elle part par send_to_leader_or_dispatch_offline, comme celle du jeu.

Temple Alpha (étage 1) : une caisse d'armes (param4 0) et une caisse d'armures (param4 0x01000000), contenu fixe.
Vaisseau Alpha (étage 3) : six caisses ordinaires (au hasard). Après chaque demande : les objets apparus au sol chez le
client (floor_items_table0, 8C4ECDC4). Témoin --sans-cartes : les deux caisses fixes donnent un objet au hasard.
"""
import argparse
import json
import struct
import sys

import enligne
from butin_serveur import APPEL, AU_CHEF, connecte, envoyer, ident, salon
from ep2_enligne import creer_ep2
from pilote import Panne, Partie
from version import journal

SETS, COMPTES = 0x8C47F750, 0x8C47F758                 # map_object_sets (pointeur), map_object_set_counts (u32[18])
SOL, SOL_NB = 0x8C4ECDC4, 0x8C4ECDC8                   # floor_items_table0 / table1 : objets au sol par étage
CAISSES = (0x0092, 0x0161, 0x0203)


def caisses(p, etage):
    """Caisses de l'étage dans la mémoire du jeu : (index, salle, x, z, param1, param4)."""
    comptes = struct.unpack("<18I", p.lire(COMPTES, 72))
    base = p.r32(SETS) + 0x44 * sum(comptes[:etage])
    out = []
    for k in range(comptes[etage]):
        e = p.lire(base + 0x44 * k, 0x44)
        if struct.unpack_from("<H", e)[0] in CAISSES:
            idx, room = struct.unpack_from("<H", e, 4)[0], struct.unpack_from("<H", e, 0xC)[0]
            x, _y, z = struct.unpack_from("<3f", e, 0x10)
            out.append((idx, room, x, z, struct.unpack_from("<f", e, 0x28)[0], struct.unpack_from("<I", e, 0x34)[0]))
    return out


def drop60(cid, etage, index, x, z, room, ignore_def):
    """6x60 long (0x18 octets) de box_request_item_drop : rt_index 0x30, zone 0x12 en +0x14."""
    return (bytes([0x60, 6]) + struct.pack("<H", cid) + bytes([etage, 0x30]) + struct.pack("<Hff", index, x, z)
            + struct.pack("<HH", room, ignore_def) + bytes([0x12, 0, 0, 0]))


def au_sol(p, etage):
    """Objets au sol de l'étage chez le client (floor_item_register, 6x5F) : {id: data1 en hexadécimal}."""
    liste, n = p.r32(p.r32(SOL) + 4 * etage), p.r32(p.r32(SOL_NB) + 4 * etage)
    out = {}
    for k in range(n if liste else 0):
        e = p.lire(liste + 0x24 * k, 0x24)
        out[f"{struct.unpack_from('<I', e, 0x1C)[0]:08X}"] = e[0x10:0x1C].hex()
    return out


def ouvrir(p, cid, etage, c):
    """Une caisse : demande 6x60, puis les objets apparus au sol chez le client."""
    idx, room, x, z, p1, p4 = c
    avant = au_sol(p, etage)
    envoyer(p, drop60(cid, etage, idx, x, z, room, int(p1 > 0)), n=60, fn=AU_CHEF)
    p.images(120)
    nouveaux = [v for k, v in au_sol(p, etage).items() if k not in avant]
    return dict(index=hex(idx), salle=room, x=round(x, 2), z=round(z, 2), fixe=p1 <= 0, param4=f"{p4:08X}",
                au_sol=nouveaux, en_ligne=connecte(p))


def cas(p, cid):
    r = {}
    p.ordre("cc $dropmode shared", 20)
    enligne.aller(p, 1, 400)                                                          # Temple Alpha
    t = caisses(p, 1)
    r["temple_caisses"] = [len(t), sum(c[4] <= 0 for c in t)]
    arme = next(c for c in t if c[4] <= 0 and c[5] == 0)
    armure = next(c for c in t if c[4] <= 0 and c[5] == 0x01000000)
    r["arme"] = ouvrir(p, cid, 1, arme)
    r["armure"] = ouvrir(p, cid, 1, armure)
    p.photo("temple")
    enligne.aller(p, 3, 400)                                                          # Vaisseau Alpha
    v = caisses(p, 3)
    r["vaisseau_caisses"] = [len(v), sum(c[4] <= 0 for c in v)]
    r["ordinaires"] = [ouvrir(p, cid, 3, c) for c in [c for c in v if c[4] > 0][:6]]      # au hasard : rien parfois
    p.photo("vaisseau")
    return r


def jouer(gdi, nom, ecran, coeurs="4-5", sans_cartes=False):
    r = {}
    with Partie(gdi, nom, ecran, coeurs, serveur=True, patch=APPEL) as a:
        try:
            salon(a)
            creer_ep2(a)
            r["marquee"] = journal(a, "Episode 2 game for a modified DC v2 disc")[:1]
            r["cartes"] = journal(a, r"Episode 2 maps for modified DC v2")[:1]
            r["cid"] = cid = ident(a)
            r |= cas(a, cid)
        except Panne as e:
            r["panne"] = str(e)
            if a.x.poll() is None:
                a.photo("panne")
        r["erreurs"] = journal(a, r"Error (processing|in client)|disconnect|Ignored error")[:6]
        r["butin"] = journal(a, r"Episode 2 (drop check|box)|is not in the Episode 2 maps|No Episode 2 maps|"
                                r"Creating item from|created item|ignore_def value")[:24]
        (a.d / "resultat.json").write_text(json.dumps(r, indent=1))
    ok = ("panne" not in r and not r["erreurs"] and all(r.get(k, {}).get("en_ligne") for k in ("arme", "armure"))
          and all(o["en_ligne"] for o in r.get("ordinaires", [{}])))
    if ok and not sans_cartes:
        # arme : classe 00 ; armure : 01 01 (Frame et suivants, classe 01 sous-classe 01) ; au hasard : non vérifiable
        ok = (r["arme"]["au_sol"][:1] and r["arme"]["au_sol"][0][:2] == "00"
              and r["armure"]["au_sol"][:1] and r["armure"]["au_sol"][0][:4] == "0101"
              and all(len(o["au_sol"]) <= 1 for o in r["ordinaires"]))
    r["ok"] = bool(ok)
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ecran", type=int, default=151)
    ap.add_argument("--coeurs", default="4-5", help="cœurs de Flycast et de newserv (4 à 7)")
    ap.add_argument("--sans-cartes", action="store_true", help="témoin : newserv sans system/maps/dc-v25-ep2")
    a = ap.parse_args()
    if not 151 <= a.ecran <= 159:
        raise SystemExit("écrans :151 à :159 seulement")
    r = jouer(a.gdi, a.nom, a.ecran, a.coeurs, a.sans_cartes)
    for k, v in r.items():
        print(k, v)
    sys.exit(not r["ok"])


if __name__ == "__main__":
    main()
