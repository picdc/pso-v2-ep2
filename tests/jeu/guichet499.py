"""Phase 499 (docs/dc/645-pnj-equipement.md) : les douze PNJ du guichet, équipés selon leur niveau, hors ligne.

  python3 -I tests/jeu/guichet499.py IMAGE.gdi NOM [--coeurs 6] [--ta] [--part 0.3] [--sortie F.json]

Deux passes : Normal au niveau 5, Ultimate au niveau 200 (niveau du joueur écrit en mémoire ; le guichet le donne au PNJ). Chaque passe :
les douze PNJ, trois par trois (places 3, 2, 1). Relus en mémoire pour chacun : modèle, classe, niveau, arme, armure et bouclier
(TItem du PNJ), comparés à la référence Python (tools/dc/guichet406.meilleur : ItemPMT de la mémoire, stats du PNJ) ; niveaux de
techniques (npc_ai_params_table et TObjPlayer +0x404). Puis le PNJ est arrêté (leader 0xFFFF) et l'équipe vidée par un aller-retour à
l'étage 1. À la fin de la passe Ultimate, les trois nouveaux (HUcaseal, RAmarl, FOmar) restent : combat court en Forêt 1
(quete453.seul, --part des monstres), mémoire (sonde370 : creux >= 65 536, 0 refus), et avec --ta le TA (< 0,9). Photos : menu (12
lignes), fiches, les trois nouveaux en ville et en combat."""
import argparse
import json
import pathlib
import struct
import sys
import tempfile
import types
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parents[1]
sys.path[:0] = [str(ICI), str(REPO / "tools"), str(REPO / "tools" / "dc")]
import appel_local as L  # noqa: E402
import butin438 as BU  # noqa: E402
import campagne  # noqa: E402
import enligne  # noqa: E402
import guichet406 as G  # noqa: E402  (tests/jeu : le banc en ligne ; recruter, parler, joueurs)
import pilote  # noqa: E402
import quatre370 as Q  # noqa: E402
import quete453 as K  # noqa: E402
import sonde370 as S  # noqa: E402
import ta340 as TA  # noqa: E402
from enligne import JOUEUR, attendre  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
import importlib.util  # noqa: E402

_s = importlib.util.spec_from_file_location("outil406", REPO / "tools" / "dc" / "guichet406.py")
OUTIL = importlib.util.module_from_spec(_s)
_s.loader.exec_module(OUTIL)

SEQ_HORS_LIGNE, DIFF, REGLAGES, RACINE = 0x8C4EB5F0, 0x8C480EC0, 0x8C317898, 0x8C4EB5A4
LEADER, TECHS, STATS = 0x5F8, 0x404, 0x184
ORDRE = (10, 11, 12, 13, 14, 37, 16, 17, 42, 46, 55, 57)      # rangs du menu
NOUVEAUX = (46, 55, 57)


class Pmt:
    """ItemPMT de l'image, lu dans la mémoire de Flycast (même interface que tests/test_guichet499.Pmt)."""

    def __init__(self, p):
        self.p, self.root, self.cache = p, p.r32(RACINE), {}

    def _liste(self, off, g, taille, lire):
        if (off, g) not in self.cache:
            t = self.p.r32(self.root + off) + 8 * g
            n, a = self.p.r32(t), self.p.r32(t + 4)
            b = self.p.lire(a, taille * n) if n else b""
            self.cache[off, g] = [lire(b[taille * k:taille * (k + 1)]) for k in range(n)]
        return self.cache[off, g]

    def armes(self, g):
        h = lambda e, o: struct.unpack_from("<H", e, o)[0]  # noqa: E731
        return self._liste(4, g, 0x18, lambda e: dict(id=struct.unpack_from("<I", e)[0], equip=e[4], atp_max=h(e, 8),
                                                        atp_req=h(e, 0xA), mst_req=h(e, 0xC), ata_req=h(e, 0xE)))

    def armures(self, g):
        h = lambda e, o: struct.unpack_from("<H", e, o)[0]  # noqa: E731
        return self._liste(8, g - 1, 0x18, lambda e: dict(id=struct.unpack_from("<I", e)[0], dfp=h(e, 4), evp=h(e, 6), equip=e[0xA],
                                                            niveau=e[0xC]))

    def entree(self, c):
        t, g, k = c
        liste = self.armes(g) if t == 0 else self.armures(g)
        return liste[k] if k < len(liste) else None

    def rare(self, c):
        e = self.entree(c)
        if not e:
            return False
        if "etoiles" not in self.cache:
            # la table des étoiles de l'image va au-delà de 0x214 (objets du GC, ext/items176) : 0x300 entrées couvrent les 764
            self.cache["etoiles"] = self.p.lire(self.p.r32(self.root + 0x30), 0x300)
        i = e["id"] - 78
        return 0 <= i < len(self.cache["etoiles"]) and self.cache["etoiles"][i] >= 9

    def force(self, c):
        e = self.entree(c)
        return -1 if e is None else e["atp_max"] if c[0] == 0 else e["dfp"] + e["evp"]


