"""Phase 493 (docs/dc/639) : une coupure brutale en ligne fait-elle perdre des objets ?

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/coupure493.py IMAGE.gdi NOM [--coupure console|liaison] [--patch ItemLossPrevention.s] [--poser] [--coeurs 0]

En ligne avec un sac connu (un sabre porté, trois armes, trois Monomates, 5000 mésètas) : partie, Forêt 1 (la dernière sauvegarde date de l’entrée au salon),
puis coupure : « console », Flycast tué net ; « liaison », le serveur tué, la console affiche l'erreur et revient au titre. Ensuite la même carte
mémoire sert à se reconnecter : le sac et les mésètas sont comparés. --patch : envoyé d'office par le serveur. --poser : un Monomate est posé
au sol avant la coupure (pour voir ce que devient l’objet posé)."""
import argparse
import json
import os
import pathlib
import shutil
import signal
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import appel_local as L  # noqa: E402
import butin438 as B  # noqa: E402
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import piege  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from version import journal  # noqa: E402

VMU = "data/flycast/MK-51193_vmu_save_A1.bin"
PLACES = {0x8C0280AA: 6, 0x8C16BDFE: 2, 0x8C17F1DC: 2, 0x8C17F2BA: 2, 0x8C180D0A: 2, 0x8C180DB0: 2, 0x8C181BC4: 2, 0x8C181C92: 2, 0x8C182BC6: 2,
          0x8C182BF4: 2, 0x8C1834D0: 2}                      # endroits du patch de newserv pour cette version
ETAT_SALON, COMPTE = 0x8C42C7E4, 0x14                        # lobby_state ; nombre de sauvegardes dans la partie 2 de la fiche


def avoirs(p):
    s = B.sacs(p)[p.r32(enligne.EMPLACEMENT)]
    return {"objets": sorted(str(v) for v in s.values()), "mesetas": B.argent(p), "sauvegardes": p.r32(p.r32(enligne.FICHE2) + COMPTE)}


def octets(p):
    return {f"{a:08X}": p.lire(a, n).hex() for a, n in PLACES.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--coupure", choices=("console", "liaison"), default="console")
    ap.add_argument("--patch")
    ap.add_argument("--poser", action="store_true")
    ap.add_argument("--coeurs", default="0")
    o = ap.parse_args()
    r = {"image": o.gdi, "coupure": o.coupure, "patch": bool(o.patch)}
    with Partie(o.gdi, o.nom + "-1", None, o.coeurs, serveur=True, patch=o.patch) as p:
        try:
            B.preparer(p, B.sac_de_depart(), 6000)
            enligne.creer_partie(p)
            L.installer(p)
            r["depart"] = avoirs(p)
            B.arriver(p, 1)
            p.images(400)
            if o.poser:
                n = next(n for _o, n, t, q, c, _v in B.titems(p) if t in (1, 2) and q == p.r32(enligne.EMPLACEMENT) and c.startswith("0300"))
                L.appeler(p, B.POSER, enligne.moi(p), n, 1)
                p.images(400)
            r["avant"], r["octets"] = avoirs(p), octets(p)
            p.photo("avant")
            if o.coupure == "console":
                p.p.send_signal(signal.SIGKILL)
                p.p.wait(20)
            else:
                pid = subprocess.run(["pgrep", "-P", str(p.p.pid), "newserv"], capture_output=True, text=True).stdout.split()
                if len(pid) != 1:
                    raise Panne(f"serveur introuvable : {pid}")
                os.kill(int(pid[0]), signal.SIGKILL)
                for k in range(120):                         # erreur, Start, retour au titre
                    p.images(120)
                    if k in (5, 20, 40):
                        p.photo(f"coupe-{k}")
                    p.bouton("START")
                    if p.r32(enligne.MODE) not in (enligne.EN_LIGNE, 15):
                        break
                r["mode_apres"] = p.r32(enligne.MODE)
                p.images(1200)
                p.photo("coupe-fin")
        except (Panne, B.L.Refus) as x:
            r["panne"] = repr(x)[:300]
            if p.p.poll() is None:
                p.photo("panne")
        r["fautes"], r["journal"] = p.fautes(), journal(p, r"auto patch|Function call|B3|ItemLoss")[:6]
        d = p.d
    shutil.copy(d / VMU, d / "carte-apres-coupure.bin")
    if "panne" not in r:
        with Partie(o.gdi, o.nom + "-2", None, o.coeurs, serveur=True, vmu=d / "carte-apres-coupure.bin") as p:
            try:
                p.images(60)
                p.accelerer()
                enligne.menu_mode(p)
                p.accelerer(False)
                p.lua(f"flycast.memory.write16({D.VERSION}, {D.MOV2A})")
                enligne.connexion(p, aide=True)
                piege.poser(p)
                enligne.attendre(p, lambda: enligne.moi(p), "salon", avant=lambda: p.bouton("A"))
                p.images(300)
                L.installer(p)
                r["retour"] = avoirs(p)
                p.photo("retour")
            except (Panne, B.L.Refus) as x:
                r["panne"] = repr(x)[:300]
                if p.p.poll() is None:
                    p.photo("panne")
            r["fautes"] += p.fautes()
    if "retour" in r:
        reste = list(r["avant"]["objets"])
        for x in r["retour"]["objets"]:
            if x in reste:
                reste.remove(x)
        r["perdus"], r["mesetas_perdus"] = reste, r["avant"]["mesetas"] - r["retour"]["mesetas"]
    (d / "resultat.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(json.dumps(r, ensure_ascii=False, indent=1))
    print("PANNE" if "panne" in r else "PERTE" if r["perdus"] or r["mesetas_perdus"] else "RIEN DE PERDU")
    return "panne" in r


if __name__ == "__main__":
    sys.exit(main())
