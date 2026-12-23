"""Objets portés et butin tiré par newserv, en ligne (phase 268, docs/dc/387).

  PSO_NEWSERV=../scratch/p263/ns python3 tests/jeu/butin_serveur.py IMAGE.gdi NOM ep1 [--ecran 151]
  PSO_NEWSERV=../scratch/p263/ns python3 tests/jeu/butin_serveur.py IMAGE.gdi NOM ep2 [--ecran 152]

newserv local (phases 263 à 267) avec les tables de l'image dans system/tables (tools/dc/newserv_export.py).
Les sous-commandes partent du jeu par send_subcommand (8C036BEC), appelé par Appel.s : le jeu les traite aussi chez lui,
comme les siennes. Les objets sont créés par player_create_inventory_item (8C023BB4, 6x2B) : le serveur les connaît.

ep1 : partie Ver.2 (épisode 1), mode CLIENT. Gravité 1 et 2 du doc 381 §2.2 : Grinder sur une arme de rang S ajoutée,
      Easter Egg (outil « Use » porté), nourrir un mag porté, disque de niveau 20, achat d'une arme ajoutée.
      photons (phase 415) : 98 Photon Drops retirés en quatre fois, sans erreur du serveur.
      Après chaque cas : toujours en ligne, aucune erreur du serveur.
ep2 : partie « Ver.2 Episode 2 » (ligne 3). $itemnotifs rare, puis un 6x5F d'objet porté (notification). $dropmode
      shared ; Temple Alpha : un ennemi (deux fois : un seul tirage), une caisse ; arène de Barba Ray : le boss.
Témoin : PSO_NEWSERV vers le newserv d'avant la phase 263 ; --seul CAS pour un cas par console (il déconnecte au premier).
"""
import argparse
import json
import pathlib
import struct
import sys

import enligne
import visite
from ep2_enligne import creer_ep2
from pilote import Panne, Partie
from version import journal
from visite import EN_LIGNE, MODE

ENVOI, CREER, ACHAT = 0x8C036BEC, 0x8C023BB4, 0x8C074044   # send_subcommand, player_create_inventory_item, item_buy_with_new_id
AU_CHEF = 0x8C036CA8                                         # send_to_leader_or_dispatch_offline : chemin des 6x60 du jeu
OBJET, CMD = 0x8C43B9F0, 0x8C43BA30                          # floor_change_packet, libre en partie (ep2_solo.py)
APPEL = pathlib.Path(__file__).resolve().parent / "Appel.s"

# data1 (12 octets) des objets : codes DC de l'image (docs/dc/381 §2.1, 299, 395)
RANG_S = bytes([0x00, 0x8A, 0x00]) + bytes(9)                # arme de rang S ajoutée (groupe 0x8A)
ARME_BOUTIQUE = bytes([0x00, 0x8B, 0x00]) + bytes(9)          # autre arme ajoutée, « achetée »
GRINDER = bytes([0x03, 0x0A, 0x00, 0, 0, 1]) + bytes(6)       # Monogrinder
EASTER = bytes([0x03, 0x0E, 0x2B, 0, 0, 1]) + bytes(6)        # Easter Egg (030E2B, doc 299)
MAG = bytes([0x02, 0x3A, 0x00]) + bytes(9)                    # mag porté (023A)
MONOMATE = bytes([0x03, 0x00, 0x00, 0, 0, 1]) + bytes(6)
PHOTONS = bytes([0x03, 0x10, 0x00, 0, 0, 98]) + bytes(6)      # 98 Photon Drops (031000, phase 415)
DISQUE20 = bytes([0x03, 0x02, 0x13, 0, 0x00, 1]) + bytes(6)   # Foie niveau 20 (niveau - 1 en +2, technique en +4)


VERSION, MOV2A = 0x8C01534A, 0xE62A                           # sous-version 0x2A (V2.5), comme ep2_enligne.py


def salon(p):
    """Titre, personnage, en ligne (répond aux écrans du modem) ; V2.5 écrite avant la connexion."""
    p.images(60)
    p.accelerer()
    enligne.menu_mode(p)
    p.accelerer(False)
    p.lua(f"flycast.memory.write16({VERSION}, {MOV2A})")
    enligne.connexion(p, aide=True)


def connecte(p):
    return p.r32(MODE) == EN_LIGNE and enligne.moi(p) != 0


def ident(p):
    """Numéro du joueur dans l'équipe (TObjPlayer +0x20)."""
    return struct.unpack("<H", p.lire(enligne.moi(p) + 0x20, 2))[0]


