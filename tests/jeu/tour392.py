#!/usr/bin/env python3
"""Phase 392 (docs/dc/482-test-global-2.md) : deuxième tournée de l'image commune, Dreamcast (Flycast) contre GameCube (Dolphin).

  python3 -I tests/jeu/tour392.py gc --episode 2 --sortie DIR [--arrets CLE,CLE] [--classe 9|10|11]
  python3 -I tests/jeu/tour392.py dc --episode 2 --sortie DIR --gdi DISC.gdi [--arrets ...] [--classes]
  python3 -I tests/jeu/tour392.py planche --sortie DIR

Reprend tests/jeu/tour390.py (mêmes 23 arrêts, même méthode : le GC d'abord, sa variante, sa position et son angle recopiés
côté DC), avec en plus :
- six arrêts « vue » aux pires vues de la phase 340 (doc 520), joueur posé au point et à l'angle mesurés, des deux côtés ;
- des arrêts « classe » : HUcaseal, FOmar, RAmarl. Côté GC, la classe est écrite dans la fiche au menu (le modèle n'est chargé
  qu'à l'entrée en partie, doc 473 §4), avec TSUMIKIRI J-SWORD équipée (HUcaseal), une Heart Key et 99 Photon Drops dans le sac.
  Un Dolphin par classe. Côté DC, la fiche GC est recopiée (fiche_gc_dc, classes GC) avant chaque groupe, puis la partie relancée.
  Photo de dos, photo de face (demi-tour), vidéo de marche.
Quatre cœurs (4-7), brouillon scratch/p392. Un seul émulateur de chaque sorte à la fois. Rien n'est écrit sur un disque."""
import argparse
import json
import pathlib
import signal
import struct
import subprocess
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parents[1]
sys.path[:0] = [str(ICI), str(REPO / "tools")]
import banc_gc_dc as B  # noqa: E402
import dolphin  # noqa: E402
import fiche_gc_dc as F  # noqa: E402
import tour390 as T  # noqa: E402

P392 = REPO.parent / "scratch" / "p392"
T.P390 = P392                    # carte GC, console inventée, sonde, dossiers Dolphin et Flycast : copies de la 390 dans p392
T.COEURS = COEURS = "4-7"

# Pires vues de la phase 340 (scratch/p340/r, bilans aux distances retenues, doc 520 §2) : (étage, variante GC, point, angle)
VUES = [
    ("e2-v6-jungle-nord", 6, (0, 2), (122.3, 0.0, -537.7), 4096, "Jungle Nord, pire vue (460)"),
    ("e2-v7-jungle-est", 7, (0, 0), (661.6, 19.2, -467.6), 49152, "Jungle Est, pire vue (520)"),
    ("e2-v9-cote", 9, (0, 2), (-2007.7, 10.0, -492.3), 12288, "Côte, pire vue (650)"),
    ("e2-v3-vaisseau-a", 3, (0, 0), (-969.2, 0.0, 249.2), 20480, "Vaisseau Alpha, pire vue (1200)"),
    ("e2-v4-vaisseau-b", 4, (1, 0), (17.8, 80.0, 457.7), 40960, "Vaisseau Beta, pire vue (1300)"),
    ("e2-vb-seabed-bas", 11, (1, 0), (-230.8, 0.0, 354.2), 53248, "Fonds marins bas, pire vue (480)"),
]
# Classes GC : (numéro, nom, drapeaux de classe) ; tenue 0 de chaque (scratch/p372/tenues.py)
CLASSES = [(9, "HUcaseal", 0x32), (10, "FOmar", 0x85), (11, "RAmarl", 0x46)]
COULEUR, PROPORTIONS = (200, 120, 40), (0.5, 0.5)
LIEUX_CLASSE = [("01-temple-a", 1, 1, "Temple Alpha"), ("05-cca", 5, 5, "Centre de contrôle (CCA)")]

ARRETS = list(T.ARRETS)
ARRETS += [(cle, 2, e, e, nom, "vue", dict(variante=v, point=p, angle=a)) for cle, e, v, p, a, nom in VUES]
ARRETS += [(f"c{k}-{s}", 2, eg, ed, f"{n}, {lieu}", "classe", dict(classe=k, variante=(0, 0)))
           for k, n, _d in CLASSES for s, eg, ed, lieu in LIEUX_CLASSE]
