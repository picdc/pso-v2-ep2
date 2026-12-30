"""Phase 483 (docs/dc/629) : chaîne du Gouvernement Ep2 en ligne, compte normal, drapeaux gardés sur le serveur et sur la VMU.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/chaine483.py IMAGE.gdi NOM [--quetes 421,422,423] [--coeurs 12,13] [--sortie DIR]
      [--etapes 1,2,3,4]

Le serveur d'essai sert les JSON de quest452 (CHAIN_483 : q9000 + n après la fin de la précédente). Aucun compte n'a
DISABLE_QUEST_REQUIREMENTS. Étapes :
1. En ligne, VMU d'essai, serveur neuf. Pour chaque quête : nouvelle partie Ep2, guichet (la quête est au menu, la suivante n'y est
   pas), prise, réussite (registre 255, retour, guichet comme quete453), drapeau de fin au journal du serveur et dans la fiche
   sauvée (ext/progress483). Puis la suivante est au menu. La première rejouée efface au départ les drapeaux de la série
   (gclear 0x191..0x197) : ils quittent aussi la fiche ; 0x4B (sous 0x64) y reste ; les fins restent.
2. Reconnexion : VMU de l'étape 1, serveur de l'étape 1 (sauvegardes automatiques). À la connexion, fiche changée comme par un
   jeu hors ligne : fin de la dernière quête effacée, fin de la suivante posée. Chargement automatique en OU : la première revient,
   la seconde reste ; les deux quêtes qu'elles ouvrent sont au menu.
3. Hors ligne, VMU de l'étape 2 : les drapeaux sont dans la fiche.
4. Deux consoles, serveur neuf : A avec la VMU de l'étape 2, B neuve. Seul au guichet, A voit la deuxième quête ; avec B dans la
   partie, elle est cachée (B ne l'a pas ouverte).
5. (--etapes 5) q9073 jouée en ligne (quete453) ; fiche sauvée après la fin : 0x3E0 posé, 0x73 absent (q608 pas « faite »).
6. (--etapes 6) Chaîne Ep1 du GC (--quetes-ep1, 180,181) : compte neuf, 0x1F9 (fin de 1-3) dans la fiche à la connexion ; chaque
   quête visible, la suivante cachée, puis ouverte par la fin ajoutée (quest452.END_483), vue du serveur.
Flycast sans fenêtre, dans un espace réseau vide (pilote) ; identités inventées (base-essai). Écrit chaine483.json."""
import argparse
import contextlib
import json
import pathlib
import shutil
import sys
import time
import traceback
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import campagne as C  # noqa: E402
import enligne  # noqa: E402
import multi  # noqa: E402
import pilote  # noqa: E402
import quete453 as Q4  # noqa: E402
import quatre370 as Q  # noqa: E402
import tour416  # noqa: E402
import tours348  # noqa: E402
import visite  # noqa: E402
from echange427 import MOV2A, VERSION, objet  # noqa: E402
from ep2_enligne import creer_ep2  # noqa: E402
from pilote import Panne, Partie  # noqa: E402
from version import journal  # noqa: E402

EP1 = [180, 181, 182, 183, 184, 185, 186, 188]             # Ep1 du GC servies (q9187 ne l'est pas)
FIN_EP1 = {180: 0x1FB, 181: 0x1FD, 182: 0x1FF, 183: 0x203, 184: 0x205, 185: 0x209, 186: 0x20B, 188: 0x20F}   # quest452.END_483
END_FLAG = 0x213                                           # fin de q421 ; q421 + k : 0x213 + 2k (quest216)
TEMPORAIRES = range(0x191, 0x198)                          # posés puis effacés par q421 à q425 (doc 628 §1)
VMU = "data/flycast/MK-51193_vmu_save_A1.bin"
SERVI = Q4.SERVI


def fin(n):
    return END_FLAG + 2 * (n - 421)


def lignes(srv, motif=r"Auto-(save|load)|Setting quest flag|Clearing quest flag"):
    return [x.split(" - ")[-1] for x in journal(srv, motif)]


@contextlib.contextmanager
def serveur_garde(depuis):
    """Le serveur de la partie suivante reprend comptes et fiches sauvées (system/licenses, system/players) de « depuis »."""
    avant = Partie.serveur

    def serveur(src, d, patch=None):
        avant(src, d, patch)
        for x in ("players", "licenses"):
            for f in (depuis / "system" / x).iterdir():
                shutil.copy(f, d / "system" / x / f.name)
    Partie.serveur = staticmethod(serveur)
    try:
        yield
    finally:
        Partie.serveur = staticmethod(avant)