def envoyer(p, octets, n=30, fn=ENVOI):
    """Une sous-commande 6x de taille multiple de 4 (octet 1 = taille / 4) ; fn : send_subcommand (60, et chez soi) ou
    send_to_leader_or_dispatch_offline (62 au chef, comme enemy_request_item_drop et box_request_item_drop)."""
    assert len(octets) % 4 == 0 and octets[1] * 4 == len(octets)
    mots = struct.unpack(f"<{len(octets) // 4}I", octets)
    p.lua("local m=flycast.memory; " + " ".join(f"m.write32({CMD + 4 * i}, {w});" for i, w in enumerate(mots)))
    p.appel(fn, CMD, n=n)


def creer(p, data1, data2=bytes(4)):
    """Crée l'objet dans l'inventaire (6x2B envoyé par le jeu) ; rend son id."""
    item = data1 + struct.pack("<I", 0xFFFFFFFF) + data2
    mots = struct.unpack("<5I", item)
    p.lua("local m=flycast.memory; " + " ".join(f"m.write32({OBJET + 4 * i}, {w});" for i, w in enumerate(mots)))
    p.appel(CREER, enligne.moi(p), OBJET, n=30)
    i = p.r32(OBJET + 12)
    if i == 0xFFFFFFFF:
        raise Panne("id d'objet non attribué par player_create_inventory_item")
    return i


CAS_EP1 = ("grinder", "easter", "mag", "disque20", "achat", "photons")


def cas_ep1(p, cid, seul=None):
    """Chaque cas : sous-commandes envoyées, puis connexion et erreurs du serveur. Rend {cas: [en ligne, ids…]}.
    seul : un cas seulement (témoin : le newserv d'avant déconnecte au premier)."""
    r = {}
    h = lambda sub, n: bytes([sub, n]) + struct.pack("<H", cid)
    utiliser = lambda i: (envoyer(p, h(0x27, 2) + struct.pack("<I", i)),             # 6x27, puis 6x29 comme le jeu
                          envoyer(p, h(0x29, 3) + struct.pack("<II", i, 1)), p.images(120))
    for cas in CAS_EP1:
        if seul and cas != seul:
            continue
        if cas == "grinder":
            arme = creer(p, RANG_S)
            envoyer(p, h(0x25, 3) + struct.pack("<II", arme, 6))                      # 6x25 : équiper (arme)
            g = creer(p, GRINDER)
            utiliser(g)
            r[cas] = [connecte(p), hex(arme), hex(g)]
        elif cas == "easter":
            e = creer(p, EASTER)
            utiliser(e)
            r[cas] = [connecte(p), hex(e)]
        elif cas == "mag":
            m, f = creer(p, MAG), creer(p, MONOMATE)
            envoyer(p, h(0x28, 3) + struct.pack("<II", m, f))                         # 6x28 mag porté
            envoyer(p, h(0x29, 3) + struct.pack("<II", f, 1))
            p.images(120)
            r[cas] = [connecte(p), hex(m), hex(f)]
        elif cas == "disque20":
            d = creer(p, DISQUE20)
            utiliser(d)
            r[cas] = [connecte(p), hex(d)]
        elif cas == "photons":                                                        # pile de 98, retirée en quatre fois
            d = creer(p, PHOTONS)
            for n in (1, 1, 90, 6):
                envoyer(p, h(0x29, 3) + struct.pack("<II", d, n))
            p.images(120)
            fautes = journal(p, r"Ignored error in subcommand|server inventory not updated|item not (found|present)")
            r[cas] = [connecte(p) and not fautes, hex(d), fautes[:3]]
        else:
            item = ARME_BOUTIQUE + struct.pack("<I", 0xFFFFFFFF) + bytes(4)
            p.lua("local m=flycast.memory; " + " ".join(f"m.write32({OBJET + 4 * i}, {w});"
                                                         for i, w in enumerate(struct.unpack("<5I", item))))
            p.appel(ACHAT, OBJET, cid, n=30)                                          # 6x5E achat
            p.images(120)
            r[cas] = [connecte(p), hex(p.r32(OBJET + 12))]
    return r


def drop60(cid, etage, rt, index, ignore_def=1, x=0.0, z=0.0):
    """6x60 long (0x18 octets) comme enemy_request_item_drop : zone 0x12 en +0x14."""
    return (bytes([0x60, 6]) + struct.pack("<H", cid) + bytes([etage, rt]) + struct.pack("<Hff", index, x, z)
            + struct.pack("<HH", 0, ignore_def) + bytes([0x12, 0, 0, 0]))


