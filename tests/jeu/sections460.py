"""Phases 460 et 462 (docs/dc/600, 602) : rares rangés par classe, plusieurs par monstre, vus en jeu en Ultimate, une section par classe.

  python3 -I tests/jeu/sections460.py client IMAGE.gdi NOM [--ecran 157] [--coeurs 12-13] [--tirages 200] [--episode 2]
  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/sections460.py serveur IMAGE.gdi NOM [--sections Skyly]

  python3 -I tests/jeu/sections460.py ajoute IMAGE.gdi NOM --sections Skyly --monstre 29 --rare 002000 [--etage 1] [--coups 250]

L'attendu vient de l'ITEMRT.AFS de l'image. Monstre essayé : la plus grande liste parmi ceux qui lâchent le plus de rares.
client : la table chargée par le jeu est celle de l'image ; puis son vrai tirage, taux de la table inchangés (lâcher à 100 %), donne
chaque rare à la fréquence écrite. serveur : partie « Ver.2 Episode 2 » en Ultimate, $dropmode shared : pour ce monstre, il compare un
nombre à la même liste, mêmes chances, même ordre ; avec $allrare, il crée le premier. ajoute (phase 481, docs/dc/627) : le rare RARE,
donné au monstre MONSTRE par la répartition ; sa chance est forcée dans la table chargée, puis de vrais monstres sont tués à l'arme :
l'objet doit être au sol, puis ramassé. Marche aussi sur une image --butin-sections gc."""
import argparse
import collections
import importlib.util
import pathlib
import re
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parents[1]
sys.path[:0] = [str(ICI), str(REPO / "tools")]
import butin411 as B  # noqa: E402
import butin438  # noqa: E402
import butin_serveur as S  # noqa: E402
import campagne as C  # noqa: E402
import deux346  # noqa: E402
import enligne  # noqa: E402
import ep2_enligne  # noqa: E402
import temple359  # noqa: E402
from appel_local import ecrire, installer  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from version import journal  # noqa: E402

PERSOS = {"Skyly": "HUmar", "Purplenum": "RAmar", "Pinkal": "FOmarl", "Whitill": "HUmar"}
SECTION = 0x3A0
MONSTRES_TEMPLE = (0x34, 0x35, 0x0D, 0x0C, 0x01, 0x05, 0x03, 0x29, 0x2A, 0x2B, 0x25, 0x49, 0x18, 0x19, 0x1E, 0x1F, 0x36, 0x37)
fautes = []


def outil(nom):
    if nom not in sys.modules:
        s = importlib.util.spec_from_file_location(nom, REPO / "tools" / "dc" / f"{nom}.py")
        sys.modules[nom] = importlib.util.module_from_spec(s)
        s.loader.exec_module(sys.modules[nom])
    return sys.modules[nom]


def attendu(quoi, vu, prevu):
    print("OK   " if vu == prevu else "FAUTE", quoi, vu, "" if vu == prevu else f"attendu {prevu}", flush=True)
    if vu != prevu:
        fautes.append(quoi)


def choisir(gdi, episode, table=None):
    """{section: (monstre, sa liste, {monstre: liste}, lignes de caisse)} d'après l'image ; en Ultimate."""
    T, conv = outil("sections460"), outil("weapon146").converters(REPO)
    iso = outil("gdi_build").GdiIso(str(gdi))
    rt, pt = (conv["afs"].read(iso.read_file(f"PSO/{n}.AFS")).files for n in ("ITEMRT", "ITEMPT"))
    if table:
        rt = conv["afs"].read(pathlib.Path(table).read_bytes()).files
    debut = 40 * (episode - 1) + 30
    out = {}
    for nom in PERSOS:
        s = T.SECTIONS.index(nom)
        cases, lignes = T.lire_rt(rt[debut + s])
        listes = {k: [c] + [x for z, x in lignes if z == 0x80 + k] for k, c in cases.items()}
        lacher = T.taux_monstres(pt[debut + s])
        bons = [k for k in listes if 0 < k < 0x64 and lacher[k] and (episode == 1 or k in MONSTRES_TEMPLE)]
        bons.sort(key=lambda k: -sum(T.chance(c[0]) for c in listes[k]))
        k = max(bons[:6], key=lambda k: len(listes[k]))
        out[nom] = (k, listes[k], listes, lignes)
    return out


