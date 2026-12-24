"""Phase 296 : conversion de PSO______SYS en PSO_V25__SYS, dans Flycast (docs/dc/411-sauvegarde-socle.md).

  python3 -I tests/jeu/sauve296.py GDI VMU NOM [--ecran 151] [--carte ext.map] [--pleine --vmu2 A2.bin] [--banque]

VMU : carte de test (jamais celle de l'utilisateur) avec un ancien PSO______SYS écrit sur la console d'essai.
1. CONTINUE, jusqu'en ville hors ligne : la conversion a lieu après l'écran d'enregistrement (mot 8C03FA30) ; puis une sauvegarde (tâche de fond,
   état 3, celui de la sauvegarde du jeu). Fin : PSO______SYS identique à l'octet, PSO_V25__SYS de 20 blocs, bloc
   d'extension scellé et marqué « converti ».
2. Nouvelle partie sur la carte obtenue : même personnage en ville, bloc relu tel quel.
--banque (phase 426) : 200 armes différentes mises en banque avant la sauvegarde (60 dans la fiche, 140 dans le bloc) ; relues pareilles
dans les deux fichiers et après le rechargement. Demande --carte.
--pleine : A1 et A2 n'ont que 19 blocs libres ; rien ne doit être écrit ; photos e0 à e3 (attendu : écran de place,
TAdVmuSpace). Si A2 a la place, le jeu passe de lui-même au choix de carte (TAdVmuSpace ne s'arrête pas).
Les cartes produites restent dans le dossier des parties (hors dépôt)."""
import argparse
import hashlib
import json
import pathlib
import struct
import sys
import zlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import banc_gc_dc  # noqa: E402
import visite  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from vmu import BLOC, FIN, LIBRE, Carte  # noqa: E402

PART1, PART2, TACHE = 0x8C4EC4E0, 0x8C4EC4E4, 0x8C4EC5EC                 # char_file_part1 ; vmu_file_task_state
LU, IMAGE, EXT_T = 0x280, 0x16FC, 0xE84
ANCIEN, NOUVEAU = "PSO______SYS", "PSO_V25__SYS"


def bloc_de(f):
    """(bloc d'extension, fautes) d'un fichier PSO_V25__SYS."""
    e = bytearray(f[LU + IMAGE:LU + IMAGE + EXT_T])
    fautes = []
    if e[:4] != b"P25S" or struct.unpack_from("<HH", e, 4) != (1, EXT_T):
        fautes.append(f"en-tête du bloc : {bytes(e[:8]).hex()}")
    crc, = struct.unpack_from("<I", e, 8)
    e[8:12] = bytes(4)
    if zlib.crc32(e) != crc:
        fautes.append(f"CRC du bloc {crc:08X}, calculé {zlib.crc32(e):08X}")
    return bytes(e), fautes


def fiche(p):
    a = p.r32(PART1)
    d = p.lire(a, 0x41C)
    return dict(nom=d[0x370:0x380].hex(), niveau=struct.unpack_from("<i", d, 0x364)[0],
                classe=d[0x3A1], stats=struct.unpack_from("<7h", d, 0x34C))


def vivant(p, carte):
    """Bloc vivant en mémoire (_ext296_vif depuis la phase 297, adresse lue dans ext.map de la construction)."""
    if not carte:
        return None
    a = next(int(l.split()[0], 16) for l in pathlib.Path(carte).read_text().splitlines() if l.split()[1:2] == ["_ext296_vif"])
    return p.lire(a, EXT_T)