T.ARRETS = ARRETS


def arrets(episode, choix, classe=None):
    r = [a for a in ARRETS if a[1] == episode]
    if choix:
        return [a for a in r if a[0] in choix]
    if classe:
        return [a for a in r if a[5] == "classe" and a[6]["classe"] == classe]
    return [a for a in r if a[5] != "classe"]


def options(a):
    return a[6] if len(a) > 6 else {}


# --- GC --------------------------------------------------------------------------------------------------------------------

def gc_fiche_classe(m, classe, drapeaux):
    """Fiche du personnage 1 au menu : classe, tenue 0, objets. Rend True si écrite (fiche prête), sinon False."""
    q = m.u32(F.PTR_GC)
    if not 0x80000000 <= q < 0x81800000 or m.u32(B.GC_MODE) == B.GC_HORS_LIGNE:
        return False
    a = q + F.APPARENCE
    if m.lire(a + 0x31, 1) == b"\0" or m.u32(a + 0x34) not in (0x52, drapeaux):
        return False
    z = [(a + 0x31, bytes([classe])), (a + 0x34, struct.pack(">I", drapeaux)),
         (a + 0x38, struct.pack(">8H", 0, 0, 0, 0, 0, *COULEUR)), (a + 0x48, struct.pack(">2f", *PROPORTIONS))]
    o = q + F.OBJETS
    if classe == 9:                       # TSUMIKIRI J-SWORD (003200) équipée à la place de l'arme de départ
        z.append((o + 8, bytes.fromhex("003200000000000000000000")))
    n = m.lire(q, 1)[0]
    if n == 5:                            # sac de Tali : Heart Key (030E07, code GC) et 99 Photon Drops (031000)
        t = m.lire(o + 3 * F.OBJET, 8)
        for i, d in ((5, "030e07000001000000000000"), (6, "031000000063000000000000")):
            p = o + i * F.OBJET
            z += [(p, t), (p + 8, bytes.fromhex(d)), (p + 0x14, struct.pack(">I", 0x00010000 + i)), (p + 0x18, bytes(4))]
        z.append((q, bytes([7])))
    m.ecrirev(z)
    return True


def gc_poser(c, j, point, angle, fois=6):
    """Le jeu replace le joueur au point d'arrivée juste après l'entrée : position et angle reposés plusieurs fois."""
    for _ in range(fois):
        c.mem.ecrirev([(j + B.GC["pos"], struct.pack(">3f", *point)), (j + B.GC["angle"], struct.pack(">I", angle))])
        time.sleep(1.5)


