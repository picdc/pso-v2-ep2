"""Phase 427 (docs/dc/537) : échanger des objets à deux en ligne. En Ver.2, on pose l'objet au sol et l'autre le ramasse.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/echange427.py IMAGE.gdi NOM [--ecrans 156,157] [--coeurs 0-1,2-3] [--recreer | --sans-combat]

Deux Flycast, un newserv local isolé, partie d'épisode 1, Forêt (newserv garde les parties
d'épisode 2 pour un seul joueur). A : SEALED J-SWORD à 100 victimes (équipée), 99 Photon Drops,
Heart Key, BLUE BARRIER, une arme de la 420. B : 10 Photon Drops.
La pose et le retrait d'arme appellent les fonctions du jeu (celles du menu) ; le ramassage est la touche A devant l'objet.
Relevé à chaque pas : l'arme vue par A, la copie de A vue par B, l'objet au sol sur chaque console, les deux sacs, le journal du serveur."""
import argparse
import json
import pathlib
import struct
import sys
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import campagne as C  # noqa: E402
import descelle419 as D  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import visite  # noqa: E402
from appel_local import TAMPON, appeler, installer  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from tour416 import MOV2A, VERSION, taches  # noqa: E402
from version import journal  # noqa: E402

SUPPRIMER, CREER = 0x8C02330C, 0x8C023BB4               # 6x29 et 6x2B : ceux de « Use » (doc 519)
POSER, RETIRER = 0x8C02349C, 0x8C022538
EPEE, DROPS, CLE, BOUCLIER, RECENTE = "003300", "031000", "030e6a", "01023d", "000212"


def objet(code, n=0, reste=""):
    b = bytearray(bytes.fromhex(code) + bytes(9))
    b[5] = n
    if reste:
        b[6:12] = bytes.fromhex(reste)
    return bytes(b)


def joueur(p, i):
    return p.r32(visite.JOUEUR + 4 * i)


def objets(p):
    """Objets vivants du jeu : (adresse, code, id, tenu, attributs)."""
    out = []
    for o in taches(p, "TItem"):
        b = p.lire(o + 0xE4, 0x58)
        code = "%02x%02x%02x" % (b[0x134 - 0xE4], b[0x136 - 0xE4], b[0x138 - 0xE4])
        out.append((o, code, struct.unpack_from("<I", b, 4)[0], struct.unpack_from("<H", b, 0)[0], p.lire(o + 0x1E8, 6).hex()))
    return out


def au_sol(p, code):
    return [x for x in objets(p) if x[1] == code and x[3] == 0]


def porte_par(p, i):
    """Attributs de l'arme portée par le joueur de la place i, vus de la console p."""
    j = joueur(p, i)
    if not j:
        return None
    for k in range(13):
        o = p.r32(j + D.PORTE + 4 * k)
        if o and p.lire(o + 0x134, 1)[0] == 0:
            return p.lire(o + 0x1E8, 6).hex()
    return None


def sac(p):
    D.sauver(p)
    return D.sac(p)


def identifiant(p, code):
    """Numéro de l'objet dans le sac de cette console."""
    s = [x for x in objets(p) if x[1] == code and x[3]]
    if not s:
        raise Panne(f"{code} pas tenu : {[x[1:4] for x in objets(p)]}")
    return s[0][2]


def placer(p, x, y, z):
    j = p.r32(visite.JOUEUR + 4 * p.place)
    for k, v in enumerate(struct.unpack("<3I", struct.pack("<3f", x, y, z))):
        p.w32(j + D.POS + 4 * k, v)
    p.images(40)


def poser(a, b, code, n=1):
    """A pose n objets ; rend (vus au sol par A, vus au sol par B)."""
    i = identifiant(a, code)
    appeler(a, POSER, joueur(a, a.place), i, n)
    a.images(240)
    b.images(120)
    return [[x[1:] for x in au_sol(p, code)] for p in (a, b)]


def ramasser(p, code, essais=12):
    """Se place sur l'objet et appuie sur A."""
    for k in range(essais):
        s = au_sol(p, code)
        if not s:
            return True
        x, y, z = struct.unpack("<3f", p.lire(s[0][0] + D.POS, 12))
        placer(p, x + (k % 3), y, z)
        p.bouton("A", apres=90)
    return not au_sol(p, code)


def victimes(p, n, vraies):
    """vraies : monstres tués par des coups. Sinon le compteur de victimes du joueur, que lit l'épée, avance tout seul."""
    if vraies:
        return D.tuer(p, n)
    a = joueur(p, 0) + D.VICTIMES
    for _ in range(n):
        C.w16(p, a, C.u16(p, a) + 1)
        p.images(20)


def preparer(p, objets_sac):
    p.images(60)
    p.accelerer()
    enligne.menu_mode(p)
    p.accelerer(False)
    p.lua(f"flycast.memory.write16({VERSION}, {MOV2A})")
    f = C.fiche(p)
    C.classe(f, "HUmar")
    C.niveau_exp(p, f, 200)
    C.niveau(f, 200, atp=1300, ata=1900, hp=1500, dfp=500)
    C.objets(f, objets_sac)
    C.poser_fiche(p, f)
    enligne.connexion(p, aide=True)