def objets_banque(n=200):
    """200 armes, toutes différentes : genre, numéro, nombre de coups, pourcentages."""
    return [struct.pack("<12BI4BHH", 0, 1 + k % 12, k // 12 % 5, k % 4, 0, 0, 1, k % 100, 2, 1 + k // 4, 0, 0, 0x00A00000 + k, 0, 0, 0, 0, 1, 1)
            for k in range(n)]


def banque(p, carte, mettre=None):
    """[entrées] de la banque en mémoire : 60 dans la fiche (partie 2, +0x244), le reste dans le bloc vivant. mettre : les écrit d'abord."""
    f = p.r32(PART2) + 0x244
    v = next(int(x.split()[0], 16) for x in pathlib.Path(carte).read_text().splitlines() if x.split()[1:2] == ["_ext296_vif"])
    if mettre:
        banc_gc_dc.dc_ecrire(p, f, struct.pack("<I", len(mettre)))
        banc_gc_dc.dc_ecrire(p, f + 8, b"".join(mettre[:60]))
        banc_gc_dc.dc_ecrire(p, v + 0x10, struct.pack("<I", len(mettre)) + b"".join(mettre[60:]))
    b = p.lire(f + 8, 60 * 0x18) + p.lire(v + 0x14, 140 * 0x18)
    return [b[i:i + 0x18] for i in range(0, len(b), 0x18) if b[i + 0x16]]


def partie(gdi, vmu, nom, ecran, carte, sauver=True, vmu2=None, garder=None):
    """garder : entrées mises en banque avant la sauvegarde ; r["banque"] : celles qui sont en mémoire à la fin."""
    r = {}
    with Partie(gdi, nom, ecran, "0-3", vmu=vmu, vmu2=vmu2) as p:
        try:
            visite.demarrer(p, delai=150)
            r["fiche"] = fiche(p)
            r["vivant"] = (v := vivant(p, carte)) and dict(drapeaux=struct.unpack_from("<I", v, 0xC)[0], materiaux=list(v[0xD34:0xD3C]))
            p.photo("ville")
            if garder:
                if banque(p, carte, garder if sauver else None) != garder:
                    raise Panne("banque : pas les 200 objets attendus")
                r["banque"] = len(garder)
            if sauver:
                p.w32(TACHE, 3)                          # sauvegarde par la tâche de fond (char_file_store_local_player, 4, 5, 6)
                for _ in range(100):
                    p.images(10)
                    if p.r32(TACHE) == 0:
                        break
                r["tache"] = p.r32(TACHE)
                p.images(120)
        except Panne as e:
            r["panne"] = str(e)
            p.photo("panne")
        sortie = p.d / "data/flycast/MK-51193_vmu_save_A1.bin"
    return r, sortie


def ecrans(gdi, vmu, vmu2, nom, ecran):
    """VMU pleine : titre, « CONTINUE », puis A trois fois ; une photo par écran (attendu : écran de place)."""
    r = {}
    with Partie(gdi, nom, ecran, "0-3", vmu=vmu, vmu2=vmu2) as p:
        try:
            visite.titre(p)
            for i in range(4):
                p.images(90)
                r[f"e{i}"] = p.r32(visite.ECRAN_MENU)
                p.photo(f"e{i}")
                p.bouton("A")
        except Panne as e:
            r["panne"] = str(e)
        sortie = p.d / "data/flycast/MK-51193_vmu_save_A1.bin"
    return r, sortie


def pleine(vmu, dest):
    """Copie de la carte où les blocs libres sont marqués pris (sans fichier) jusqu'à n'en laisser que 19."""
    c = Carte(pathlib.Path(vmu).read_bytes())
    o = bytearray(c.o)
    fat = c.fat_at * BLOC
    reste = c.libres() - 19
    for b in range(c.utiles):
        if reste and struct.unpack_from("<H", o, fat + 2 * b)[0] == LIBRE:
            struct.pack_into("<H", o, fat + 2 * b, FIN)
            reste -= 1
    pathlib.Path(dest).write_bytes(bytes(o))
    assert Carte(bytes(o)).libres() == 19
    return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("vmu")
    ap.add_argument("nom")
    ap.add_argument("--ecran", type=int, default=151)
    ap.add_argument("--carte", help="ext.map de la construction (bloc vivant)")
    ap.add_argument("--pleine", action="store_true")
    ap.add_argument("--banque", action="store_true")
    ap.add_argument("--vmu2", help="--pleine : carte A2 de départ (sans fichier PSO), remplie à 19 blocs libres")
    a = ap.parse_args()
    if not 151 <= a.ecran <= 159:
        raise SystemExit("écrans :151 à :159 seulement")
    avant = Carte(pathlib.Path(a.vmu).read_bytes())
    if NOUVEAU in avant.fichiers() or ANCIEN not in avant.fichiers():
        raise SystemExit("carte de départ : PSO______SYS seul attendu")
    ancien = avant.lire(ANCIEN)
    out = dict(ancien_sha1=hashlib.sha1(ancien).hexdigest(), libres_avant=avant.libres())
    vmu = a.vmu
    if a.pleine:                                         # A1 : ancien fichier, 19 blocs libres ; A2 : 19 blocs libres
        vmu = pleine(a.vmu, pathlib.Path(a.vmu).with_name(pathlib.Path(a.vmu).stem + "-19.bin"))
        vmu2 = pleine(a.vmu2, pathlib.Path(a.vmu2).with_name(pathlib.Path(a.vmu2).stem + "-19.bin"))
        out["libres_avant"] = 19
        r1, s1 = ecrans(a.gdi, vmu, vmu2, a.nom + "-1", a.ecran)
    else:
        r1, s1 = partie(a.gdi, vmu, a.nom + "-1", a.ecran, a.carte, garder=objets_banque() if a.banque else None)
    apres = Carte(s1.read_bytes())
    out["essai1"] = r1
    out["fichiers"] = {n: v[1] for n, v in apres.fichiers().items()}
    out["libres_apres"] = apres.libres()
    out["ancien_intact"] = apres.lire(ANCIEN) == ancien if ANCIEN in apres.fichiers() else False
    fautes = [] if out["ancien_intact"] else ["ancien fichier changé ou absent"]
    if a.pleine:
        if NOUVEAU in apres.fichiers():
            fautes.append("VMU pleine : nouveau fichier écrit")
    else:
        if out["fichiers"].get(NOUVEAU) != 20:
            fautes.append(f"nouveau fichier : {out['fichiers'].get(NOUVEAU)} blocs")
        else:
            f = apres.lire(NOUVEAU)
            e, fe = bloc_de(f)
            fautes += fe
            out["bloc"] = dict(drapeaux=struct.unpack_from("<I", e, 0xC)[0], materiaux=list(e[0xD34:0xD3C]),
                               commentaire=f[:16].decode("latin-1"))
            if out["bloc"]["drapeaux"] != 1:
                fautes.append(f"drapeaux du bloc {out['bloc']['drapeaux']}, attendu 1 (converti)")
            r2, s2 = partie(a.gdi, s1, a.nom + "-2", a.ecran, a.carte, sauver=False, garder=objets_banque() if a.banque else None)
            out["essai2"] = r2
            fin = Carte(s2.read_bytes())
            out["ancien_intact_2"] = fin.lire(ANCIEN) == ancien
            if not out["ancien_intact_2"]:
                fautes.append("ancien fichier changé au rechargement")
            if "panne" in r1 or "panne" in r2:
                fautes.append("panne")
            elif r2["fiche"] != r1["fiche"]:
                fautes.append(f"rechargé : {r2['fiche']} au lieu de {r1['fiche']}")
            if r2.get("vivant") and r2["vivant"]["materiaux"] != out["bloc"]["materiaux"]:
                fautes.append("bloc relu différent")
    out["fautes"] = fautes
    print(json.dumps(out, ensure_ascii=False, indent=1))
    sys.exit(bool(fautes))


if __name__ == "__main__":
    main()