def cote_gc(a, d):
    vt = B.vtables_gc()
    res = json.loads((d / "gc.json").read_text()) if (d / "gc.json").exists() else {}
    nom = f"p392-e{a.episode}" + (f"-c{a.classe}" if a.classe else "")
    with dolphin.Console(nom, P392 / "carte-gc", dolphin.ISO, coeurs=COEURS, dossier=P392 / "dolphin") as c:
        T.log(d, cote="gc", ecran=c.ecran, quoi="lancé", classe=a.classe)
        ecrit = [0]
        if a.classe:
            _k, _n, drap = next(x for x in CLASSES if x[0] == a.classe)
            bouton = c.bouton

            def b(*x, **kw):
                if gc_fiche_classe(c.mem, a.classe, drap):
                    ecrit[0] += 1
                return bouton(*x, **kw)
            c.bouton = b
        T.gc_menus(c, a.episode, d, film=not a.classe)
        if a.classe:
            c.bouton = bouton
        fiche = c.mem.lire(c.mem.u32(F.PTR_GC), F.TAILLE)
        (d / (f"fiche-gc-c{a.classe}.bin" if a.classe else "fiche-gc.bin")).write_bytes(fiche)
        T.log(d, cote="gc", quoi="fiche", classe=fiche[F.APPARENCE + 0x31], objets=fiche[0], ecritures=ecrit[0])
        tous = arrets(a.episode, None)
        for x in arrets(a.episode, a.arrets, a.classe):
            cle, ep, eg, _ed, nom_, genre = x[:6]
            o = options(x)
            r = dict(nom=nom_, etage=eg)
            try:
                c.mem.w32(B.GC_DIFFICULTE, o.get("difficulte", 0))
                if eg:
                    r["variante"] = B.gc_aller(c, eg, o.get("variante"))
                else:
                    if cle != tous[0][0]:
                        B.gc_aller(c, 0)
                    r["variante"] = list(struct.unpack(">2I", c.mem.lire(B.GC_ETAGES + 4, 8)))
                j, pos, ang = T.gc_joueur(c)
                if o.get("point"):
                    gc_poser(c, j, o["point"], o["angle"])
                    c.bouton("L", apres=1.5)       # caméra remise derrière le joueur (sinon elle garde l'angle d'arrivée)
                    j, pos, ang = T.gc_joueur(c)
                    mons = B.gc_monstres(c, vt)
                elif o.get("position"):
                    mons = B.gc_attendre_monstres(c, vt, 90, j, o["position"])
                    j, pos, ang = T.gc_joueur(c)
                else:
                    mons = B.gc_monstres(c, vt)
                T.gc_pv(c, j)
                r |= dict(pos=[round(v, 2) for v in pos], angle=ang, difficulte=c.mem.u32(B.GC_DIFFICULTE),
                          monstres=sorted({n for _o, n in mons}), nb_monstres=len(mons))
                if genre == "classe":
                    r["classe"] = c.mem.lire(c.mem.u32(F.PTR_GC) + F.APPARENCE + 0x31, 1)[0]
                if o.get("joueur"):
                    B.gc_forcer(c, j, *o["joueur"])
                time.sleep(4)
                c.photo(d / f"gc-{cle}.png")
                if genre == "classe":
                    c.mem.w32(j + B.GC["angle"], (ang + 0x8000) & 0xFFFF)
                    time.sleep(2)
                    c.photo(d / f"gc-{cle}-face.png")
                    c.mem.w32(j + B.GC["angle"], ang)
                    time.sleep(1)
                cible = None
                if genre == "combat" and mons:
                    cible = min(mons, key=lambda m_: sum((u - v) ** 2 for u, v in
                                                         zip(struct.unpack(">3f", c.mem.lire(m_[0] + B.GC["pos"], 12)), pos)))[0]
                    r["cible"] = B.gc_fiche_objet(c, cible, dict(mons)[cible])
                r["video"] = T.gc_sequence(c, j, d, cle, "zone" if genre in ("vue", "classe") else genre, cible)
                c.photo(d / f"gc-{cle}-fin.png")
                r["monstres_fin"] = len(B.gc_monstres(c, vt))
            except dolphin.Panne as e:
                r["panne"] = str(e)
                try:
                    c.photo(d / f"gc-{cle}-panne.png")
                except dolphin.Panne:
                    pass
            res[cle] = r
            T.log(d, cote="gc", cle=cle, **{k: v for k, v in r.items() if k != "cible"})
            (d / "gc.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
            if "panne" in r and "Dolphin arrêté" in r["panne"]:
                break
    return res


# --- DC --------------------------------------------------------------------------------------------------------------------

def variante_dc(ep, ed, g, o):
    if ed and g.get("variante"):
        ca, pl = g["variante"]
        if ep == 2:
            ca = T.DC_BASE[ed] + (ca if ed in T.DC_CARTES else 0)
        return (ca, pl)
    if ed and o.get("variante") and ep == 2:
        ca, pl = o["variante"]
        return (T.DC_BASE[ed] + (ca if ed in T.DC_CARTES else 0), pl)
    if ed:
        return o.get("variante")
    return None


def cote_dc(a, d):
    import pilote
    import visite
    pilote.F = P392 / "flycast"
    pilote.BASES = {1: P392 / "console"}
    pilote.BASE = P392 / "console"
    if a.sonde:
        pilote.CFG = pilote.CFG.replace("[config]\n", "[config]\nDreamcast.RamMod32MB = yes\n")
    if a.rendu is not None:
        pilote.CFG = pilote.CFG.replace("pvr.rend = 0", f"pvr.rend = {a.rendu}")
    gc = json.loads((d / "gc.json").read_text()) if (d / "gc.json").exists() else {}
    res = json.loads((d / "dc.json").read_text()) if (d / "dc.json").exists() else {}
    if a.arrets:
        liste = arrets(a.episode, a.arrets)
    elif a.classes:
        liste = [x for k, _n, _d in CLASSES for x in arrets(a.episode, None, k)]
    else:
        liste = arrets(a.episode, None)
    with pilote.Partie(a.gdi, f"p392-e{a.episode}" + ("-classes" if a.classes else ""), a.ecran, COEURS) as p:
        p.images(30)
        res["sonde"] = T.dc_sonde(p, pilote) if a.sonde else None
        T.log(d, cote="dc", quoi="sonde", r=res["sonde"])
        sonde = bool(res["sonde"]) and res["sonde"].startswith("posée")
        res["menus"] = T.dc_menus(p, visite, a.episode, d)
        f = p.r32(F.PTR_DC)
        depart = p.lire(f, F.TAILLE)
        (d / "fiche-dc-depart.bin").write_bytes(depart)
        tables = F.table_codes()
        fiche_mise = None

        def recopier(nom, classes_gc):
            fiche, rapport = F.convertir((d / nom).read_bytes(), depart, tables, classes_gc=classes_gc)
            B.dc_ecrire(p, f, fiche)
            T.log(d, cote="dc", quoi="recopie", fiche=nom, rapport=rapport)
            return rapport

        if (d / "fiche-gc.bin").exists():
            res["recopie"] = recopier("fiche-gc.bin", False)
            fiche_mise = "fiche-gc.bin"
        for x in liste:
            cle, ep, eg, ed, nom, genre = x[:6]
            o = options(x)
            g = gc.get(cle, {})
            r = dict(nom=nom, etage=ed)
            try:
                if genre == "classe":
                    voulu = f"fiche-gc-c{o['classe']}.bin"
                    if fiche_mise != voulu:
                        if not (d / voulu).exists():
                            raise pilote.Panne(f"{voulu} absente : le côté GC de la classe n'a pas tourné")
                        r["recopie"] = recopier(voulu, True)
                        fiche_mise = voulu
                p.accelerer(True)
                var = variante_dc(ep, ed, g, o)
                try:
                    r |= T.dc_aller(p, visite, ed, var, o.get("difficulte", 0))
                except (pilote.Panne, dolphin.Panne) as e:
                    r["variante_refusee"] = [var, str(e)]
                    r |= T.dc_aller(p, visite, ed, None, o.get("difficulte", 0))
                j = p.r32(visite.JOUEUR)
                if o.get("position"):
                    B.dc_ecrire(p, j + B.DC["pos"], struct.pack("<3f", *o["position"]))
                    B.dc_attendre_monstres(p, j, 1800)
                    p.images(300)
                elif ed and (g.get("pos") or o.get("point")):
                    pt = g.get("pos") or o["point"]
                    an = g["angle"] if "angle" in g else o.get("angle", 0)
                    for _ in range(3):                 # comme au GC : le jeu peut replacer le joueur juste après l'arrivée
                        B.dc_ecrire(p, j + B.DC["pos"], struct.pack("<3f", *pt))
                        B.dc_ecrire(p, j + B.DC["angle"], struct.pack("<I", an))
                        p.images(30)
                p.images(120)
                mons = B.dc_monstres(p, j)
                pos = list(struct.unpack("<3f", p.lire(j + B.DC["pos"], 12)))
                if o.get("joueur"):
                    B.dc_forcer(p, j, *o["joueur"])
                p.accelerer(False)
                p.images(120)
                ang = p.r32(j + B.DC["angle"]) & 0xFFFF
                r |= dict(pos=[round(v, 2) for v in pos], angle=ang, difficulte=p.r32(visite.DIFF),
                          nb_monstres=len(mons), monstres=sorted({m_["vt"] for _o, m_ in mons}), ennemis=p.r32(T.DC_ENNEMIS),
                          objets=p.r32(T.DC_OBJETS), tas=p.lua(T.LUA_TAS))
                if genre == "classe":
                    fi = p.lire(p.r32(F.PTR_DC), F.TAILLE)
                    r["classe"] = fi[F.APPARENCE + 0x31]
                    r["sac"] = [F.objet(fi, i, False)["donnees"][:6].hex() for i in range(min(fi[0], F.NB_OBJETS))]
                if sonde:
                    T.dc_emit(p)
                    p.w32(T.SONDE + 0xC, 1)
                    p.images(120)
                    r["ta_arret"] = T.dc_ta(p)
                p.photo("x").replace(d / f"dc-{cle}.png")
                if genre == "classe":
                    p.w32(j + B.DC["angle"], (ang + 0x8000) & 0xFFFF)
                    p.images(60)
                    p.photo("x").replace(d / f"dc-{cle}-face.png")
                    p.w32(j + B.DC["angle"], ang)
                    p.images(30)
                cible = None
                if genre == "combat" and mons:
                    cible = min(mons, key=lambda m_: sum((u - v) ** 2 for u, v in zip(m_[1]["pos"], pos)))[0]
                    r["cible"] = B.dc_fiche_objet(p, cible)
                r["video"] = T.dc_sequence(p, j, d, cle, "zone" if genre in ("vue", "classe") else genre, cible, sonde=sonde)
                p.photo("x").replace(d / f"dc-{cle}-fin.png")
                r["tas_fin"] = p.lua(T.LUA_TAS)
            except (pilote.Panne, dolphin.Panne, F.Refus) as e:
                r["panne"] = str(e)
                if p.p.poll() is None:
                    p.photo("x").replace(d / f"dc-{cle}-panne.png")
            res[cle] = r
            T.log(d, cote="dc", cle=cle, **{k: v for k, v in r.items() if k != "cible"})
            (d / "dc.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
            if p.p.poll() is not None:
                break
    return res


# --- planche ---------------------------------------------------------------------------------------------------------------

def ff(cmd):
    subprocess.run(["taskset", "-c", COEURS, "ffmpeg", "-loglevel", "error", "-y", *cmd], check=True)


def planche(a, d):
    """Paires de photos (DC à gauche), vidéos remises au temps du jeu, côte à côte, planche contact, film de la tournée."""
    from PIL import Image, ImageDraw, ImageFont
    gc, dc = (json.loads((d / f"{c}.json").read_text()) if (d / f"{c}.json").exists() else {} for c in ("gc", "dc"))
    out = d / "paires"
    out.mkdir(exist_ok=True)
    pol = ImageFont.truetype(T.POLICE, 18)
    paires, films = [], []
    for x in ARRETS:
        cle, nom = x[0], x[4]
        for suffixe in ("", "-face", "-fin"):
            fd, fg = d / f"dc-{cle}{suffixe}.png", d / f"gc-{cle}{suffixe}.png"
            if not (fd.exists() or fg.exists()):
                continue
            im = Image.new("RGB", (1290, 520), (20, 20, 20))
            for i, (f, titre) in enumerate(((fd, "DC (Flycast)"), (fg, "GC (Dolphin)"))):
                if f.exists():
                    im.paste(Image.open(f).convert("RGB").resize((640, 480)), (i * 650, 40))
                ImageDraw.Draw(im).text((i * 650 + 8, 10), titre, fill=(255, 255, 255), font=pol)
            ImageDraw.Draw(im).text((330, 10), nom + {"": "", "-face": " (de face)", "-fin": " (fin)"}[suffixe],
                                    fill=(255, 220, 120), font=pol)
            p_ = out / f"{cle}{suffixe}.png"
            im.save(p_)
            if suffixe != "-fin":
                paires.append((p_, nom))
        for c, j in (("dc", dc), ("gc", gc)):
            v = j.get(cle, {}).get("video")
            src = d / f"{c}-{cle}.mp4"
            if v and src.exists() and v.get("mur"):
                T.recaler(src, out / f"{c}-{cle}-jeu.mp4", (v["pas"] / v["pas_par_s"]) / v["mur"])
        vd, vg = out / f"dc-{cle}-jeu.mp4", out / f"gc-{cle}-jeu.mp4"
        if vd.exists() and vg.exists():
            t = T.texte_ff(nom)
            vf = (f"[0:v]scale=640:480,drawtext=fontfile={T.POLICE}:text='DC (Flycast)':x=8:y=8:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.5[a];"
                  f"[1:v]scale=640:480,drawtext=fontfile={T.POLICE}:text='GC (Dolphin)':x=8:y=8:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.5[b];"
                  f"[a][b]hstack=inputs=2,pad=1280:520:0:40:color=0x141414,"
                  f"drawtext=fontfile={T.POLICE}:text='{t}':x=(w-text_w)/2:y=10:fontsize=22:fontcolor=0xFFDC78")
            s = out / f"cote-a-cote-{cle}.mp4"
            ff(["-i", str(vd), "-i", str(vg), "-filter_complex", vf, "-shortest", "-an", "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "23", "-pix_fmt", "yuv420p", str(s)])
            films.append(s)
    vd, vg = d / "dc-menus.mp4", d / "gc-menus.mp4"
    if vd.exists() and vg.exists():
        vf = ("[0:v]scale=640:480[a];[1:v]scale=640:480[b];[a][b]hstack=inputs=2,pad=1280:520:0:40:color=0x141414,"
              f"drawtext=fontfile={T.POLICE}:text='Démarrage et menus (temps réel de l’émulateur) — DC | GC':x=(w-text_w)/2:y=10:fontsize=22:fontcolor=0xFFDC78")
        s = out / "cote-a-cote-menus.mp4"
        ff(["-i", str(vd), "-i", str(vg), "-filter_complex", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-pix_fmt", "yuv420p", str(s)])
        films.insert(0, s)
    if paires:
        larg, haut, cols = 645, 260, 2
        lignes = -(-len(paires) // cols)
        pl = Image.new("RGB", (cols * larg + 10, lignes * haut + 50), (10, 10, 10))
        ImageDraw.Draw(pl).text((10, 12), "Phase 392 — DC (gauche) | GC (droite), même étage, même variante, même endroit",
                                fill=(255, 255, 255), font=pol)
        for i, (f, _nom) in enumerate(paires):
            pl.paste(Image.open(f).resize((640, 258)), (5 + (i % cols) * larg, 45 + (i // cols) * haut))
        pl.save(d / "planche-contact.png")
        print("planche :", d / "planche-contact.png")
    if films and a.film:
        l_ = d / "liste-films.txt"
        l_.write_text("".join(f"file '{f.resolve()}'\n" for f in films))
        ff(["-f", "concat", "-safe", "0", "-i", str(l_), "-c", "copy", str(d / "tournee-dc-gc.mp4")])
        print("film :", d / "tournee-dc-gc.mp4")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cote", choices=("gc", "dc", "planche"))
    ap.add_argument("--episode", type=int, choices=(1, 2), default=2)
    ap.add_argument("--sortie", default=str(P392 / "tour"))
    ap.add_argument("--gdi", default=str(P392 / "gdi/disc.gdi/disc.gdi"))
    ap.add_argument("--ecran", type=int, default=151, help="écran Flycast (:151 à :159)")
    ap.add_argument("--arrets", type=lambda s: s.split(","), help="clés des arrêts (défaut : tous ceux de l'épisode, hors classes)")
    ap.add_argument("--classe", type=int, choices=[k for k, _n, _d in CLASSES], help="GC : arrêts de cette classe, fiche changée au menu")
    ap.add_argument("--classes", action="store_true", help="DC : arrêts des trois classes GC")
    ap.add_argument("--rendu", type=int, help="pvr.rend de Flycast (défaut 0 ; 3 : tri par pixel)")
    ap.add_argument("--sans-sonde", dest="sonde", action="store_false")
    ap.add_argument("--film", action="store_true", help="planche : film de toute la tournée, mis bout à bout")
    a = ap.parse_args()
    if not 151 <= a.ecran <= 159:
        ap.error("écran Flycast : :151 à :159")
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))
    d = pathlib.Path(a.sortie)
    d.mkdir(parents=True, exist_ok=True)
    if a.cote == "planche":
        return planche(a, d)
    (cote_gc if a.cote == "gc" else cote_dc)(a, d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