def fiche(p, section):
    T = outil("sections460")
    f = C.fiche(p)
    C.classe(f, PERSOS[section])
    f[SECTION] = T.SECTIONS.index(section)
    C.poser_fiche(p, f)


def client(o, cas):
    T = outil("sections460")
    for section in o.sections:
        k, liste, listes, lignes = cas[section]
        with Partie(o.gdi, f"{o.nom}-{section}", o.ecran, o.coeurs) as p:
            try:
                C.demarrer(p, o.episode)
                fiche(p, section)
                C.aller(p, 1, 3, (0, 0))
                p.images(150)
                installer(p)
                d, pt, rt = (p.r32(a) for a in (B.ITEM_DROP, B.PT, B.RT))
                m, n, za, zi = struct.unpack("<4I", p.lire(rt, 16))
                haut = 0x33 if o.episode == 1 else 0x64
                vue, z, it = p.lire(m, 0x64 * 4), p.lire(za & ~3, (n + 7) & ~3)[za & 3:], p.lire(zi & ~3, 4 * n + 4)[zi & 3:]
                attendu(f"{section} : table chargée", ({i: vue[4 * i:4 * i + 4] for i in range(haut) if vue[4 * i]},
                                                       [(z[i], bytes(it[4 * i:4 * i + 4])) for i in range(n) if it[4 * i]]) ==
                        ({i: v[0] for i, v in listes.items() if i < haut}, lignes), True)
                taux = p.r32(pt + 0x1C)
                x = (taux + k) & ~3
                b = bytearray(p.lire(x, 4))
                b[taux + k - x] = 100
                ecrire(p, x, b)
                vus = collections.Counter(bytes(B.appeler_monstre(p, d, k)).hex() for _ in range(o.tirages))
                reste, chi, n = 1.0, 0.0, o.tirages
                for c in liste:
                    q = T.chance(c[0]) / 2 ** 32
                    reste -= q
                    chi += (vus[c[1:].hex()] - n * q) ** 2 / (n * q)
                    print(f"      {section} monstre {k:#x} : {c[1:].hex()} voulu {n * q:.1f}, vu {vus[c[1:].hex()]}", flush=True)
                autres = n - sum(vus[c[1:].hex()] for c in liste)
                chi += (autres - n * reste) ** 2 / (n * reste)
                print(f"      sans rare : voulu {n * reste:.1f}, vu {autres} ; khi2 {chi:.1f} pour {len(liste)} degrés", flush=True)
                attendu(f"{section} : fréquences", chi < len(liste) + 4 * (2 * len(liste)) ** 0.5, True)
            except Panne as e:
                attendu(f"{section} : panne", str(e), "")