def preparer(p, classe, apres_connexion=None):
    """quatre370.preparer, sans sonde du TA ; apres_connexion(p) : fiche changée une fois en ligne, avant le premier salon (le jeu
    relit la carte mémoire en se connectant : un changement fait avant serait perdu)."""
    p.images(60)
    p.accelerer()
    enligne.menu_mode(p)
    p.accelerer(False)
    p.lua(f"flycast.memory.write16({VERSION}, {MOV2A})")
    f = C.fiche(p)
    C.classe(f, classe)
    C.niveau_exp(p, f, 200)
    C.classe(f, classe)
    C.niveau(f, 200, atp=3000, ata=1900, hp=1500, dfp=500)
    C.objets(f, [(objet("000100"), b"", True), objet("030000", 5)])
    C.poser_fiche(p, f)
    enligne.connexion(p, aide=True)
    if apres_connexion:
        apres_connexion(p)
    Q.piege.poser(p)
    Q.S.poser(p)


def poser_fiche(p, diff, flag, valeur):
    """Bit de la fiche sauvée (char_file_part2 + 0x44), comme un jeu hors ligne l'aurait laissé."""
    a = p.r32(enligne.FICHE2) + 0x44 + diff * 0x80 + (flag >> 3)
    b = p.lire(a, 1)[0]
    m = 0x80 >> (flag & 7)
    p.lua(f"flycast.memory.write8({a}, {(b | m) if valeur else (b & ~m & 0xFF)})")


def guichet(a, srv, n, r, ep1=False):
    """Nouvelle partie Ep2 (ep1 : Ep1) ; liste du Gouvernement au guichet (A2 du serveur). n : quête à choisir (None : liste seule)."""
    (enligne.creer_partie if ep1 else creer_ep2)(a)
    premiere = EP1[0] if ep1 else 421
    cat = Q4.quests()[premiere][1]
    x = {}
    try:
        Q4.menu(a, srv, n or premiere, cat, x)
    finally:
        r.setdefault("menus", []).append({"quete": n, "liste": sorted(x.get("liste", {}))})
        print("     menu", r["menus"][-1], flush=True)
    r["_guichet"] = x.get("guichet")
    return set(x.get("liste", {}))


def sortir_guichet(a):
    for _ in range(6):
        a.bouton("B", apres=40)


def sortir_partie(a):
    """« $exit » de newserv (partie -> salon) ; attend la sauvegarde automatique du serveur au retour."""
    import opcodes446
    avant = len(lignes(a, r"Auto-save written"))
    opcodes446.dire(a, "$exit")
    enligne.attendre(a, lambda: len(lignes(a, r"Auto-save written")) > avant, "retour au salon")
    a.images(600)


def jouer_quete(a, srv, n, r, t, fin_de=None):
    """Quête n prise et réussie comme quete453 (registre 255, retour, guichet), sans parcourir les étages."""
    x = r.setdefault("quetes", {}).setdefault(str(n), {})
    x["guichet"] = r.pop("_guichet")
    Q4.prendre(a, [a], t)
    a.w32(a.r32(Q4.REGISTRES) + 4 * 255, 1)
    enligne.aller(a, 0, 600)
    tour416.avancer(a, 8, "retour", une_sur=4)
    Q4.finir(a, srv, x)
    a.images(900)                                          # retour au salon, sauvegarde automatique du serveur
    x["fiche"] = enligne.drapeaux(a, r["diff"])
    x["fin_dans_fiche"] = (fin_de or fin)(n) in x["fiche"]
    x["temporaires_dans_fiche"] = sorted(set(TEMPORAIRES) & set(x["fiche"]))
    x["serveur"] = lignes(srv)[-6:]
    print("     quête", n, {k: v for k, v in x.items() if k != "fiche"}, flush=True)
    return x


