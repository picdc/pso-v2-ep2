#!/usr/bin/env python3
"""Phase 390 (docs/dc/480-test-global-dc-gc.md) : tournée de l'image commune, Dreamcast (Flycast) contre GameCube (Dolphin).

  python3 -I tests/jeu/tour390.py gc --episode 2 --sortie DIR [--arrets CLE,CLE]      Dolphin, écran :141-:149
  python3 -I tests/jeu/tour390.py dc --episode 2 --sortie DIR --gdi DISC.gdi [--arrets ...]   Flycast, écran :151-:159
  python3 -I tests/jeu/tour390.py planche --sortie DIR                                  paires, planche contact, vidéos côte à côte

Même personnage (Tali, fiche de la carte GC recopiée côté DC), mêmes étages, mêmes variantes. Le GC passe le premier : il
note, à chaque arrêt, la variante tirée, la position et l'angle du joueur à l'arrivée ; le DC charge la même variante et pose
son joueur au même endroit. À chaque arrêt : une photo, des relevés, une courte vidéo (ffmpeg x11grab sur l'écran Xvfb de
l'émulateur) : 6 s sans bouger, puis le joueur marche, ou attaque le monstre le plus proche (arrêts « combat »).
Durées comptées en pas du jeu (GC PAL : 25 par seconde ; DC : 30) ; la vidéo est remise au temps du jeu par « planche ».
DC : la sonde de la phase 316 (scratch/p390/sonde) donne le volume rangé du TA ; tas et cadence comme la phase 355.
Un seul émulateur à la fois. Rien n'est écrit sur un disque ; aucune donnée de jeu n'est versionnée."""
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
import fiche_gc_dc  # noqa: E402

P390 = REPO.parent / "scratch" / "p390"
COEURS = "0-3"
PAS_GC, PAS_DC = 25, 30                     # pas du jeu par seconde : GC PAL 50 Hz, DC 60 Hz (doc 380 §2)
REPOS, MARCHE, TOTAL = 6, 8, 16             # secondes de jeu : immobile, puis marche ou attaque, jusqu'à TOTAL

# (clé, épisode, étage GC, étage DC, nom, genre[, options])
ARRETS = [
    ("e2-00-labo", 2, 0, 0, "Labo (ville de l'épisode 2)", "ville"),
    ("e2-01-temple-a", 2, 1, 1, "Temple Alpha", "zone"),
    ("e2-02-temple-b", 2, 2, 2, "Temple Beta", "zone"),
    ("e2-03-vaisseau-a", 2, 3, 3, "Vaisseau Alpha", "zone"),
    ("e2-04-vaisseau-b", 2, 4, 4, "Vaisseau Beta", "zone"),
    ("e2-05-cca", 2, 5, 5, "Centre de contrôle (CCA)", "zone"),
    ("e2-06-jungle-nord", 2, 6, 6, "Jungle Nord", "zone"),
    ("e2-07-jungle-est", 2, 7, 7, "Jungle Est", "zone"),
    ("e2-08-montagne", 2, 8, 8, "Montagne", "combat"),
    ("e2-09-cote", 2, 9, 9, "Côte", "zone"),
    ("e2-0a-seabed-haut", 2, 10, 10, "Fonds marins haut", "zone"),
    ("e2-0b-seabed-bas", 2, 11, 11, "Fonds marins bas", "zone"),
    ("e2-0c-gal-gryphon", 2, 12, 12, "Arène du Gal Gryphon", "boss"),
    ("e2-0d-olga-flow", 2, 13, 13, "Arène d'Olga Flow", "boss"),
    ("e2-0e-barba-ray", 2, 14, 14, "Arène de Barba Ray", "boss"),
    ("e2-0f-gol-dragon", 2, 15, 16, "Arène du Gol Dragon", "boss"),
    ("e2-08u-montagne-ultimate", 2, 8, 8, "Montagne, Ultimate", "combat", dict(difficulte=3, joueur=(1500, 2000))),
    ("e1-00-ville", 1, 0, 0, "Pioneer 2 (épisode 1)", "ville"),
    ("e1-01-foret1", 1, 1, 1, "Forêt 1 (vague de Booma)", "combat", dict(variante=(0, 2), position=(530, 14, -336))),
    ("e1-03-caves1", 1, 3, 3, "Caves 1", "zone"),
    ("e1-06-mines1", 1, 6, 6, "Mines 1", "zone"),
    ("e1-08-ruines1", 1, 8, 8, "Ruines 1", "zone"),
    ("e1-0b-dragon", 1, 11, 11, "Arène du Dragon", "boss"),
]
# Étage DC de l'épisode 2 -> première variante de carte de la zone 0x12 (tools/dc/zone190.py MAPS ; docs 313, 319, 364)
DC_BASE = {1: 9, 2: 11, 3: 13, 4: 15, 5: 3, 6: 2, 7: 4, 8: 0, 9: 5, 10: 19, 11: 21, 12: 6, 13: 18, 14: 7, 16: 8}
DC_CARTES = {1: 2, 2: 2, 3: 2, 4: 2, 8: 2, 10: 2, 11: 2}           # étages à deux cartes ; les autres : une seule