def ajoute(o, cas):
    """La ligne du rare ajouté passe à 7 chances sur 8, les autres rares du monstre à 0 ; lui seul lâche des objets."""
    T, section, k, rare = outil("sections460"), o.sections[0], int(o.monstre, 16), bytes.fromhex(o.rare)
    _k, _l, listes, _lignes = cas[section]
    ligne = next((c for c in listes[k] if c[1:] == rare), None)
    attendu(f"{section} : rare {o.rare} dans la liste du monstre {k:#x}", ligne is not None, True)
    ligne2 = o.episode == 2                                  # épisode 2 : en ligne, butin tiré par le client (hors ligne, le banc n'y trouve pas de monstre)
    if ligne2:
        en_ultimate()
    with Partie(o.gdi, o.nom, o.ecran, o.coeurs, **({"serveur": True} if ligne2 else {})) as p:
        try:
            if ligne2:
                p.images(60)
                p.accelerer()
                enligne.menu_mode(p)
                p.accelerer(False)
            else:
                C.demarrer(p, o.episode)
            f = C.fiche(p)
            C.niveau_exp(p, f, 200)
            C.niveau(f, 200, atp=6000, ata=1900, hp=1500, dfp=500)
            arme = {"Skyly": "000100", "Purplenum": "000600", "Pinkal": "000100", "Whitill": "000100"}[section]
            C.objets(f, [(bytes.fromhex(arme) + bytes(9), b"", True), bytes.fromhex("030000000005")])
            C.poser_fiche(p, f)
            fiche(p, section)
            if section == "Skyly":                           # androïde : une Poison Lily ne le paralyse pas (doc 549) ; même section, même classe de table
                f = C.fiche(p)
                C.classe(f, "HUcast")
                C.poser_fiche(p, f)
            if ligne2:
                enligne.connexion(p, aide=True)
                ep2_enligne.creer_ep2(p)
                p.accelerer()
                p.ordre("cc $dropmode client", 20)
                enligne.aller(p, o.etage, 400)
            else:
                C.aller(p, o.etage, 3, (0, 0))
            p.images(150)
            installer(p)
            pt, rt = p.r32(B.PT), p.r32(B.RT)
            m, n, za, zi = struct.unpack("<4I", p.lire(rt, 16))
            zones = p.lire(za & ~3, (n + 7) & ~3)[za & 3:]
            places = [m + 4 * k] + [zi + 4 * i for i in range(n) if zones[i] == 0x80 + k]
            vues = [bytes(p.lire(a, 4)) for a in places]
            attendu("liste chargée par le jeu", vues, listes[k])
            print(f"      chance écrite : 1 sur {2 ** 32 / T.chance(ligne[0]):.0f}, forcée à 7 sur 8", flush=True)
            for a, c in zip(places, vues):
                b = bytearray(p.lire(a & ~3, 4))             # lignes de la liste : pas forcément alignées
                b[a & 3] = 0xFF if c[1:] == rare else 0
                ecrire(p, a & ~3, b)
            taux = p.r32(pt + 0x1C)
            b = bytearray(p.lire(taux & ~3, 0x68))
            b[taux & 3:(taux & 3) + 0x64] = bytes(100 if i == k else 0 for i in range(0x64))
            ecrire(p, taux & ~3, b)
            code, tombes = o.rare, []
            points, coups = temple359.arrets(p), 0
            while points and coups < o.coups and not tombes:
                deux346.aller_sur(p, *points.pop(0), 30)
                for _ in range(40):                          # les monstres vivants autour, l'un après l'autre
                    vivants = [i for i, v in deux346.releve(p)["vivants"].items() if not v["mort"]]
                    if not vivants or tombes:
                        break
                    coups += 1
                    n = deux346.frapper(p, vivants[coups % len(vivants)], 300)
                    print(f"      coup {coups} : {n}", flush=True)
                    p.images(40)
                    tombes = [x for x in butin438.au_sol(p) if x[2] == code]
            morts = sum(1 for e in deux346.releve(p)["ennemis"] if e["drapeaux"] & deux346.MORT)
            print(f"      {coups} coups, {morts} morts, au sol {[c for _a, _n, c in butin438.au_sol(p)]}", flush=True)
            p.photo("au-sol")
            attendu("rare ajouté au sol", bool(tombes), True)
            attendu("aucun autre équipement au sol", [c for _a, _n, c in butin438.au_sol(p) if c != code and c[:2] in ("00", "01", "02")], [])
            if tombes:
                attendu("ramassé", butin438.prendre(p, tombes[0][1]), True)
                p.photo("ramasse")
        except Panne as e:
            p.photo("panne")
            attendu(f"{section} : panne", str(e), "")


def en_ultimate():
    """La partie d'épisode 2 se crée en Ultimate."""
    boutons = ep2_enligne.boutons

    def ultimate(p, *t):                                     # dernier menu avant la création : trois lignes plus bas
        boutons(p, *(("DOWN",) * 3 + ("A",) if t == ("DOWN", "A") and not getattr(p, "vu", False) else t))
        if t == ("DOWN", "A"):
            p.vu = True
    ep2_enligne.boutons = ultimate