def equipement(p, place):
    """{0 : arme, 1 : armure, 2 : bouclier} (type, groupe, cran) des TItem du PNJ de cette place."""
    out = {}
    for _o, _n, tenu, q, code, _vt in BU.titems(p):
        t, g, k = bytes.fromhex(code)
        if q == place and tenu in (1, 2) and (t == 0 or (t == 1 and g in (1, 2))):
            out[0 if t == 0 else g] = (t, g, k)
    return out


def relever(p, place):
    """Le PNJ de cette place, juste après sa création (npc_inventory_buffer : son modèle, le dernier préparé)."""
    j = p.r32(JOUEUR + 4 * place)
    m = p.r32(j + G.PARAM)
    st = struct.unpack("<7h", p.lire(p.r32(j + STATS), 14))
    lv = p.r32(p.r32(j + STATS) + 0x18)
    tpl = p.lire(0x8C4E8838 + 0x370, 0x50)
    return dict(place=place, modele=m, niveau=lv + 1, stats=st, equipement=equipement(p, place), techs=list(p.lire(j + TECHS, 19)),
                reglage=tuple(p.lire(REGLAGES + 0x28 * m + 0x20, 2)), classe=tpl[0x31], cflags=struct.unpack_from("<I", tpl, 0x34)[0],
                nom=tpl[:0x18].split(b"\0")[0].decode(errors="replace"))


