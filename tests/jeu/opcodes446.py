"""Phase 446 (docs/dc/607) : opcodes neufs vus en jeu, en ligne, à une ou deux consoles (quêtes servies par le newserv d'essai).

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/opcodes446.py IMAGE.gdi NOM --quete 235|229|211 [--nb 1|2] [--coeurs 0,1] [--sortie DIR]

- 235 : le script prend le bouton X (r109 > 0, r110 et r117 nuls). X lance son étiquette : r109 baisse de 1, une seule fois ; rendu ensuite.
- 229 : à la Côte de nuit, un mot dit par la fonction d'envoi du jeu (chat_send_text) lance le feu d'artifice (bit 17 du registre du joueur, 132
  ou 133). À deux, le mot de B ne compte que pour B, et les deux consoles ont la même valeur.
- 211 : texture du panneau de la ville chargée, libérée hors de la ville, rechargée au retour ; photo devant un panneau.
Menu et départ : quete453. Identités inventées, réseau isolé (pilote)."""
import argparse
import contextlib
import json
import pathlib
import struct
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import appel_local as L  # noqa: E402
import banc_gc_dc as B  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import quatre370 as Q  # noqa: E402
import quete453 as K  # noqa: E402
import tour416  # noqa: E402
import tours348  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from version import journal  # noqa: E402

CHAT_SEND_TEXT = 0x8C21CCB4
PANNEAU = 0x8C516DA0                                       # sin_board_texture


def reg(p, r):
    return p.r32(p.r32(tour416.REGISTRES) + 4 * r)


def pose(p, r, v):
    p.w32(p.r32(tour416.REGISTRES) + 4 * r, v)


def dire(p, texte):
    L.installer(p)
    try:
        L.ecrire(p, L.TAMPON, texte.encode() + b"\0")
        L.appeler(p, CHAT_SEND_TEXT, L.TAMPON)
    finally:
        L.retirer(p)


def q235(ps, r):
    a = ps[0]
    for p in ps:
        K.aller(p, 10)
    a.images(200)
    r["avant"] = [reg(a, k) for k in (109, 110, 117)]
    a.photo("x0-rendu")
    pose(a, 110, 0)
    pose(a, 117, 0)
    pose(a, 109, 3)
    a.images(30)
    a.photo("x1-pris")
    suite = []
    a.bouton("X", apres=30)
    for k in range(12):
        suite.append([reg(a, i) for i in (109, 110, 117)])
        if k in (0, 3):
            a.photo(f"x2-champ-{k}")
        a.images(60)
    r["suite"] = suite
    pose(a, 109, 0)
    a.images(60)
    a.photo("x3-fini")
    a.bouton("X", apres=60)
    r["apres"] = reg(a, 109)
    return min(x[0] for x in suite) == 2 and r["apres"] == 0


def q229(ps, r):
    for p in ps:
        K.aller(p, 16)
    ps[0].images(300)
    ok = True
    for i, (p, mot) in enumerate(zip(ps, ("pop", "make it BLAM now"))):
        avant = [reg(x, 132 + k) for x in ps for k in range(2)]
        p.lua("return function(k) return k > 1 end")
        dire(p, "personne")                                # aucun mot de la quête
        p.images(30)
        rien = [reg(x, 132 + k) for x in ps for k in range(2)]
        dire(p, mot)
        vu, image = [], 0
        for k in range(10):
            for x in ps:
                x.images(6)
            vu.append([reg(x, 132 + j) for x in ps for j in range(2)])
            if k % 2 == 0:
                p.photo(f"feu{i}-{k}")
        for k in range(6):
            p.images(40)
            p.photo(f"feu{i}-suite{k}")
        r[f"mot{i}"] = dict(mot=mot, avant=avant, rien=rien, vu=vu, image=image)
        ok &= avant == rien and any(v[2 * i + i] & 0x20000 for v in vu) and not any(v[2 * i + 1 - i] & 0x20000 for v in vu)
        p.images(300)
    return ok


def q211(ps, r):
    a = ps[0]
    r["ville"] = a.r32(PANNEAU)
    j = enligne.moi(a)
    B.dc_ecrire(a, j + tour416.POS, struct.pack("<3f", -190.0, 0.0, -30.0))
    B.dc_ecrire(a, j + tour416.ANGLE, struct.pack("<I", 0x4000 * 3))
    a.images(120)
    for k, an in enumerate((0xC000, 0x4000)):
        B.dc_ecrire(a, j + tour416.ANGLE, struct.pack("<I", an))
        a.bouton("L", tenu=20, apres=60)
        a.photo(f"panneau-{k}")
    K.aller(a, 2)
    r["temple"] = a.r32(PANNEAU)
    K.aller(a, 0, 600)
    a.images(200)
    r["retour"] = a.r32(PANNEAU)
    a.photo("retour")
    return bool(r["ville"]) and not r["temple"] and bool(r["retour"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--quete", type=int, required=True, choices=(211, 229, 235))
    ap.add_argument("--nb", type=int, default=1, choices=(1, 2))
    ap.add_argument("--coeurs", default="0,1")
    ap.add_argument("--sortie", type=pathlib.Path)
    o = ap.parse_args()
    c, n, r = o.coeurs.split(","), o.quete, dict(quete=o.quete, nb=o.nb, etapes={})
    dossier, cat, _e = K.quests()[n]
    with contextlib.ExitStack() as pile, ThreadPoolExecutor(2) as t:
        a = pile.enter_context(Partie(o.gdi, o.nom + "-a", None, c[0], serveur=True, console=1))
        ps = [a]
        if o.nb == 2:
            ps.append(pile.enter_context(Partie(o.gdi, o.nom + "-b", None, c[1], chez=a, console=2)))
        try:
            for p in ps:
                Q.preparer(p, "RAcaseal" if p is a else "FOnewm", 3000)
            if "AvailableIf" in K.json_servi(dossier, n):
                import re
                lu = lambda: sorted(set(re.findall(r"Login: Account:([0-9A-F]{8})", (a.d / "serveur/newserv.log").read_text(errors="replace"))))  # noqa: E731
                enligne.attendre(a, lambda: len(lu()) >= len(ps), "comptes au journal du serveur")
                for compte in lu():
                    a.ordre(f"update-account {compte} flags=DISABLE_QUEST_REQUIREMENTS")
            creer_ep2(a)
            for p in ps[1:]:
                multi.rejoindre(p)
                tours348.au_guichet(a, p)
            K.menu(a, a, n, cat, r)
            K.prendre(a, ps, t)
            r["ok"] = bool({211: q211, 229: q229, 235: q235}[n](ps, r))
        except Exception as x:  # noqa: BLE001
            r["panne"], r["ok"] = repr(x), False
            print(traceback.format_exc()[-900:])
            for p in ps:
                with contextlib.suppress(Exception):
                    p.photo("panne")
        r["serveur"] = journal(a, K.ERREURS)[:20]
        r["dossier_partie"] = a.d.name
    if o.sortie:
        (o.sortie / f"op{n}-{o.nb}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print({k: v for k, v in r.items() if k not in ("liste", "categories")})
    print("RÉUSSI" if r["ok"] else "RATÉ", f"opcodes de q{n}, {o.nb} console(s)", r.get("panne", ""))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
