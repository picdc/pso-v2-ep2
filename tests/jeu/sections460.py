"""Phase 460 (docs/dc/600) : rares de l'épisode 2 rangés par classe, vus en jeu, en Ultimate, une section par classe.

  python3 -I tests/jeu/sections460.py client IMAGE.gdi NOM [--ecran 157] [--coeurs 12-13]
  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/sections460.py serveur IMAGE.gdi NOM [--sections Skyly]

L'attendu vient de l'ITEMRT.AFS de l'image. Monstre essayé : le premier dont le rare est une arme de la classe de la section et n'est
pas celui du GC. client : la table chargée par le jeu est celle de l'image, puis son vrai tirage, chance au plus haut, donne ce rare.
serveur : partie « Ver.2 Episode 2 » en Ultimate, $dropmode shared, $allrare : une demande 6x60 pour ce monstre donne ce rare."""
import argparse
import importlib.util
import pathlib
import re
import struct
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parents[1]
sys.path[:0] = [str(ICI), str(REPO / "tools")]
import butin411 as B  # noqa: E402
import butin_serveur as S  # noqa: E402
import campagne as C  # noqa: E402
import enligne  # noqa: E402
import ep2_enligne  # noqa: E402
from appel_local import ecrire, installer  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from version import journal  # noqa: E402

PERSOS = {"Skyly": "HUmar", "Purplenum": "RAmar", "Pinkal": "FOmarl"}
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


def choisir(gdi):
    """{section: (rt, 4 octets de la case, table des monstres)} d'après l'image ; en Ultimate."""
    T, conv = outil("sections460"), outil("weapon146").converters(REPO)
    iso = outil("gdi_build").GdiIso(str(gdi))
    armes = T.Armes(conv["itempmt"], conv["prs"].decompress(iso.read_file("PSO/ITEMPMT.PRS")))
    rt, pt = (conv["afs"].read(iso.read_file(f"PSO/{n}.AFS")).files for n in ("ITEMRT", "ITEMPT"))
    dix = [T.lire_rt(f)[0] for f in rt[70:80]]
    out = {}
    for nom in PERSOS:
        s = T.SECTIONS.index(nom)
        lacher = T.taux_monstres(pt[70 + s])
        k = next(k for k in MONSTRES_TEMPLE if k in dix[s] and lacher[k] and armes.classe(dix[s][k][1:]) == T.CLASSES[s]
                 and sum(d.get(k) == dix[s][k] for d in dix) <= 6)
        out[nom] = (k, dix[s][k], dix[s])
    return out


def fiche(p, section):
    T = outil("sections460")
    f = C.fiche(p)
    C.classe(f, PERSOS[section])
    f[SECTION] = T.SECTIONS.index(section)
    C.poser_fiche(p, f)


def client(o, cas):
    for section in o.sections:
        k, case, table = cas[section]
        with Partie(o.gdi, f"{o.nom}-{section}", o.ecran, o.coeurs) as p:
            try:
                C.demarrer(p, 2)
                fiche(p, section)
                C.aller(p, 1, 3, (0, 0))
                p.images(150)
                installer(p)
                d, pt, rt = (p.r32(a) for a in (B.ITEM_DROP, B.PT, B.RT))
                monstres = p.r32(rt)
                vue = p.lire(monstres, 0x64 * 4)
                attendu(f"{section} : table chargée", {i: vue[4 * i:4 * i + 4] for i in range(0x64) if vue[4 * i]} ==
                        {i: c for i, c in table.items() if i < 0x64}, True)
                taux = p.r32(pt + 0x1C)
                m = (taux + k) & ~3
                b = bytearray(p.lire(m, 4))
                b[taux + k - m] = 100
                ecrire(p, m, b)
                ecrire(p, monstres + 4 * k, bytes([0xFF]) + case[1:])
                vus = [B.appeler_monstre(p, d, k) for _ in range(12)]
                print("     ", section, f"monstre {k:#x}, tirages", [bytes(v).hex() for v in vus], flush=True)
                attendu(f"{section} : rare du monstre {k:#x} tiré", tuple(case[1:]) in vus, True)
            except Panne as e:
                attendu(f"{section} : panne", str(e), "")


def serveur(o, cas):
    boutons = ep2_enligne.boutons

    def ultimate(p, *t):                                     # dernier menu avant la création : trois lignes plus bas
        boutons(p, *(("DOWN",) * 3 + ("A",) if t == ("DOWN", "A") and not getattr(p, "vu", False) else t))
        if t == ("DOWN", "A"):
            p.vu = True
    ep2_enligne.boutons = ultimate
    for section in o.sections:
        k, case, _table = cas[section]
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
                p.ordre("cc $allrare", 20)
                for i in range(12):
                    S.envoyer(p, S.drop60(S.ident(p), 1, k, i), n=30, fn=S.AU_CHEF)
                p.images(150)
                p.photo("butin")
                specs = journal(p, r"Checking spec")
                codes = {m[1].replace(" ", "").lower()[:6] for x in specs if (m := re.search(r"=> ([0-9A-Fa-f ]+) with", x))}
                print("     ", section, f"monstre {k:#x}", *specs[:3], sep="\n        ", flush=True)
                attendu(f"{section} : rare tiré par le serveur", codes, {case[1:].hex()})
                attendu(f"{section} : créé", bool(journal(p, r"(?i)creat.*item")), True)
                attendu(f"{section} : erreurs", journal(p, r"Ignored error in subcommand|disconnect")[:3], [])
            except Panne as e:
                p.photo("panne")
                attendu(f"{section} : panne", str(e), "")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=("client", "serveur"))
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--sections", type=lambda v: v.split(","), default=list(PERSOS))
    ap.add_argument("--ecran", type=int, default=157)
    ap.add_argument("--coeurs", default="12-13")
    o = ap.parse_args()
    cas = choisir(o.gdi)
    print({s: (hex(k), c.hex()) for s, (k, c, _t) in cas.items()}, flush=True)
    (client if o.mode == "client" else serveur)(o, cas)
    return bool(fautes)


if __name__ == "__main__":
    sys.exit(main())