def etape1(o, r, t):
    e = r["etape1"] = {}
    qs = o.quetes
    with Partie(o.gdi, o.nom + "-1a", None, o.c[0], serveur=True, console=1) as a:
        try:
            preparer(a, "RAcaseal")
            for i, n in enumerate(qs):
                vus = guichet(a, a, n, e)
                e.setdefault("visibles", {})[str(n)] = SERVI + n in vus
                e.setdefault("suivante_cachee", {})[str(n)] = SERVI + n + 1 not in vus
                r["diff"] = e["diff"] = a.r32(visite.DIFF)
                jouer_quete(a, a, n, e, t)
            # Rejouée : la première quête efface au départ ses drapeaux de série (gclear 0x191..0x197, et 0x4B sous 0x64).
            vus = guichet(a, a, qs[0], e)
            e["apres"] = SERVI + qs[-1] + 1 in vus
            x = jouer_quete(a, a, qs[0], {"diff": r["diff"], "_guichet": e.pop("_guichet")}, t)
            e["rejouee"] = {k: v for k, v in x.items() if k in ("fiche", "drapeaux_fin", "temporaires_dans_fiche")}
            a.images(600)
            e["fiche_fin"] = enligne.drapeaux(a, r["diff"])
            e["serveur"] = lignes(a)
        finally:
            r["dossiers"]["1"] = str(a.d)
    e["ok"] = (all(e["visibles"].values()) and all(e["suivante_cachee"].values()) and e["apres"]
               and all(x["fin_dans_fiche"] for x in e["quetes"].values())
               and bool(set(TEMPORAIRES) & set(e["quetes"][str(qs[-1])]["fiche"]))          # posés par la série, gardés
               and not set(TEMPORAIRES) & set(e["fiche_fin"]) and 0x4B in e["fiche_fin"]   # effacés à la reprise ; 0x4B gardé
               and all(fin(n) in e["fiche_fin"] for n in qs))


def etape2(o, r, t):
    e = r["etape2"] = {}
    qs, d1 = o.quetes, pathlib.Path(r["dossiers"]["1"])
    efface, pose = fin(qs[-1]), fin(qs[-1] + 1)

    def hors_ligne(p):
        e["fiche_avant"] = enligne.drapeaux(p, r["diff"])
        poser_fiche(p, r["diff"], efface, False)
        poser_fiche(p, r["diff"], pose, True)
        e["fiche_changee"] = enligne.drapeaux(p, r["diff"])

    with serveur_garde(d1 / "serveur"), Partie(o.gdi, o.nom + "-2a", None, o.c[0], serveur=True, console=1, vmu=d1 / VMU) as a:
        try:
            preparer(a, "RAcaseal", hors_ligne)
            enligne.attendre(a, lambda: enligne.moi(a), "salon", avant=lambda: a.bouton("A"))   # chargement au premier salon
            enligne.attendre(a, lambda: any("Auto-load" in x for x in lignes(a)), "chargement automatique", 60)
            e["chargement"] = [x for x in lignes(a) if "Auto-load" in x]
            a.images(300)
            e["fiche_salon"] = enligne.drapeaux(a, r["diff"])
            vus = guichet(a, a, None, e)
            e["ouvertes"] = {str(SERVI + qs[-1] + 1): SERVI + qs[-1] + 1 in vus, str(SERVI + qs[-1] + 2): SERVI + qs[-1] + 2 in vus}
            sortir_guichet(a)
            a.images(600)
            e["fiche_fin"] = enligne.drapeaux(a, r["diff"])
        finally:
            r["dossiers"]["2"] = str(a.d)
    e["ok"] = (efface not in e["fiche_changee"] and pose in e["fiche_changee"]
               and any("1 quest flags added" in x for x in e["chargement"])
               and efface in e["fiche_salon"] and pose in e["fiche_salon"] and all(e["ouvertes"].values())
               and all(fin(n) in e["fiche_fin"] for n in qs) and pose in e["fiche_fin"])


def etape3(o, r):
    e = r["etape3"] = {}
    d2 = pathlib.Path(r["dossiers"]["2"])
    with Partie(o.gdi, o.nom + "-3hl", None, o.c[0], vmu=d2 / VMU) as p:
        p.images(60)
        p.accelerer()
        visite.demarrer(p)
        e["fiche"] = enligne.drapeaux(p, r["diff"])
        p.photo("hors-ligne")
    want = [fin(n) for n in o.quetes] + [fin(o.quetes[-1] + 1)]
    e["attendus"] = want
    e["ok"] = all(f in e["fiche"] for f in want) and not set(TEMPORAIRES) & set(e["fiche"])