def vider(p):
    """PNJ arrêtés (6x69 mode 1 : leader 0xFFFF), puis aller-retour à l'étage 1 : TNpcPlayerCtrl les détruit."""
    for k in range(1, 4):
        j = p.r32(JOUEUR + 4 * k)
        if j:
            p.lua(f"flycast.memory.write16({j + LEADER}, 0xFFFF)")
    enligne.aller(p, 1, 200)
    enligne.aller(p, 0, 300)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--coeurs", default="6")
    ap.add_argument("--ta", action="store_true")
    ap.add_argument("--part", type=float, default=0.3)
    ap.add_argument("--atp", type=int, default=1200)
    ap.add_argument("--sortie", type=pathlib.Path)
    o = ap.parse_args()
    if o.ta:
        with tempfile.TemporaryDirectory() as d:
            Q.CODE_TA = TA.construire(pathlib.Path(d))
        pilote.CFG = pilote.CFG.replace("[config]\n", "[config]\nDreamcast.RamMod32MB = yes\n")
    r = dict(gdi=str(o.gdi), passes=[], fautes=[], memoire=[])
    fautes = r["fautes"]

    def attendu(quoi, vu, prevu):
        print("OK   " if vu == prevu else "FAUTE", quoi, vu, "" if vu == prevu else f"attendu {prevu}", flush=True)
        if vu != prevu:
            fautes.append(quoi)
    G.SEQUENCE = SEQ_HORS_LIGNE
    with Partie(o.gdi, o.nom, None, o.coeurs) as p:
        try:
            campagne.demarrer(p, 1)
            p.accelerer(False)
            p.images(200)
            L.installer(p)
            S.poser(p)
            if Q.CODE_TA:
                Q.poser_ta(p)
            r["memoire"].append(dict(quoi="ville", **S.creux(p)))
            for diff, niv in ((0, 5), (3, 200)):
                p.w32(DIFF, diff)
                p.w32(p.r32(enligne.moi(p) + STATS) + 0x18, niv - 1)
                pmt = Pmt(p)
                passe = dict(difficulte=diff, niveau=niv, pnj=[])
                r["passes"].append(passe)
                for lot in range(4):
                    for k, rang in enumerate(range(3 * lot, 3 * lot + 3)):
                        p.w32(p.r32(enligne.moi(p) + STATS) + 0x18, niv - 1)   # à chaque fois : un étage recrée le joueur depuis sa fiche
                        G.parler(p)
                        photo = f"{diff}-{niv}-{rang:02}" if (lot == 0 and k == 0) or rang >= 9 else None
                        G.recruter(p, rang, photo)
                        place = 3 - k
                        attendre(p, lambda: p.r32(JOUEUR + 4 * place), f"PNJ {ORDRE[rang]}", 20)              # noqa: B023
                        attendre(p, lambda: p.r32(p.r32(JOUEUR + 4 * place) + G.CHARGE) == 0, "modèle du PNJ", 20)  # noqa: B023
                        x = relever(p, place)
                        passe["pnj"].append(x)
                        m, cf = ORDRE[rang], x["cflags"]
                        attendu(f"{diff}/{niv} rang {rang} : modèle, niveau", (x["modele"], x["niveau"]), (m, niv))
                        if m in NOUVEAUX:
                            attendu(f"modèle {m} : classe GC, nom", (x["classe"], x["nom"]), ({46: 9, 55: 11, 57: 10}[m], OUTIL.NOMS[x["classe"]]))
                        st = (x["stats"][0], x["stats"][1], x["stats"][5])
                        table = x["equipement"]
                        prevu = {}                                     # référence : depuis les objets de la table du jeu, lus en mémoire
                        e = p.r32((0x8C319CF8, 0x8C31B218, 0x8C31B318, 0x8C31B418)[diff] + 4 * m)
                        for i in range(5):
                            d = p.lire(e + 0x1C * i + 8, 3)
                            s = 0 if d[0] == 0 else d[1] if d[0] == 1 and d[1] in (1, 2) else None
                            if s is not None:
                                prevu[s] = OUTIL.meilleur(pmt, tuple(d), 0 if s == 0 else 1, OUTIL.FAMILLES[m] if s == 0 else s, cf, niv - 1, st)
                        attendu(f"{diff}/{niv} modèle {m} : arme, armure, bouclier", table, prevu)
                        t = OUTIL.technique(cf, niv - 1)
                        sans = p.r32(REGLAGES + 0x28 * m + 4) & 0x40
                        if not sans:
                            attendu(f"{diff}/{niv} modèle {m} : techniques (réglage)", x["reglage"], (t, t))
                            attendu(f"{diff}/{niv} modèle {m} : Resta et Anti du PNJ", (x["techs"][15], x["techs"][16]), (t, t))
                        print("     ", m, x["niveau"], table, "techs", x["reglage"], x["techs"][:9], flush=True)
                    r["memoire"].append(dict(quoi=f"{diff}/{niv} lot {lot}", **S.creux(p)))
                    if lot == 3:
                        p.images(120)
                        p.photo(f"{diff}-{niv}-nouveaux-ville")
                    if not (diff == 3 and lot == 3):
                        vider(p)
                        attendu(f"{diff}/{niv} lot {lot} : équipe vidée", len(G.joueurs(p)), 1)
            # combat court : Forêt 1, les trois nouveaux au niveau 200, Ultimate
            attendu("trois nouveaux", sorted(v[1] for k, v in G.joueurs(p).items() if k), sorted(NOUVEAUX))
            enligne.aller(p, 1, 300)
            p.photo("3-200-foret")
            r["memoire"].append(dict(quoi="forêt 1", **S.creux(p)))
            with ThreadPoolExecutor(1) as t:
                K.seul(p, t, types.SimpleNamespace(atp=o.atp, part=o.part), 1, r)
            p.photo("3-200-combat")
            r["apres_combat"] = {k: v for k, v in G.joueurs(p).items()}
            r["equipement_apres"] = {k: equipement(p, k) for k in range(1, 4) if p.r32(JOUEUR + 4 * k)}
            avant = {x["place"]: x["equipement"] for x in r["passes"][-1]["pnj"][-3:]}
            attendu("combat : même équipement", r["equipement_apres"], avant)
            r["memoire"].append(dict(quoi="combat", **S.creux(p)))
            enligne.aller(p, 0, 400)                                           # recharge en ville (doc 290) : l'équipement reste
            attendu("ville : même équipement", {k: equipement(p, k) for k in range(1, 4) if p.r32(JOUEUR + 4 * k)}, avant)
            p.photo("3-200-retour")
        except Panne as x:
            r["panne"] = str(x)
            print("PANNE", x, flush=True)
            p.photo("panne")
        finally:
            r["flycast"] = p.fautes()
            m = [x for x in r["memoire"] if x["tas"] is not None]
            r["pire"] = dict(refus=sum(x["refus"] for x in r["memoire"]), tas=min((x["tas"] for x in m), default=None))
            ta = [v[0] for vs in r.get("ta_pnj", {}).values() for v in vs]
            r["ta_pire"] = max(ta, default=None)
            r["memoire_ok"] = not r["pire"]["refus"] and (r["pire"]["tas"] or 0) >= Q.CREUX
            r["ta_ok"] = r["ta_pire"] is None or r["ta_pire"] < 0.9
            r["dossier"] = str(p.d)
    r["ok"] = not fautes and r["memoire_ok"] and r["ta_ok"] and "panne" not in r
    print(json.dumps({k: r[k] for k in ("pire", "ta_pire", "fautes", "ok", "dossier") if k in r}, ensure_ascii=False, default=str), flush=True)
    if o.sortie:
        o.sortie.write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str))
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