# DC : AreaDispatch, compteur d'images, tas (phase 355, scratch/p355/cad.py), sonde du TA (phase 316)
DC_ENNEMIS, DC_OBJETS, DC_VBL = 0x8C478378, 0x8C47837C, 0x8C58C960
SONDE = 0x8DF80000
TA = 0x10F700
LUA_TAS = """local m = flycast.memory
local function r(x) return m.read32(x) & 0xFFFFFFFF end
local a, n, fin = 0x8C5DDC20, 0, 0x8CF80000
while a < fin do
  local u = r(a + 4)
  if u == 0 or u * 32 > fin - a then return string.format("ROMPU %x %d", a, n) end
  a = a + u * 32; n = n + 1
end
local b, k, t, g = r(0x8C57820C), 0, 0, 0
while b ~= 0x8C57820C do
  if b < 0x8C5DDC20 or b >= fin or k > 3000 then return string.format("LISTE ROMPUE %x", b) end
  local z = r(b + 4) * 32; t = t + z; if z > g then g = z end; b = r(b); k = k + 1
end
return string.format("%d %d %d %d", n, k, t, g)"""
# Garde-fou 308 : la sonde détourne la liste opaque ; ces mots d'origine sont remis pendant la mesure (doc 436 §2.1).
EMIT = {0x8C3CEFA0: 0x8C39A068, 0x8C3CEFB0: 0x8C39A252, 0x8C3CF070: 0x8C39A252, 0x8C3CF068: 0x8C39A2C0, 0x8C3CF06C: 0x8C39A522}


def log(d, **k):
    with open(d / "journal.jsonl", "a") as f:
        f.write(json.dumps(k, ensure_ascii=False) + "\n")
    print(json.dumps(k, ensure_ascii=False)[:300], flush=True)


def arrets(episode, choix):
    r = [a for a in ARRETS if a[1] == episode]
    return [a for a in r if a[0] in choix] if choix else r