def etape4(o, r, t):
    e = r["etape4"] = {}
    d2 = pathlib.Path(r["dossiers"]["2"])
    with contextlib.ExitStack() as pile:
        a = pile.enter_context(Partie(o.gdi, o.nom + "-4a", None, o.c[0], serveur=True, console=1, vmu=d2 / VMU))
        b = pile.enter_context(Partie(o.gdi, o.nom + "-4b", None, o.c[1 % len(o.c)], chez=a, console=2))
        try:
            preparer(a, "RAcaseal")
            preparer(b, "FOnewm")
            a.images(300)
            seul = guichet(a, a, None, e)
            e["seul"] = SERVI + o.quetes[1] in seul
            sortir_guichet(a)
            multi.rejoindre(b)                             # B rejoint la même partie
            a.images(300)
            tours348.au_guichet(a, b)
            cat = Q4.quests()[421][1]
            x = {}
            Q4.menu(a, a, 421, cat, x)
            deux = set(x.get("liste", {}))
            e["menus"].append({"quete": "à deux", "liste": sorted(deux)})
            e["a_deux"] = SERVI + o.quetes[1] in deux
            e["premiere_a_deux"] = SERVI + o.quetes[0] in deux
            sortir_guichet(a)
            e["serveur"] = lignes(a)
        finally:
            r["dossiers"]["4"] = str(a.d)
    e["ok"] = e["seul"] and not e["a_deux"] and e["premiere_a_deux"]


Q608, Q073_NEUF = 0x73, 0x3E0                              # fin de q608 (guichet hors ligne du DC) ; q073 renuméroté (quest216.FLAG_REMAP)


def etape6(o, r, t):
    """Chaîne Ep1 du GC (décision de l'utilisateur : fin ajoutée aux scripts). Compte neuf ; à la connexion, la fiche reçoit 0x1F9
    (fin de 1-3, native DC). q9180 visible, q9181 cachée ; q9180 réussie : fin 0x1FB posée, q9181 visible ; et ainsi de suite."""
    e = r["etape6"] = {}
    qs = o.quetes_ep1
    debut = 0x1F9
    with Partie(o.gdi, o.nom + "-6a", None, o.c[0], serveur=True, console=1) as a:
        try:
            preparer(a, "RAcaseal", lambda p: poser_fiche(p, 1, debut, True))     # creer_partie : Hard
            r["diff"] = 1
            for n in qs:
                vus = guichet(a, a, n, e, ep1=True)
                e.setdefault("visibles", {})[str(n)] = SERVI + n in vus
                k = EP1.index(n)
                suivante = EP1[k + 1] if k + 1 < len(EP1) else None
                e.setdefault("suivante_cachee", {})[str(n)] = suivante is None or SERVI + suivante not in vus
                e["diff"] = a.r32(visite.DIFF)
                jouer_quete(a, a, n, e, t, fin_de=FIN_EP1.get)
                sortir_partie(a)                             # Ep1 : la quête finit en ville, pas au salon
            k = EP1.index(qs[-1])
            vus = guichet(a, a, None, e, ep1=True)
            e.pop("_guichet", None)
            e["apres"] = k + 1 >= len(EP1) or SERVI + EP1[k + 1] in vus
            e["fiche_fin"] = enligne.drapeaux(a, r["diff"])
            e["serveur"] = lignes(a)
        finally:
            r["dossiers"]["6"] = str(a.d)
    e["ok"] = (e["diff"] == 1 and all(e["visibles"].values()) and all(e["suivante_cachee"].values()) and e["apres"]
               and all(x["fin_dans_fiche"] for x in e["quetes"].values())
               and all(FIN_EP1[n] in e["fiche_fin"] for n in qs)
               and all(any(f"Setting quest flag Hard:{FIN_EP1[n]:04X}" in s for s in e["serveur"]) for n in qs))