def jouer(o):
    r = {}

    def noter(quoi, v):
        r[quoi] = v
        print(quoi, v, flush=True)
    e, c = o.ecrans.split(","), o.coeurs.split(",")
    with Partie(o.gdi, o.nom + "-a", int(e[0]), c[0], serveur=True) as a, Partie(o.gdi, o.nom + "-b", int(e[1]), c[1], chez=a) as b, \
            ThreadPoolExecutor(2) as t:
        def deux(f, *x):
            return [y.result() for y in [t.submit(f, p, *x) for p in (a, b)]]
        try:
            ta = t.submit(preparer, a, [(objet(EPEE, 0, "011e00008064"), b"", True), objet(DROPS, 99), objet(CLE, 1), objet(BOUCLIER),
                                        objet(RECENTE), objet("030000", 5)])
            tb = t.submit(preparer, b, [(objet("000100"), b"", True), objet(DROPS, 10), objet("030000", 5)])
            ta.result(), tb.result()
            enligne.creer_partie(a)
            multi.rejoindre(b)
            a.place, b.place = 0, 1
            deux(enligne.aller, 1)
            for p in (a, b):
                installer(p)
                p.images(200)
            deux(lambda p: p.photo("depart"))
            noter("départ, épée de A vue par A puis B", [porte_par(a, 0), porte_par(b, 0)])
            victimes(a, 3, not (o.recreer or o.sans_combat))
            deux(lambda p: p.images(60))
            noter("trois victimes, B au même étage", [porte_par(a, 0), porte_par(b, 0)])
            enligne.aller(b, 0)
            victimes(a, 2, not (o.recreer or o.sans_combat))
            noter("deux de plus, B en ville", [porte_par(a, 0), porte_par(b, 0)])
            enligne.aller(b, 1)
            b.images(200)
            noter("B revenu", [porte_par(a, 0), porte_par(b, 0)])
            noter("sacs avant", deux(sac))
            appeler(a, RETIRER, joueur(a, 0), identifiant(a, EPEE))
            a.images(120)
            if o.recreer:                                     # essai de réparation, par l'outil : la même arme, supprimée puis recréée
                d = next(x for x in sac(a) if x.startswith(EPEE))
                appeler(a, SUPPRIMER, joueur(a, 0), identifiant(a, EPEE), 1)
                a.images(30)
                for i, v in enumerate(struct.unpack("<5I", bytes.fromhex(d) + b"\xff" * 4 + bytes(4))):
                    a.w32(TAMPON + 4 * i, v)
                appeler(a, CREER, joueur(a, 0), TAMPON)
                a.images(120)
                noter("sac de A, arme recréée", sac(a))
            noter("épée au sol", poser(a, b, EPEE))
            deux(lambda p: p.photo("epee-sol"))
            noter("épée ramassée par B", ramasser(b, EPEE))
            noter("sacs, épée passée", deux(sac))
            if o.recreer:
                raise StopIteration
            for nom, code, n in (("40 Photon Drops", DROPS, 40), ("Heart Key", CLE, 1), ("BLUE BARRIER", BOUCLIER, 1), ("arme récente", RECENTE, 1)):
                noter(f"{nom} au sol", poser(a, b, code, n))
                deux(lambda p: p.photo(f"sol-{code}"))
                noter(f"{nom} ramassé par B", ramasser(b, code))
                a.images(120)
                noter(f"{nom} : reste au sol chez A", len(au_sol(a, code)))
                noter(f"sacs, {nom}", deux(sac))
            noter("59 Photon Drops au sol (B en a 50)", poser(a, b, DROPS, 59))
            noter("refusé à B (109 > 99)", not ramasser(b, DROPS, 4))
            b.photo("refus")
            noter("repris par A", ramasser(a, DROPS))
            noter("sacs à la fin", deux(sac))
            deux(lambda p: p.photo("fin"))
        except StopIteration:
            pass
        except Exception as x:  # noqa: BLE001 — l'état des deux consoles est utile
            r["panne"] = repr(x)
            print("PANNE", repr(x), flush=True)
            for p in (a, b):
                if p.p.poll() is None:
                    p.photo("panne")
        r["serveur"] = journal(a, r"dropped|split|picked up|created|Error (processing|in client)|Ignored error|not updated|disconnect")[-60:]
        print(*r["serveur"], sep="\n  ")
        (a.d / "resultat.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    return int("panne" in r)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--ecrans", default="156,157")
    ap.add_argument("--coeurs", default="0-1,2-3")
    ap.add_argument("--recreer", action="store_true", help="recrée l'épée avant de la poser ; victimes comptées sans combat ; s'arrête après l'épée")
    ap.add_argument("--sans-combat", action="store_true", help="victimes comptées sans combat, puis tous les objets")
    return jouer(ap.parse_args())


if __name__ == "__main__":
    sys.exit(main())