def serveur(o, cas):
    en_ultimate()
    for section in o.sections:
        k, liste, _listes, _lignes = cas[section]
        with Partie(o.gdi, f"{o.nom}-{section}", o.ecran, o.coeurs, serveur=True, patch=S.APPEL) as p:
            try:
                p.images(60)
                p.accelerer()
                enligne.menu_mode(p)
                p.accelerer(False)
                p.lua(f"flycast.memory.write16({S.VERSION}, {S.MOV2A})")
                f = C.fiche(p)
                C.niveau_exp(p, f, 200)
                C.niveau(f, 200, atp=1300, ata=1900, hp=1500, dfp=500)
                C.poser_fiche(p, f)
                fiche(p, section)
                enligne.connexion(p, aide=True)
                ep2_enligne.creer_ep2(p)
                p.accelerer()
                enligne.aller(p, 1, 400)
                p.ordre("cc $dropmode shared", 20)
                for i in range(o.demandes + 4):
                    if i == o.demandes:
                        p.images(150)
                        normaux = journal(p, r"specs to check|Checking spec")
                        p.ordre("cc $allrare", 20)
                    S.envoyer(p, S.drop60(S.ident(p), 1, k, i), n=30, fn=S.AU_CHEF)
                p.images(150)
                p.photo("butin")
                T, vues = outil("sections460"), []
                for x in normaux:                            # un tirage par demande qui lâche ; liste entière si rien n'est sorti
                    if "specs to check" in x:
                        vues.append([])
                    elif m := re.search(r"spec ([0-9A-F]{8}) => ([0-9A-Fa-f]{6})", x):
                        vues[-1].append((int(m[1], 16), m[2].lower()))
                voulu = [(T.chance(c[0]), c[1:].hex()) for c in liste]
                print("     ", section, f"monstre {k:#x}, {len(vues)} tirages, listes lues :", [len(v) for v in vues], flush=True)
                attendu(f"{section} : même liste au serveur ({len(voulu)} rares)", max(vues, key=len, default=[]) == voulu, True)
                attendu(f"{section} : mêmes débuts", all(v == voulu[:len(v)] for v in vues), True)
                premiers = {m[1].lower() for x in journal(p, r"Checking spec")[-2:] if (m := re.search(r"=> ([0-9A-Fa-f]{6})", x))}
                attendu(f"{section} : $allrare", premiers, {voulu[0][1]})
                attendu(f"{section} : créé", bool(journal(p, r"(?i)creat.*item")), True)
                attendu(f"{section} : erreurs", journal(p, r"Ignored error in subcommand|disconnect")[:3], [])
            except Panne as e:
                p.photo("panne")
                attendu(f"{section} : panne", str(e), "")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=("client", "serveur", "ajoute"))
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--sections", type=lambda v: v.split(","), default=list(PERSOS))
    ap.add_argument("--ecran", type=int, default=157)
    ap.add_argument("--coeurs", default="12-13")
    ap.add_argument("--tirages", type=int, default=200)
    ap.add_argument("--episode", type=int, choices=(1, 2), default=2)
    ap.add_argument("--monstre", help="ajoute : numéro du monstre, en hexadécimal")
    ap.add_argument("--rare", help="ajoute : code du rare, six chiffres hexadécimaux")
    ap.add_argument("--table", help="serveur : l'attendu vient de cet ItemRT (serveur multiplié seul), pas de l'image")
    ap.add_argument("--demandes", type=int, default=12, help="serveur : demandes de butin ; la liste entière ne se lit que si aucun rare ne sort")
    ap.add_argument("--etage", type=int, default=1)
    ap.add_argument("--coups", type=int, default=250)
    o = ap.parse_args()
    cas = choisir(o.gdi, o.episode, o.table)
    print({s: (hex(k), [c.hex() for c in v]) for s, (k, v, _t, _l) in cas.items()}, flush=True)
    {"client": client, "serveur": serveur, "ajoute": ajoute}[o.mode](o, cas)
    return bool(fautes)


if __name__ == "__main__":
    sys.exit(main())