def etape5(o, r):
    """q9073 jouée en ligne jusqu'au bout (quete453, compte sans conditions : la quête ne demande qu'un joueur). Fiche sauvée en
    mémoire après la fin : 0x3E0 posé, 0x73 absent (q608 pas faite au guichet hors ligne du DC). L'écriture de la fiche sur la
    carte et sa lecture hors ligne sont celles des étapes 1 à 3."""
    import os
    import subprocess
    e = r["etape5"] = {}
    nom = o.nom + "-5"
    cmd = [sys.executable, "-I", str(ICI / "chaine483.py"), "--banc-q073", o.gdi, nom, "--quete", "73", "--coeurs", o.c[0],
           "--sortie", str(o.sortie_dir / "q073")]
    e["banc"] = subprocess.run(cmd, env=os.environ, capture_output=True, text=True).stdout.splitlines()[-3:]
    res = json.loads((o.sortie_dir / "q073" / "q73-1.json").read_text())
    e["drapeaux_fin"] = res.get("drapeaux_fin")
    e["fiche"] = res.get("fiche_483", [])
    e["neuf"], e["q608"] = Q073_NEUF in e["fiche"], Q608 in e["fiche"]
    e["ok"] = res.get("ok") and e["neuf"] and not e["q608"]


def banc_q073(argv):
    """quete453 tel quel ; après la fin, la fiche sauvée en mémoire (char_file_part2 + 0x44), celle qu'écrira la carte mémoire.
    Une quête de l'épisode 1 finit en ville, sans retour au salon : la carte n'est pas écrite avant que la console s'éteigne."""
    finir0 = Q4.finir

    def finir(a, srv, r):
        finir0(a, srv, r)
        a.images(300)
        r["fiche_483"] = enligne.drapeaux(a, a.r32(visite.DIFF))
    Q4.finir = finir
    sys.argv = [str(ICI / "quete453.py"), *argv]
    return Q4.main()


def fautes_strictes(nom, debut):
    """{partie: [faute]} des parties de cet essai (Flycast strict, phase 484 : pilote.FAUTE dans flycast.log)."""
    out = {}
    for d in sorted((pilote.F / "parties").glob(nom + "-*")):
        f = d / "flycast.log"
        if f.exists() and f.stat().st_mtime >= debut:
            x = [m[0][:400] for m in pilote.FAUTE.finditer(f.read_text(errors="replace"))]
            if x:
                out[d.name] = x[:5]
    return out


def main():
    if sys.argv[1:2] == ["--banc-q073"]:
        return banc_q073(sys.argv[2:])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gdi")
    ap.add_argument("nom")
    ap.add_argument("--quetes", type=lambda x: [int(y) for y in x.split(",")], default=[421, 422, 423])
    ap.add_argument("--coeurs", default="12,13")
    ap.add_argument("--quetes-ep1", type=lambda x: [int(y) for y in x.split(",")], default=[180, 181])
    ap.add_argument("--etapes", type=lambda x: [int(y) for y in x.split(",")], default=[1, 2, 3, 4])
    ap.add_argument("--sortie", type=pathlib.Path)
    ap.add_argument("--reprendre", type=pathlib.Path, help="chaine483.json d'un essai précédent (dossiers et difficulté)")
    o = ap.parse_args()
    o.c = o.coeurs.split(",")
    r = json.loads(o.reprendre.read_text()) if o.reprendre else {}
    r.setdefault("dossiers", {})
    r["quetes"] = o.quetes
    sortie = o.sortie_dir = (o.sortie or pathlib.Path(".")).resolve()
    debut = time.time()
    with ThreadPoolExecutor(2) as t:
        for k in o.etapes:
            try:
                {1: lambda: etape1(o, r, t), 2: lambda: etape2(o, r, t), 3: lambda: etape3(o, r), 4: lambda: etape4(o, r, t),
                 5: lambda: etape5(o, r), 6: lambda: etape6(o, r, t)}[k]()
            except Exception as x:  # noqa: BLE001
                r.setdefault(f"etape{k}", {})["panne"] = repr(x)
                print("PANNE", k, repr(x), traceback.format_exc()[-900:], flush=True)
            print(f"étape {k} :", "RÉUSSI" if r.get(f"etape{k}", {}).get("ok") else "RATÉ", flush=True)
            sortie.mkdir(parents=True, exist_ok=True)
            (sortie / "chaine483.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
            if not r.get(f"etape{k}", {}).get("ok"):
                break
    r["fautes"] = fautes_strictes(o.nom, debut)
    print("fautes du Flycast strict :", r["fautes"] or "aucune", flush=True)
    (sortie / "chaine483.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    ok = all(r.get(f"etape{k}", {}).get("ok") for k in o.etapes) and not r["fautes"]
    print("RÉUSSI" if ok else "RATÉ", "chaîne", o.quetes, "étapes", o.etapes)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