def cas_ep2(p, cid):
    r = {}
    p.ordre("cc $itemnotifs rare", 20)
    # 6x5F du jeu (mode CLIENT) : un objet porté lâché par un ennemi inconnu du serveur ; notification : is_item_rare
    item = RANG_S + struct.pack("<I", 0x00010F01) + bytes(4)
    f5f = bytes([0x5F, 10, 0, 0]) + bytes([0, 1]) + struct.pack("<Hff", 0x123, 0.0, 0.0) + struct.pack("<HH", 0, 0) + item
    envoyer(p, f5f)
    p.images(120)
    r["5f"] = connecte(p)
    r["notification"] = bool(journal(p, r"are item dropped"))           # « Rare item dropped: » (vidage de B0)
    enligne.aller(p, 1, 400)                                                          # Temple Alpha
    envoyer(p, drop60(cid, 1, 0x30, 0x06), n=60, fn=AU_CHEF)                          # mode CLIENT : le jeu tire
    p.images(120)
    r["client"] = [connecte(p), len(journal(p, r"\(leader\) created floor item .* from unknown entity 0006"))]
    p.ordre("cc $dropmode shared", 20)
    for rt, i in ((0x34, 0x10), (0x34, 0x10), (0x30, 0x05)):                          # Merillia deux fois, caisse
        envoyer(p, drop60(cid, 1, rt, i), n=60, fn=AU_CHEF)
    p.images(120)
    r["temple"] = connecte(p)
    p.photo("temple")
    enligne.aller(p, 0xE, 600)                                                        # arène de Barba Ray
    envoyer(p, drop60(cid, 0xE, 0x49, 0), n=60, fn=AU_CHEF)
    p.images(120)
    r["barba"] = connecte(p)
    p.photo("barba")
    return r


def jouer(gdi, nom, ecran, partie, seul=None, coeurs="4-5"):
    r = {}
    with Partie(gdi, nom, ecran, coeurs, serveur=True, patch=APPEL) as a:
        try:
            salon(a)
            r["version"] = journal(a, r"sub_version|Game version changed")[:2]
            if partie == "ep1":
                enligne.creer_partie(a)
            else:
                creer_ep2(a)
                r["marquee"] = journal(a, "Episode 2 game for a modified DC v2 disc")[:1]
            a.photo("partie")
            cid = ident(a)
            r["cid"] = cid
            r |= cas_ep1(a, cid, seul) if partie == "ep1" else cas_ep2(a, cid)
            a.photo("fin")
        except Panne as e:
            r["panne"] = str(e)
            if a.x.poll() is None:
                a.photo("panne")
        r["ignorees"] = journal(a, r"Ignored error in subcommand|server inventory not updated|no known effect|"
                                   r"Price of item|Cannot tell")[:12]
        r["erreurs"] = journal(a, r"Error (processing|in client)|disconnect")[:6]
        r["objets"] = journal(a, r"used item|fed item|bought item|created floor item")[:12]
        r["butin"] = journal(a, r"Episode 2 drop check|Drop check has already|Creating item|No item was created|"
                                r"created item|server drops allowed")[:16]
        r["objets_du_jeu"] = journal(a, r"\(leader\) created floor item")[:8]
        (a.d / "resultat.json").write_text(json.dumps(r, indent=1))
    cas = ((seul,) if seul else CAS_EP1) if partie == "ep1" else ("5f", "notification", "client", "temple", "barba")
    r["ok"] = "panne" not in r and not r["erreurs"] and all(
        (r.get(k) and (r[k][0] if isinstance(r[k], list) else r[k])) for k in cas)
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("partie", choices=("ep1", "ep2"))
    ap.add_argument("--ecran", type=int, default=151)
    ap.add_argument("--seul", choices=CAS_EP1, help="ep1 : un seul cas (témoin)")
    ap.add_argument("--coeurs", default="4-5", help="cœurs de Flycast et de newserv (4 à 7)")
    a = ap.parse_args()
    if not 151 <= a.ecran <= 159:
        raise SystemExit("écrans :151 à :159 seulement")
    r = jouer(a.gdi, a.nom, a.ecran, a.partie, a.seul, a.coeurs)
    for k, v in r.items():
        print(k, v)
    sys.exit(not r["ok"])


if __name__ == "__main__":
    main()