class Film:
    """ffmpeg x11grab d'un écran Xvfb (zone 640x480 en x, y), arrêté par « q »."""

    def __init__(self, cmd_avant, ecran, chemin, x=0, y=0):
        self.chemin = pathlib.Path(chemin)
        self.p = subprocess.Popen([*cmd_avant, "taskset", "-c", COEURS, "ffmpeg", "-loglevel", "error", "-y", "-f", "x11grab",
                                   "-draw_mouse", "0", "-framerate", "25", "-video_size", "640x480", "-i", f"{ecran}.0+{x},{y}", "-t", "600",
                                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", str(self.chemin)],
                                  stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.t0 = time.time()

    def fin(self):
        try:
            self.p.stdin.write(b"q")
            self.p.stdin.close()
            self.p.wait(20)
        except (OSError, subprocess.TimeoutExpired):
            self.p.kill()
            self.p.wait()
        return round(time.time() - self.t0, 2)


# --- GC --------------------------------------------------------------------------------------------------------------------

def gc_menus(c, episode, d, film=True):
    """Titre -> solo -> 1er personnage -> épisode -> ville, une photo par écran (reprise de banc_gc_dc.gc_ville)."""
    m = c.mem
    f = Film(c.entrer([]), c.ecran, d / "gc-menus.mp4", 0, 24) if film else None
    try:
        fin = time.time() + 240
        while m.u32(B.GC_MODE) != B.GC_TITRE:
            c.verifier()
            if time.time() > fin:
                raise dolphin.Panne("GC : écran titre non atteint")
            if m.u32(B.GC_MODE) == B.GC_DEMO:
                c.bouton("START", apres=1)
            time.sleep(1)
        time.sleep(10)
        c.photo(d / "gc-m1-titre.png")
        c.bouton("START", apres=3)
        c.photo(d / "gc-m2-menu.png")
        c.bouton("D_DOWN", apres=1)
        c.bouton("A", apres=4)
        c.photo(d / "gc-m3-mode.png")
        c.bouton("A", apres=4)
        c.photo(d / "gc-m4-personnage.png")
        c.bouton("A", apres=2)
        c.photo(d / "gc-m5-confirmer.png")
        c.bouton("A", apres=4)
        if episode == 2:
            c.bouton("D_DOWN", apres=1)
        c.photo(d / "gc-m6-episode.png")
        c.bouton("A", apres=4)
        B.gc_attendre(c, lambda: m.u32(B.GC_MODE) == B.GC_HORS_LIGNE and m.u32(B.GC_JOUEURS), "partie hors ligne", 90)
        for _ in range(30):
            c.bouton("A", apres=0.6)
        time.sleep(3)
        c.photo(d / "gc-m7-ville.png")
    finally:
        if f:
            f.fin()


def gc_pas(c):
    return c.mem.u32(B.GC_TRAMES)


def gc_joueur(c):
    j = c.mem.u32(B.GC_JOUEURS)
    pos = list(struct.unpack(">3f", c.mem.lire(j + B.GC["pos"], 12)))
    return j, pos, c.mem.u32(j + B.GC["angle"]) & 0xFFFF


def gc_pv(c, j, pv=999):
    c.mem.ecrirev([(j + B.GC["pvmax"], struct.pack(">H", pv)), (j + B.GC["pv"], struct.pack(">H", pv))])


def gc_sequence(c, j, d, cle, genre, cible=None, ecart=30.0):
    """Vidéo d'un arrêt, en pas du jeu : REPOS s immobile, puis MARCHE s de marche (ou attaque de la cible), jusqu'à TOTAL."""
    m = c.mem
    t0 = gc_pas(c)
    f = Film(c.entrer([]), c.ecran, d / f"gc-{cle}.mp4", 0, 24)
    etat, coups = "repos", 0
    try:
        while True:
            k = (gc_pas(c) - t0) / PAS_GC
            if k >= TOTAL:
                break
            if etat == "repos" and k >= REPOS:
                etat = "action"
                if genre != "combat":
                    c._ecrire("SET MAIN 0.5 0.0")
            if etat == "action" and genre != "combat" and k >= REPOS + MARCHE:
                c._ecrire("SET MAIN 0.5 0.5")
                etat = "fin"
            if etat == "action" and genre == "combat" and cible:
                x, y, z = struct.unpack(">3f", m.lire(cible + B.GC["pos"], 12))
                m.ecrirev([(j + B.GC["pos"], struct.pack(">3f", x + ecart, y + 1, z)),
                           (j + B.GC["salle_joueur"], m.lire(cible + B.GC["salle"], 2)),
                           (j + B.GC["angle"], struct.pack(">I", B.ANGLE_VERS_CIBLE))])
                c.bouton(B.BOUTON_ATTAQUE, tenu=0.1, apres=0.1)
                coups += 1
            gc_pv(c, j)
            time.sleep(0.4)
    finally:
        c._ecrire("SET MAIN 0.5 0.5")
        mur = f.fin()
    return dict(mur=mur, pas=gc_pas(c) - t0, pas_par_s=PAS_GC, coups_x=coups)


def cote_gc(a, d):
    vt = B.vtables_gc()
    res = json.loads((d / "gc.json").read_text()) if (d / "gc.json").exists() else {}
    with dolphin.Console(f"p390-e{a.episode}", P390 / "carte-gc", dolphin.ISO, coeurs=COEURS, dossier=P390 / "dolphin") as c:
        log(d, cote="gc", ecran=c.ecran, quoi="lancé")
        gc_menus(c, a.episode, d)
        fiche = c.mem.lire(c.mem.u32(fiche_gc_dc.PTR_GC), fiche_gc_dc.TAILLE)
        (d / "fiche-gc.bin").write_bytes(fiche)
        for cle, ep, eg, _ed, nom, genre, *opt in arrets(a.episode, a.arrets):
            o = opt[0] if opt else {}
            r = dict(nom=nom, etage=eg)
            try:
                c.mem.w32(B.GC_DIFFICULTE, o.get("difficulte", 0))
                if eg:
                    r["variante"] = B.gc_aller(c, eg, o.get("variante"))
                else:
                    if cle != arrets(a.episode, None)[0][0]:
                        B.gc_aller(c, 0)
                    r["variante"] = list(struct.unpack(">2I", c.mem.lire(B.GC_ETAGES + 4, 8)))
                j, pos, ang = gc_joueur(c)
                if o.get("position"):
                    mons = B.gc_attendre_monstres(c, vt, 90, j, o["position"])
                    j, pos, ang = gc_joueur(c)
                else:
                    mons = B.gc_monstres(c, vt)
                gc_pv(c, j)
                r |= dict(pos=[round(v, 2) for v in pos], angle=ang, difficulte=c.mem.u32(B.GC_DIFFICULTE),
                          monstres=sorted({n for _o, n in mons}), nb_monstres=len(mons))
                if o.get("joueur"):
                    B.gc_forcer(c, j, *o["joueur"])
                time.sleep(4)
                c.photo(d / f"gc-{cle}.png")
                cible = None
                if genre == "combat" and mons:
                    cible = min(mons, key=lambda x: sum((u - v) ** 2 for u, v in
                                                        zip(struct.unpack(">3f", c.mem.lire(x[0] + B.GC["pos"], 12)), pos)))[0]
                    r["cible"] = B.gc_fiche_objet(c, cible, dict(mons)[cible])
                r["video"] = gc_sequence(c, j, d, cle, genre, cible)
                c.photo(d / f"gc-{cle}-fin.png")
                r["monstres_fin"] = len(B.gc_monstres(c, vt))
            except dolphin.Panne as e:
                r["panne"] = str(e)
                try:
                    c.photo(d / f"gc-{cle}-panne.png")
                except dolphin.Panne:
                    pass
            res[cle] = r
            log(d, cote="gc", cle=cle, **{k: v for k, v in r.items() if k != "cible"})
            (d / "gc.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
            if "panne" in r and "Dolphin arrêté" in r["panne"]:
                break
    return res


# --- DC --------------------------------------------------------------------------------------------------------------------

def dc_sonde(p, pilote):
    """Sonde du TA (phase 316) posée en RAM haute (32 Mo) ; rend un texte, ou None si absente."""
    sb, sy = P390 / "sonde/sonde.bin", P390 / "sonde/sonde.sym"
    if not sb.exists():
        return None
    code = sb.read_bytes()
    code += bytes(-len(code) % 4)
    sym = {l.split()[1]: int(l.split()[0], 16) for l in sy.read_text().splitlines()}
    mots = "{" + ",".join("{%d,%d}" % (0x8DF00000 + i, struct.unpack_from("<I", code, i)[0]) for i in range(0, len(code), 4)) + "}"
    try:
        return p.lua(f'''local m=flycast.memory; local A={mots}; local pose=false
          return function(k)
            if not pose and m.read32(0x8C38D590)==0x8C3C57C0 then
              local d=0; for a=0,252,4 do if m.read32(0x8D000000+a)~=m.read32(0x8C000000+a) then d=d+1 end end
              if d==0 then error('pas de 32 Mo') end
              for a=0x8DF80000,0x8DF80400,4 do m.write32(a,0) end
              for _,x in ipairs(A) do m.write32(x[1],x[2]) end
              m.write32({SONDE},0x53333136); m.write32({SONDE + 4},1)
              m.write32(0x8C38D590,{sym["_s316_km_render"]}); pose=k end
            if pose and k>pose+60 then return true,'posée image '..pose end
            if k > 3000 then error('mot 8C38D590 jamais vu') end
            return false end''', 900)
    except pilote.Panne as e:
        return f"refus : {e}"


def dc_ta(p):
    """Pic du volume rangé à l'écran depuis la remise à zéro (octets), et images comptées."""
    w = struct.unpack("<176I", p.lire(SONDE, 0x2C0))
    return dict(max_envoye=w[0x260 // 4], max_range_ecran=w[0x268 // 4], images=w[0x26C // 4],
                ta=round(w[0x268 // 4] / TA, 3))


def dc_emit(p):
    for w_, o_ in EMIT.items():
        if p.r32(w_) != o_:
            p.w32(w_, o_)


def dc_aller(p, visite, etage, variante, diff):
    """Partie relancée à l'étage (offline_start_area) ; variante (carte, placements) imposée si donnée."""
    if variante is None:
        p.lua(f"""local fm=flycast.memory
          fm.write32({visite.DIFF},{diff}); fm.write32({visite.DIFF2},{diff}); fm.write32({visite.DEPART},{etage})
          fm.write32({visite.TRAMES},0); fm.write32({visite.MODE + 4},{visite.HORS_LIGNE}); fm.write32({visite.MODE + 16},1)
          return function(k) return k>5 and fm.read32({visite.DEPART})==0xFFFFFFFF or k>1200 end""", 60)
        visite.avance(p, etage)
        return dict(variante_lue=[p.r32(B.DC_VARIANTES + 8 * etage), p.r32(B.DC_VARIANTES + 8 * etage + 4)])
    return B.dc_aller(p, visite, etage, variante, diff)


def dc_menus(p, visite, episode, d):
    """Titre -> hors ligne -> épisode -> ville ; une photo par écran de menu (reprise de banc_gc_dc.dc_menu)."""
    f = Film([], p.ecran, d / "dc-menus.mp4")
    vus = set()
    try:
        visite.titre(p)
        p.photo("m").replace(d / "dc-m1-titre-menu.png")
        choisi = False
        for _ in range(80):
            p.images(60)
            mode, e = p.r32(visite.MODE), p.r32(visite.ECRAN_MENU)
            if mode == visite.EN_LIGNE:
                raise dolphin.Panne("DC : mode en ligne demandé")
            if mode == visite.HORS_LIGNE:
                break
            if e not in vus:
                vus.add(e)
                p.photo("m").replace(d / f"dc-m-ecran{e:02}.png")
            if e == 4:
                p.bouton("DOWN", apres=20)
            if e == 24 and not choisi:
                p.images(60)
                if episode == 2:
                    p.bouton("DOWN", apres=30)
                p.photo("m").replace(d / "dc-m6-episode.png")
                choisi = True
            if p.r32(visite.ECRAN_MENU) == e:
                p.bouton("A")
        visite.avance(p, 0)
        p.images(240)
        p.photo("m").replace(d / "dc-m7-ville.png")
    finally:
        f.fin()
    return sorted(vus)


def dc_sequence(p, j, d, cle, genre, cible=None, ecart=30.0, sonde=False):
    """Comme gc_sequence, à vitesse normale (avance rapide coupée), une fonction Lua à chaque image."""
    if sonde:
        dc_emit(p)
        p.w32(SONDE + 0xC, 1)
    f = Film([], p.ecran, d / f"dc-{cle}.mp4")
    t = {"r": REPOS * PAS_DC, "m": (REPOS + MARCHE) * PAS_DC, "f": TOTAL * PAS_DC}
    attaque = genre == "combat" and cible
    try:
        r = p.lua(f"""local m=flycast.memory; {B.LUA_FLOTTANT}
          local t0=m.read32(0x8C428D44); local v0=m.read32({DC_VBL}); local der=-100; local n=0
          return function(_)
            local k = m.read32(0x8C428D44) - t0
            m.write16({j + B.DC['pvmax']}, 999); m.write16({j + B.DC['pv']}, 999)
            if {str(attaque).lower()} and k >= {t['r']} and k < {t['f']} then
              if k - der >= 12 then
                der = k; n = n + 1
                w32f({j + B.DC['pos']}, f32({(cible or 0) + B.DC['pos']}) + {ecart}); w32f({j + B.DC['pos'] + 4}, f32({(cible or 0) + B.DC['pos'] + 4}) + 1)
                m.write32({j + B.DC['pos'] + 8}, m.read32({(cible or 0) + B.DC['pos'] + 8}))
                m.write16({j + B.DC['salle_joueur']}, m.read16({(cible or 0) + B.DC['salle']}))
                m.write32({j + B.DC['angle']}, {B.ANGLE_VERS_CIBLE})
                flycast.input.pressButtons(1, 1024)
              elseif k - der == 3 then flycast.input.releaseButtons(1, 1024) end
            end
            if not {str(attaque).lower()} and k >= {t['r']} and k < {t['m']} then flycast.input.setAxis(1, 2, -32000) end
            if not {str(attaque).lower()} and k >= {t['m']} then flycast.input.setAxis(1, 2, 0) end
            if k >= {t['f']} then flycast.input.releaseButtons(1, 1024); flycast.input.setAxis(1, 2, 0); return true, k .. ' ' .. (m.read32({DC_VBL}) - v0) .. ' ' .. n end
            return false
          end""", TOTAL * 8 + 60)
    finally:
        mur = f.fin()
    k, vbl, n = (int(x) for x in r.split())
    out = dict(mur=mur, pas=k, pas_par_s=PAS_DC, compteur_8C58C960=vbl, coups_x=n)
    if sonde:
        out["ta"] = dc_ta(p)
    return out


def cote_dc(a, d):
    import pilote
    import visite
    pilote.F = P390 / "flycast"
    pilote.BASES = {1: P390 / "console"}
    pilote.BASE = P390 / "console"
    if a.sonde:
        pilote.CFG = pilote.CFG.replace("[config]\n", "[config]\nDreamcast.RamMod32MB = yes\n")
    if a.rendu is not None:                  # doc 467 : pvr.rend = 3 (tri par pixel) pour le sol de l'arène du Gol Dragon
        pilote.CFG = pilote.CFG.replace("pvr.rend = 0", f"pvr.rend = {a.rendu}")
    gc = json.loads((d / "gc.json").read_text()) if (d / "gc.json").exists() else {}
    res = json.loads((d / "dc.json").read_text()) if (d / "dc.json").exists() else {}      # arrêts déjà faits gardés
    with pilote.Partie(a.gdi, f"p390-e{a.episode}", a.ecran, COEURS) as p:
        p.images(30)
        res["sonde"] = dc_sonde(p, pilote) if a.sonde else None
        log(d, cote="dc", quoi="sonde", r=res["sonde"])
        sonde = bool(res["sonde"]) and res["sonde"].startswith("posée")
        res["menus"] = dc_menus(p, visite, a.episode, d)
        f = p.r32(fiche_gc_dc.PTR_DC)
        depart = p.lire(f, fiche_gc_dc.TAILLE)
        (d / "fiche-dc-depart.bin").write_bytes(depart)
        if (d / "fiche-gc.bin").exists():
            fiche, rapport = fiche_gc_dc.convertir((d / "fiche-gc.bin").read_bytes(), depart)
            B.dc_ecrire(p, f, fiche)
            res["recopie"] = rapport
        for cle, ep, eg, ed, nom, genre, *opt in arrets(a.episode, a.arrets):
            o = opt[0] if opt else {}
            g = gc.get(cle, {})
            r = dict(nom=nom, etage=ed)
            try:
                p.accelerer(True)
                if ed and g.get("variante"):
                    ca, pl = g["variante"]
                    if ep == 2:
                        ca = DC_BASE[ed] + (ca if ed in DC_CARTES else 0)
                    var = (ca, pl)
                elif ed:
                    var = o.get("variante")
                else:
                    var = None
                try:
                    r |= dc_aller(p, visite, ed, var, o.get("difficulte", 0))
                except (pilote.Panne, dolphin.Panne) as e:
                    r["variante_refusee"] = [var, str(e)]
                    r |= dc_aller(p, visite, ed, None, o.get("difficulte", 0))
                j = p.r32(visite.JOUEUR)
                if o.get("position"):
                    B.dc_ecrire(p, j + B.DC["pos"], struct.pack("<3f", *o["position"]))
                    mons = B.dc_attendre_monstres(p, j, 1800)
                    p.images(300)
                elif g.get("pos") and ed:                  # ville : repères différents (Labo du DC en 0, 0, −2015)
                    B.dc_ecrire(p, j + B.DC["pos"], struct.pack("<3f", *g["pos"]))
                    B.dc_ecrire(p, j + B.DC["angle"], struct.pack("<I", g["angle"]))
                p.images(120)
                mons = B.dc_monstres(p, j)
                pos = list(struct.unpack("<3f", p.lire(j + B.DC["pos"], 12)))
                if o.get("joueur"):
                    B.dc_forcer(p, j, *o["joueur"])
                p.accelerer(False)
                p.images(120)
                r |= dict(pos=[round(v, 2) for v in pos], angle=p.r32(j + B.DC["angle"]) & 0xFFFF, difficulte=p.r32(visite.DIFF),
                          nb_monstres=len(mons), monstres=sorted({x["vt"] for _o, x in mons}), ennemis=p.r32(DC_ENNEMIS),
                          objets=p.r32(DC_OBJETS), tas=p.lua(LUA_TAS))
                if sonde:
                    dc_emit(p)
                    p.w32(SONDE + 0xC, 1)
                    p.images(120)
                    r["ta_arret"] = dc_ta(p)
                p.photo("x").replace(d / f"dc-{cle}.png")
                cible = None
                if genre == "combat" and mons:
                    cible = min(mons, key=lambda x: sum((u - v) ** 2 for u, v in zip(x[1]["pos"], pos)))[0]
                    r["cible"] = B.dc_fiche_objet(p, cible)
                r["video"] = dc_sequence(p, j, d, cle, genre, cible, sonde=sonde)
                p.photo("x").replace(d / f"dc-{cle}-fin.png")
                r["tas_fin"] = p.lua(LUA_TAS)
            except (pilote.Panne, dolphin.Panne) as e:
                r["panne"] = str(e)
                if p.p.poll() is None:
                    p.photo("x").replace(d / f"dc-{cle}-panne.png")
            res[cle] = r
            log(d, cote="dc", cle=cle, **{k: v for k, v in r.items() if k != "cible"})
            (d / "dc.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
            if p.p.poll() is not None:
                break
    return res


# --- planche ---------------------------------------------------------------------------------------------------------------

POLICE = "/usr/share/fonts/TTF/DejaVuSans.ttf"


def texte_ff(s):
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace(",", "\\,")


def recaler(src, dst, facteur):
    """Vidéo remise au temps du jeu : durée × facteur."""
    subprocess.run(["taskset", "-c", COEURS, "ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-vf",
                    f"setpts={facteur:.4f}*PTS,fps=25", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                    "-pix_fmt", "yuv420p", str(dst)], check=True)


def planche(a, d):
    from PIL import Image, ImageDraw, ImageFont
    gc, dc = (json.loads((d / f"{c}.json").read_text()) if (d / f"{c}.json").exists() else {} for c in ("gc", "dc"))
    out = d / "paires"
    out.mkdir(exist_ok=True)
    pol = ImageFont.truetype(POLICE, 18)
    petite = ImageFont.truetype(POLICE, 14)
    paires = []
    for cle, _ep, _eg, _ed, nom, *_ in ARRETS:
        for suffixe in ("", "-fin"):
            fd, fg = d / f"dc-{cle}{suffixe}.png", d / f"gc-{cle}{suffixe}.png"
            if not (fd.exists() or fg.exists()):
                continue
            im = Image.new("RGB", (1290, 520), (20, 20, 20))
            for i, (f, titre) in enumerate(((fd, "DC (Flycast)"), (fg, "GC (Dolphin)"))):
                if f.exists():
                    im.paste(Image.open(f).convert("RGB").resize((640, 480)), (i * 650, 40))
                ImageDraw.Draw(im).text((i * 650 + 8, 10), titre, fill=(255, 255, 255), font=pol)
            ImageDraw.Draw(im).text((330, 10), nom + (" (fin)" if suffixe else ""), fill=(255, 220, 120), font=pol)
            p_ = out / f"{cle}{suffixe}.png"
            im.save(p_)
            if not suffixe:
                paires.append((p_, nom))
        for c, j in (("dc", dc), ("gc", gc)):
            v = j.get(cle, {}).get("video")
            src = d / f"{c}-{cle}.mp4"
            if v and src.exists() and v.get("mur"):
                recaler(src, out / f"{c}-{cle}-jeu.mp4", (v["pas"] / v["pas_par_s"]) / v["mur"])
        vd, vg = out / f"dc-{cle}-jeu.mp4", out / f"gc-{cle}-jeu.mp4"
        if vd.exists() and vg.exists():
            t = texte_ff(nom)
            vf = (f"[0:v]scale=640:480,drawtext=fontfile={POLICE}:text='DC (Flycast)':x=8:y=8:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.5[a];"
                  f"[1:v]scale=640:480,drawtext=fontfile={POLICE}:text='GC (Dolphin)':x=8:y=8:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.5[b];"
                  f"[a][b]hstack=inputs=2,pad=1280:520:0:40:color=0x141414,"
                  f"drawtext=fontfile={POLICE}:text='{t}':x=(w-text_w)/2:y=10:fontsize=22:fontcolor=0xFFDC78")
            subprocess.run(["taskset", "-c", COEURS, "ffmpeg", "-loglevel", "error", "-y", "-i", str(vd), "-i", str(vg),
                            "-filter_complex", vf, "-shortest", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                            "-pix_fmt", "yuv420p", str(out / f"cote-a-cote-{cle}.mp4")], check=True)
    for nom in ("menus",):
        vd, vg = d / f"dc-{nom}.mp4", d / f"gc-{nom}.mp4"
        if vd.exists() and vg.exists():
            vf = ("[0:v]scale=640:480[a];[1:v]scale=640:480[b];[a][b]hstack=inputs=2,pad=1280:520:0:40:color=0x141414,"
                  f"drawtext=fontfile={POLICE}:text='Démarrage et menus (temps réel de l’émulateur) — DC | GC':x=(w-text_w)/2:y=10:fontsize=22:fontcolor=0xFFDC78")
            subprocess.run(["taskset", "-c", COEURS, "ffmpeg", "-loglevel", "error", "-y", "-i", str(vd), "-i", str(vg),
                            "-filter_complex", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                            "-pix_fmt", "yuv420p", str(out / f"cote-a-cote-{nom}.mp4")], check=True)
    # planche contact : toutes les paires, deux par ligne
    if paires:
        larg, haut = 645, 260
        cols = 2
        lignes = -(-len(paires) // cols)
        pl = Image.new("RGB", (cols * larg + 10, lignes * haut + 50), (10, 10, 10))
        ImageDraw.Draw(pl).text((10, 12), "Phase 390 — DC (gauche) | GC (droite), même étage, même variante, même endroit",
                                fill=(255, 255, 255), font=pol)
        for i, (f, nom) in enumerate(paires):
            im = Image.open(f).resize((640, 258))
            pl.paste(im, (5 + (i % cols) * larg, 45 + (i // cols) * haut))
        pl.save(d / "planche-contact.png")
        print("planche :", d / "planche-contact.png")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cote", choices=("gc", "dc", "planche"))
    ap.add_argument("--episode", type=int, choices=(1, 2), default=2)
    ap.add_argument("--sortie", default=str(P390 / "tour"))
    ap.add_argument("--gdi", default=str(P390 / "gdi/disc.gdi/disc.gdi"))
    ap.add_argument("--ecran", type=int, default=151, help="écran Flycast (:151 à :159)")
    ap.add_argument("--arrets", type=lambda s: s.split(","), help="clés des arrêts (défaut : tous ceux de l'épisode)")
    ap.add_argument("--rendu", type=int, help="pvr.rend de Flycast (défaut 0 ; 3 : tri par pixel)")
    ap.add_argument("--sans-sonde", dest="sonde", action="store_false")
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
