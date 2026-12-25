"""Banc GC ↔ DC (phase 220, docs/dc/342-banc-gc-dc.md ; corrigé en phase 261, docs/dc/380-banc-equilibrage.md) : même
personnage, même étage, mêmes monstres, des deux côtés.

  python3 tests/jeu/banc_gc_dc.py NOM [--episode 2] [--etage 8] [--variante C,P] [--difficulte 0] [--essais 4]
                                      [--trames 3600] [--ecart 25] [--position X,Y,Z] [--frappe TRAMES]
                                      [--joueur ATP,ATA] [--gdi GDI] [--etiquette dc] [--sortie DOSSIER]
                                      [--iso ISO] [--carte DOSSIER] [--console DOSSIER] [--gc-seul] [--dc-seul]

Côté GC (Dolphin, écran :141-:149) : titre, mode solo, 1er personnage de la carte, épisode demandé ; la fiche du joueur
est copiée (SORTIE/NOM/fiche-gc.bin) ; la difficulté est écrite en 805D1790 ; puis l'étage demandé est chargé par écriture
en mémoire (AreaDispatch +0xC, variante, demande de changement d'étage), sans passer par la ville. Côté DC (Flycast, écran
:151-:159) : menus hors ligne, épisode demandé, fiche GC recopiée (tools/fiche_gc_dc.py) dans char_file_part1, puis partie
relancée dans le même étage, à la même difficulté, avec la même variante de carte et de placements que le GC.

Chaque essai recharge l'étage (aller en ville, revenir). --position : le joueur y est posé à l'arrivée, pour déclencher
une vague. Relevés du premier essai : stats du joueur (PV, EVP, DFP, ATA ; ATP à périmètre égal : base = stats.atp +
min de la table d'attaque, affiché = stats.atp + max ; table min, max, ATA × 10), monstres vivants (classe, PV max, ATP,
EVP, DFP, ATA, fiche BattleParam), une seule fois chacun. Puis, à chaque essai :
- coups reçus : joueur posé à --ecart unités du monstre choisi (le premier Gibbles / Ul Gibbon, sinon le premier) ;
  pendant --trames trames, chaque coup est noté (trame, dégâts, attaquant, phase de l'attaquant et phase d'avant) ;
  PV max et PV du joueur mis à --pv et rendus après chaque coup ;
- coups donnés (--frappe TRAMES) : joueur posé à --ecart de la cible, tourné vers elle, X (attaque) pressé en boucle ; chaque perte
  de PV d'un monstre est notée (trame, dégâts, identifiant, classe), PV rendus. --joueur ATP,ATA : stats du joueur forcées
  des deux côtés (mêmes stats ; champs de combat recalculés par la règle de chaque côté), pour toucher en Ultimate.
Une photo de chaque côté. Sorties : SORTIE/NOM/resultats.json (clés gc, ETIQUETTE, ecarts) et photos ; un écart est
signalé, jamais corrigé. Un seul émulateur à la fois. Code de sortie : 0 si les deux côtés ont été relevés."""
import argparse
import json
import math
import pathlib
import signal
import statistics
import struct
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(ICI.parents[1] / "tools"))
import dolphin  # noqa: E402
import fiche_gc_dc  # noqa: E402
import visite  # noqa: E402

P220 = dolphin.P220
CIBLES = ("TObjEneGibbles", "TObjEneBm5GibonU")
PV_ESSAI = 999                                            # PV max et PV du joueur pendant les coups : un coup n'est pas tronqué

# --- GC (adresses de GPOP8P, mesurées ou tirées de l'export Ghidra ; doc 342 §2) ---
GC_MODE, GC_TRAMES = 0x804FF0E0, 0x805D15E4               # mode de la boucle principale ; compteur de trames
GC_DEMO, GC_TITRE, GC_HORS_LIGNE = 3, 10, 14          # démo, titre et menus, partie hors ligne
GC_AIGUILLAGE, GC_DEMANDE = 0x80516BC0, 0x805D0BF8        # AreaDispatch (+4 étage, +0xC suivant, +0x18 variante) ; demande
GC_ETAGES = 0x80514940                                    # 18 × (zone, variante de carte, variante de placements)
GC_OBJETS, GC_JOUEURS = 0x8050E480, 0x8050FA30           # liste d'objets ; 4 joueurs
GC_DIFFICULTE = 0x805D1790                                # TLobby_on_recv_start_game ; doc 332 (Megid si 3)
GC = dict(vt=0x18, id=0x1C, salle=0x28, salle_joueur=0x2E, pos=0x38, angle=0x60, pv=0x32C, pvmax=0x2B8, stats=0x2B0, atp=0x2C8, ecart_atp=0x2CA,
          evp=0x2CC, dfp=0x2CE, ata=0x2D0, attaquant=0x2D4, table=0x318, phase=0x326)
# --- DC (tests/jeu/visite.py, enligne.py ; arch/32-ennemis.md §5.1 ; arch/31 : angle_y +0x64) ---
DC = dict(vt=0x18, id=0x20, salle=0x2C, salle_joueur=0x32, pos=0x3C, angle=0x64, pv=0x330, pvmax=0x198, stats=0x184, atp=0x1AA, ecart_atp=0x1AC,
          evp=0x1AE, dfp=0x1B0, ata=0x1B2, attaquant=0x1B6, table=0x33C, phase=0x30A)
DC_ENTITES, DC_NB = 0x8C477D40, 0x8C478370
DC_ETAGES, DC_VARIANTES, DC_ACTIF = 0x8C4F2450, 0x8C4F23C0, 0x8C527F44
# angle_y (BAMS, 0x10000 = un tour) : avant = (sin a, 0, cos a) (TObjPlayer_update_facing_and_palette 8C026E7C).
# Le joueur est posé en (x + ecart, y + 1, z) de la cible : il regarde vers -x, soit a = 0xC000. Sa salle (DC +0x32,
# GC +0x2E : demi-mot bas de +0x30 DC, de +0x2C GC) prend celle de la cible (DC +0x2C, GC +0x28) : sans elle, ses coups ne
# touchent rien après une téléportation (vu en phase 261 ; même geste que les essais de la phase 200).
ANGLE_VERS_CIBLE = 0xC000
# Premier bouton de la palette d'actions (attaque normale de l'arme) : X des deux côtés (vu en jeu, phase 261 ; A ne tire pas).
BOUTON_ATTAQUE = "X"


def vtables_gc():
    t = {}
    for ligne in (ICI.parents[1] / "analysis/gc-vtables.tsv").read_text().splitlines()[1:]:
        q = ligne.split("\t")
        if len(q) > 1 and q[1]:
            t[int(q[0], 16)] = q[1]
    return t


def releve(b, champs, e):
    """Champs de combat d'un objet (b : ses 0x340 premiers octets)."""
    h = lambda o: struct.unpack_from(e + "H", b, o)[0]
    return dict(id=h(champs["id"]), pos=[round(x, 1) for x in struct.unpack_from(e + "3f", b, champs["pos"])],
                pv=h(champs["pv"]), pvmax=h(champs["pvmax"]), atp=h(champs["atp"]), evp=h(champs["evp"]),
                dfp=h(champs["dfp"]), ata=h(champs["ata"]))


def bp(b, e):
    """Fiche BattleParam (0x24) : atp mst evp hp dfp ata lck esp, niveau, exp."""
    s = struct.unpack_from(e + "8H2f3I", b)
    return dict(atp=s[0], mst=s[1], evp=s[2], hp=s[3], dfp=s[4], ata=s[5], lck=s[6], esp=s[7], niveau=s[10], exp=s[11])


def atp_egal(cote, champ_atp, stats_atp, table):
    """ATP du joueur à périmètre égal (doc 343 §3). Le champ GC +0x2C8 vaut stats.atp seul ; le DC +0x1AA, stats.atp +
    min de la table. Base = stats.atp + min ; affiché (écran d'état) = stats.atp + max."""
    mn, mx, _ata = table
    base = champ_atp + mn if cote == "gc" else champ_atp
    return dict(atp_base=base, atp_affiche=stats_atp + mx, table=list(table))


def champs_force(cote, atp, ata, table):
    """Champs de combat d'un joueur aux stats forcées (atp, ata), par la règle de chaque côté (doc 343 §3)."""
    mn, mx, t_ata = table
    return dict(atp=atp if cote == "gc" else atp + mn, ecart_atp=mx - mn, ata=int((ata + t_ata) * 0.1))


def sans_doublons(objets):
    """Liste d'objets GC sans doublon d'adresse (doc 343 §4 : un même Gibbon y apparaît deux fois au 3ᵉ rechargement)."""
    vu, r = set(), []
    for o, n in objets:
        if o not in vu:
            vu.add(o)
            r.append((o, n))
    return r


# --- GC -------------------------------------------------------------------------------------------------------------------

def gc_attendre(c, cond, quoi, delai=180):
    fin = time.time() + delai
    while time.time() < fin:
        c.verifier()
        if cond():
            return
        time.sleep(1)
    raise dolphin.Panne(f"GC : {quoi} non atteint")


def gc_ville(c, episode=2):
    """Titre -> solo -> 1er personnage -> épisode -> partie hors ligne (mode 14)."""
    m = c.mem
    for essai in range(5):
        fin = time.time() + 180                # logos, puis titre ; la démo (mode 3) revient au titre par START
        while m.u32(GC_MODE) != GC_TITRE:
            c.verifier()
            if time.time() > fin:
                raise dolphin.Panne("GC : écran titre non atteint")
            if m.u32(GC_MODE) == GC_DEMO:
                c.bouton("START", apres=1)
            time.sleep(1)
        time.sleep(10)                        # titre : START ignoré pendant son apparition
        c.bouton("START", apres=3)
        c.bouton("D_DOWN", apres=1)
        c.bouton("A", apres=4)                # OFFLINE GAME
        c.bouton("A", apres=4)                # SINGLE MODE
        c.bouton("A", apres=2)                # personnage 1
        c.bouton("A", apres=4)                # Confirm
        if episode == 2:
            c.bouton("D_DOWN", apres=1)
        c.bouton("A", apres=4)                # EPISODE 1 ou 2
        try:
            gc_attendre(c, lambda: m.u32(GC_MODE) == GC_HORS_LIGNE and m.u32(GC_JOUEURS), "partie hors ligne", 60)
            break
        except dolphin.Panne:
            c.photo(c.d / f"menu-rate-{essai}.png")
            for _ in range(6):                # retour au titre
                c.bouton("B", apres=1)
    else:
        raise dolphin.Panne("GC : partie hors ligne non atteinte")
    for _ in range(30):                       # dialogues d'arrivée
        c.bouton("A", apres=0.6)


def gc_aller(c, etage, variante=None):
    """Change d'étage comme un téléporteur. variante : (carte, placements) imposés, sinon ceux tirés par le jeu."""
    m = c.mem
    if variante is not None:
        m.ecrire(GC_ETAGES + 12 * etage + 4, struct.pack(">2I", *variante))
    v = struct.unpack(">2I", m.lire(GC_ETAGES + 12 * etage + 4, 8))
    m.ecrirev([(GC_AIGUILLAGE + 0xC, struct.pack(">I", etage)), (GC_AIGUILLAGE + 0x18, struct.pack(">I", v[0])),
               (GC_DEMANDE, struct.pack(">I", 1))])
    gc_attendre(c, lambda: m.u32(GC_AIGUILLAGE + 4) == etage and not m.u32(GC_DEMANDE) and m.u32(GC_JOUEURS), f"étage {etage}")
    time.sleep(8)
    return list(v)


def gc_objets(c, vt):
    l = sans_doublons([(o, None) for o in struct.unpack(">600I", c.mem.lire(GC_OBJETS, 4 * 600)) if 0x80000000 <= o < 0x81800000])
    v = c.mem.lirev([(o + GC["vt"], 4) for o, _n in l]) if l else []      # une seule requête
    return [(o, vt.get(struct.unpack(">I", x)[0], "?")) for (o, _n), x in zip(l, v)]


def gc_monstres(c, vt):
    return [(o, n) for o, n in gc_objets(c, vt) if n.startswith(("TObjEne", "TBoss"))]


def gc_fiche_objet(c, o, nom):
    b = c.mem.lire(o, 0x340)
    r = dict(classe=nom, **releve(b, GC, ">"))
    st = struct.unpack_from(">I", b, GC["stats"])[0]
    if 0x80000000 <= st < 0x81800000:
        r["bp"] = bp(c.mem.lire(st, 0x24), ">")
    return r


def gc_table(c, j):
    return struct.unpack(">3h", c.mem.lire(c.mem.u32(j + GC["table"]), 6))


def gc_joueur(c, j):
    r = gc_fiche_objet(c, j, "TObjPlayer")
    t = gc_table(c, j)
    r |= atp_egal("gc", r["atp"], r["bp"]["atp"], t)
    return r


def gc_forcer(c, j, atp, ata):
    """Stats forcées : stats.atp et stats.ata, puis les champs de combat (règle GC)."""
    m = c.mem
    st = m.u32(j + GC["stats"])
    f = champs_force("gc", atp, ata, gc_table(c, j))
    m.ecrirev([(st, struct.pack(">H", atp)), (st + 10, struct.pack(">H", ata)),
               (j + GC["atp"], struct.pack(">H", f["atp"])), (j + GC["ecart_atp"], struct.pack(">H", f["ecart_atp"])),
               (j + GC["ata"], struct.pack(">H", f["ata"]))])


def gc_attendre_monstres(c, vt, delai=60, joueur=None, position=None):
    """Monstres présents ; avec position, le joueur y est reposé à chaque tour (juste après l'arrivée, le jeu le
    replace au point d'arrivée). Une vague naît en plusieurs trames : relu 6 s après le premier monstre."""
    fin = time.time() + delai
    while time.time() < fin:
        if position:
            c.mem.ecrire(joueur + GC["pos"], struct.pack(">3f", *position))
        time.sleep(3)
        if gc_monstres(c, vt):
            time.sleep(6)
            return gc_monstres(c, vt)
    return []


def gc_coups(c, joueur, cible, mons, ecart, trames, pv=PV_ESSAI, pas=0.25, limite=1500):
    """Coups reçus : [trame, dégâts, attaquant, phase de l'attaquant, phase d'avant]."""
    m = c.mem
    x, y, z = struct.unpack(">3f", m.lire(cible + GC["pos"], 12))
    m.ecrirev([(joueur + GC["pos"], struct.pack(">3f", x + ecart, y + 1, z)), (joueur + GC["pvmax"], struct.pack(">H", pv)),
               (joueur + GC["salle_joueur"], m.lire(cible + GC["salle"], 2)),
               (joueur + GC["pv"], struct.pack(">H", pv))])
    t0 = m.u32(GC_TRAMES)
    av, coups, t, k, ratees = pv, [], time.time(), 0, 0
    phase, avant = {}, {}
    while time.time() - t < limite and k < trames:
        zones = [(joueur + GC["pv"], 2), (joueur + GC["attaquant"], 2), (GC_TRAMES, 4)]
        zones += [z for o in mons for z in ((o + GC["id"], 2), (o + GC["phase"], 2))]
        try:
            v = m.lirev(zones)
        except dolphin.Panne:                       # relais : lecture refusée de temps en temps
            ratees += 1
            if ratees > 20:
                raise
            time.sleep(1)
            continue
        p, k = struct.unpack(">H", v[0])[0], struct.unpack(">I", v[2])[0] - t0
        for i in range(len(mons)):
            ident, ph = struct.unpack(">H", v[3 + 2 * i])[0], struct.unpack(">h", v[4 + 2 * i])[0]
            if phase.get(ident) != ph:
                avant[ident], phase[ident] = phase.get(ident), ph
        if p < av:
            qui = struct.unpack(">H", v[1])[0]
            coups.append([k, av - p, f"{qui:04x}", phase.get(qui), avant.get(qui)])
            m.ecrire(joueur + GC["pv"], struct.pack(">H", av))
        time.sleep(pas)
    return coups, k


def gc_frappe(c, joueur, cible, mons, ecart, trames, pv=PV_ESSAI, limite=1500):
    """Coups donnés : [trame, dégâts, identifiant du monstre]. PV du monstre rendus, PV du joueur aussi."""
    m = c.mem
    noms = dict(mons)
    t0 = m.u32(GC_TRAMES)
    pvs = {o: struct.unpack(">H", m.lire(o + GC["pv"], 2))[0] for o in noms}
    out, t, k, ratees = [], time.time(), 0, 0
    while time.time() - t < limite and k < trames:
        try:
            v = m.lirev([(GC_TRAMES, 4), (cible + GC["pos"], 12)] + [(o + GC["pv"], 2) for o in noms] +
                        [(o + GC["id"], 2) for o in noms] + [(cible + GC["salle"], 2)])
        except dolphin.Panne:                       # relais : requête refusée de temps en temps (E00)
            ratees += 1
            if ratees > 20:
                raise
            time.sleep(1)
            continue
        k = struct.unpack(">I", v[0])[0] - t0
        rendre = []
        for i, o in enumerate(noms):
            p = struct.unpack(">H", v[2 + i])[0]
            if 0 < p < pvs[o]:
                out.append([k, pvs[o] - p, f"{struct.unpack('>H', v[2 + len(noms) + i])[0]:04x}", noms[o]])
                rendre.append((o + GC["pv"], struct.pack(">H", pvs[o])))
        x, y, z = struct.unpack(">3f", v[1])
        try:
            m.ecrirev(rendre + [(joueur + GC["pos"], struct.pack(">3f", x + ecart, y + 1, z)),
                                (joueur + GC["salle_joueur"], v[-1]), (joueur + GC["angle"], struct.pack(">I", ANGLE_VERS_CIBLE)),
                                (joueur + GC["pvmax"], struct.pack(">H", pv)), (joueur + GC["pv"], struct.pack(">H", pv))])
        except dolphin.Panne:
            ratees += 1
            if ratees > 20:
                raise
            time.sleep(1)
            continue
        c.bouton(BOUTON_ATTAQUE, tenu=0.1, apres=0.1)
    return out, k


def choisir_cible(objs):
    return next((o for o, n in objs if n in CIBLES), next((o for o, n in objs if n.startswith("TObjEne")), None))


def cote_gc(a, d):
    vt = vtables_gc()
    r = dict(essais=[])
    with dolphin.Console(a.nom, a.carte, a.iso, ecran=a.ecran_gc, coeurs=a.coeurs, dossier=a.dolphin) as c:
        gc_ville(c, a.episode)
        f = c.mem.u32(fiche_gc_dc.PTR_GC)
        (d / "fiche-gc.bin").write_bytes(c.mem.lire(f, fiche_gc_dc.TAILLE))
        c.mem.w32(GC_DIFFICULTE, a.difficulte)
        variante = a.variante
        for i in range(a.essais):
            if i:
                gc_aller(c, 0)
                c.mem.w32(GC_DIFFICULTE, a.difficulte)
            v = gc_aller(c, a.etage, variante)
            variante = variante or v
            j = c.mem.u32(GC_JOUEURS)
            mons = gc_attendre_monstres(c, vt, 90 if a.position else 10, j, a.position)
            e = dict(difficulte=c.mem.u32(GC_DIFFICULTE), monstres=len(mons))
            if i == 0:
                r["variante"] = list(v)
                r["joueur"] = gc_joueur(c, j)
                r["monstres"] = [gc_fiche_objet(c, o, n) for o, n in mons]
                c.photo(d / "gc-depart.png")
            if a.joueur:
                gc_forcer(c, j, *a.joueur)
                if i == 0:
                    r["joueur_force"] = gc_joueur(c, j)
            cible = choisir_cible(mons)
            if cible:
                e["cible"] = gc_fiche_objet(c, cible, dict(mons)[cible])
                if a.trames:
                    e["coups"], e["trames"] = gc_coups(c, j, cible, [o for o, _n in mons], a.ecart, a.trames, a.pv)
                if a.frappe:
                    e["frappe"], e["frappe_trames"] = gc_frappe(c, j, cible, mons, a.ecart, a.frappe, a.pv)
                c.photo(d / f"gc-combat-{i}.png")
            r["essais"].append(e)
            (d / "gc-partiel.json").write_text(json.dumps(r, indent=1))
            print(f"GC essai {i} : {len(mons)} monstres, {len(e.get('coups', []))} coups reçus, "
                  f"{len(e.get('frappe', []))} donnés", flush=True)
        return r


# --- DC -------------------------------------------------------------------------------------------------------------------

def dc_fiche_objet(p, o):
    b = p.lire(o, 0x340)
    r = dict(vt=hex(struct.unpack_from("<I", b, DC["vt"])[0]), **releve(b, DC, "<"))
    st = struct.unpack_from("<I", b, DC["stats"])[0]
    if 0x8C010000 <= st < 0x8D000000:
        r["bp"] = bp(p.lire(st, 0x24), "<")
    return r


def dc_table(p, j):
    return struct.unpack("<3h", p.lire(p.r32(j + DC["table"]), 6))


def dc_joueur(p, j):
    r = dc_fiche_objet(p, j)
    r |= atp_egal("dc", r["atp"], r["bp"]["atp"], dc_table(p, j))
    return r


def dc_forcer(p, j, atp, ata):
    st = p.r32(j + DC["stats"])
    f = champs_force("dc", atp, ata, dc_table(p, j))
    p.lua(f"""local m=flycast.memory
      m.write16({st},{atp}); m.write16({st + 10},{ata}); m.write16({j + DC['atp']},{f['atp']})
      m.write16({j + DC['ecart_atp']},{f['ecart_atp']}); m.write16({j + DC['ata']},{f['ata']})""")


def dc_ecrire(p, adr, b):
    b = bytes(b) + bytes(-len(b) % 4)
    for k in range(0, len(b), 256):
        p.lua(";".join(f"flycast.memory.write32({adr + k + i},{struct.unpack_from('<I', b, k + i)[0]})"
                       for i in range(0, min(256, len(b) - k), 4)))


def dc_menu(p, visite, episode=2):
    """Titre -> hors ligne -> épisode (écran 24 : choix de l'épisode, phase 190) -> ville."""
    visite.titre(p)
    vu = False
    for _ in range(60):
        p.images(60)
        mode, e = p.r32(visite.MODE), p.r32(visite.ECRAN_MENU)
        if mode == visite.EN_LIGNE:
            raise dolphin.Panne("DC : mode en ligne demandé")
        if mode == visite.HORS_LIGNE:
            break
        if e == 4:
            p.bouton("DOWN", apres=20)
        if e == 24 and not vu:
            p.images(60)
            if episode == 2:
                p.bouton("DOWN", apres=30)
            vu = True
        if p.r32(visite.ECRAN_MENU) == e:
            p.bouton("A")
    visite.avance(p, 0)


def dc_menu_ep2(p, visite):
    dc_menu(p, visite, 2)


def dc_aller(p, visite, etage, variante, diff=0):
    """Relance la partie hors ligne à l'étage, variante de carte et de placements imposées."""
    M, N = DC_ETAGES + 12 * etage, DC_VARIANTES + 8 * etage
    a, b = variante
    r = p.lua(f"""local fm=flycast.memory
      fm.write32({visite.DIFF},{diff}); fm.write32({visite.DIFF2},{diff}); fm.write32({visite.DEPART},{etage})
      fm.write32({visite.TRAMES},0); fm.write32({visite.MODE + 4},{visite.HORS_LIGNE}); fm.write32({visite.MODE + 16},1)
      local vus = {{}}
      return function(k) local v = fm.read32({DC_ACTIF}); vus[v] = true
        if v==3 then fm.write32({M + 4},{a}) end      -- 3 : jeu libre de l'épisode 2 (table des étages remplie, doc 310)
        if v==3 or v==0 then fm.write32({N},{a}); fm.write32({N + 4},{b}) end   -- 0 : épisode 1 (phase 284)
        if k>5 and fm.read32({visite.DEPART})==0xFFFFFFFF or k>1200 then
          local t = {{}}; for x in pairs(vus) do t[#t+1] = x end; return true, table.concat(t, ' ') end
        return false end""", 60)
    visite.avance(p, etage)
    lue = [p.r32(N), p.r32(N + 4)]
    if lue != [a, b]:
        raise dolphin.Panne(f"DC : variante {lue} chargée, {[a, b]} demandée (quest_floor_maps_active vus : {r})")
    return dict(actif=r, variante_lue=lue)


def dc_monstres(p, j):
    objs = [o for o in (p.r32(DC_ENTITES + 4 * i) for i in range(min(p.r32(DC_NB), 400))) if 0x8C010000 <= o < 0x8D000000]
    joueurs = {j, *(p.r32(visite.JOUEUR + 4 * i) for i in range(4))}            # en ligne, les autres joueurs ont aussi des PV
    return [(o, x) for o, x in ((o, dc_fiche_objet(p, o)) for o in objs if o not in joueurs) if "bp" in x and x["pvmax"]]


def dc_attendre_monstres(p, j, images):
    for _ in range(max(1, images // 120)):
        mons = dc_monstres(p, j)
        if mons:
            return mons
        p.images(120)
    return []


LUA_FLOTTANT = """local function f32(a) return string.unpack('<f', string.pack('<I4', m.read32(a) & 0xFFFFFFFF)) end
      local function w32f(a, x) m.write32(a, string.unpack('<I4', string.pack('<f', x))) end"""


def dc_coups(p, joueur, cible, mons, ecart, trames, compteur, pv=PV_ESSAI):
    """Comme gc_coups ; trames du jeu (frame_counter), pas les images de Flycast (deux par trame)."""
    x, y, z = struct.unpack("<3f", p.lire(cible + DC["pos"], 12))
    dc_ecrire(p, joueur + DC["pos"], struct.pack("<3f", x + ecart, y + 1, z))
    g = "{" + ",".join(str(o) for o in mons) + "}"
    r = p.lua(f"""local m=flycast.memory; local t={{}}; local av={pv}; local G={g}; local ph={{}}; local avant={{}}
      m.write16({joueur + DC['pvmax']},av); m.write16({joueur + DC['pv']},av)
      m.write16({joueur + DC['salle_joueur']}, m.read16({cible + DC['salle']}))
      local t0=m.read32({compteur})
      return function(_)
        local hp, k = m.read16({joueur + DC['pv']}), m.read32({compteur}) - t0
        for _,o in ipairs(G) do
          local id, f = m.read16(o + {DC['id']}), m.read16(o + {DC['phase']})
          if f >= 0x8000 then f = f - 0x10000 end
          if ph[id] ~= f then avant[id] = ph[id]; ph[id] = f end
        end
        if hp<av then
          local q=m.read16({joueur + DC['attaquant']})
          t[#t+1]=k..':'..(av-hp)..':'..string.format('%04x',q)..':'..tostring(ph[q])..':'..tostring(avant[q])
          m.write16({joueur + DC['pv']},av)
        end
        if k>={trames} then return true, table.concat(t,' ') end
        return false
      end""", 30 + trames // 5)
    n = lambda s: None if s == "nil" else int(s)
    return [[int(k), int(v), i, n(f), n(b)] for k, v, i, f, b in (x.split(":") for x in r.split())]


def dc_frappe(p, joueur, cible, mons, ecart, trames, compteur, pv=PV_ESSAI, pas=12):
    """Comme gc_frappe : toutes les `pas` trames, joueur reposé et tourné vers la cible, X pressé."""
    g = "{" + ",".join(str(o) for o, _n in mons) + "}"
    noms = {f"{p.r32(o + DC['id']) & 0xFFFF:04x}": n for o, n in mons}
    masque = 1 << 10                                      # X (pilote.BOUTONS)
    r = p.lua(f"""local m=flycast.memory; local t={{}}; local G={g}; local pv={{}}; local der=-100
      {LUA_FLOTTANT}
      for i,o in ipairs(G) do pv[i]=m.read16(o + {DC['pv']}) end
      local t0=m.read32({compteur})
      return function(_)
        local k = m.read32({compteur}) - t0
        for i,o in ipairs(G) do
          local h = m.read16(o + {DC['pv']})
          if h > 0 and h < pv[i] then
            t[#t+1]=k..':'..(pv[i]-h)..':'..string.format('%04x', m.read16(o + {DC['id']})); m.write16(o + {DC['pv']}, pv[i])
          end
        end
        if k - der >= {pas} then
          der = k
          w32f({joueur + DC['pos']}, f32({cible + DC['pos']}) + {ecart}); w32f({joueur + DC['pos'] + 4}, f32({cible + DC['pos'] + 4}) + 1)
          m.write16({joueur + DC['salle_joueur']}, m.read16({cible + DC['salle']}))
          m.write32({joueur + DC['pos'] + 8}, m.read32({cible + DC['pos'] + 8})); m.write32({joueur + DC['angle']}, {ANGLE_VERS_CIBLE})
          m.write16({joueur + DC['pvmax']},{pv}); m.write16({joueur + DC['pv']},{pv})
          flycast.input.pressButtons(1, {masque})
        elseif k - der == 3 then flycast.input.releaseButtons(1, {masque}) end
        if k>={trames} then flycast.input.releaseButtons(1, {masque}); return true, table.concat(t,' ') end
        return false
      end""", 30 + trames // 5)
    return [[int(k), int(v), i, noms.get(i, "?")] for k, v, i in (x.split(":") for x in r.split())]


def cible_gc(gc, i):
    """Cible du GC à l'essai i (ou au dernier essai GC), pour viser le même monstre côté DC."""
    es = (gc or {}).get("essais") or []
    return es[min(i, len(es) - 1)].get("cible") if es else (gc or {}).get("cible")


def cote_dc(a, d, gc):
    import pilote
    import visite
    if a.console:
        pilote.BASES[1] = pilote.BASE = pathlib.Path(a.console)
    r = dict(essais=[], gdi=str(a.gdi))
    with pilote.Partie(a.gdi, f"banc-{a.nom}-{a.etiquette}", a.ecran_dc, a.coeurs) as p:
        p.images(60)
        p.accelerer()
        dc_menu(p, visite, a.episode)
        f = p.r32(fiche_gc_dc.PTR_DC)
        depart = p.lire(f, fiche_gc_dc.TAILLE)
        (d / f"fiche-{a.etiquette}-depart.bin").write_bytes(depart)
        fiche, rapport = fiche_gc_dc.convertir((d / "fiche-gc.bin").read_bytes(), depart)
        dc_ecrire(p, f, fiche)
        r |= dict(recopie=rapport, variante=list(gc["variante"]) if gc else a.variante or [0, 0])
        for i in range(a.essais):
            charge = dc_aller(p, visite, a.etage, r["variante"], a.difficulte)
            j = p.r32(visite.JOUEUR)
            if a.position:
                dc_ecrire(p, j + DC["pos"], struct.pack("<3f", *a.position))
            monstres = dc_attendre_monstres(p, j, 1800 if a.position else 120)
            e = dict(difficulte=p.r32(visite.DIFF), monstres=len(monstres), **charge,
                     pos_fin=list(struct.unpack("<3f", p.lire(j + DC["pos"], 12))))
            if i == 0:
                r["joueur"] = dc_joueur(p, j)
                r["monstres"] = [x for _o, x in monstres]
                p.photo(f"{a.etiquette}-depart").replace(d / f"{a.etiquette}-depart.png")
            if a.joueur:
                dc_forcer(p, j, *a.joueur)
                if i == 0:
                    r["joueur_force"] = dc_joueur(p, j)
            cible = None
            ref = cible_gc(gc, i)
            if ref and monstres:          # même monstre : même position de départ
                dist, cible = min((sum((u - v) ** 2 for u, v in zip(ref["pos"], x["pos"])), o) for o, x in monstres)
                if dist > 150 ** 2:              # pas au même endroit : même fiche (PV max), sinon le premier
                    cible = next((o for o, x in monstres if x["pvmax"] == ref["pvmax"]), None)
            if cible is None and monstres:
                cible = monstres[0][0]
            if cible:
                e["cible"] = dc_fiche_objet(p, cible)
                noms = [(o, x["vt"]) for o, x in monstres]
                if a.trames:
                    e["coups"] = dc_coups(p, j, cible, [o for o, _x in monstres], a.ecart, a.trames, visite.TRAMES, a.pv)
                    e["trames"] = a.trames
                if a.frappe:
                    e["frappe"] = dc_frappe(p, j, cible, noms, a.ecart, a.frappe, visite.TRAMES, a.pv)
                    e["frappe_trames"] = a.frappe
                p.photo(f"{a.etiquette}-combat-{i}").replace(d / f"{a.etiquette}-combat-{i}.png")
            r["essais"].append(e)
            print(f"{a.etiquette} essai {i} : {len(monstres)} monstres, {len(e.get('coups', []))} coups reçus, "
                  f"{len(e.get('frappe', []))} donnés ; actif {e['actif']}, variante {e['variante_lue']}", flush=True)
        return r


# --- comparaison -------------------------------------------------------------------------------------------------------

def resume(cote):
    """Synthèse des essais d'un côté : coups reçus et donnés par essai, dégâts, phases."""
    es = cote.get("essais", [])
    recus = [len(e["coups"]) for e in es if "coups" in e]
    donnes = [len(e["frappe"]) for e in es if "frappe" in e]
    deg = {}
    for e in es:
        for c in e.get("coups", []):
            cle = f"{c[1]}<-{c[3]}"
            deg[cle] = deg.get(cle, 0) + 1
    fr = {}
    for e in es:
        for c in e.get("frappe", []):
            fr.setdefault(str(c[3]), []).append(c[1])
    m = lambda v: round(statistics.mean(v), 1) if v else None
    s = lambda v: round(statistics.stdev(v), 1) if len(v) > 1 else 0
    return dict(essais=len(es), recus=recus, recus_moyenne=m(recus), recus_ecart_type=s(recus), degats_phase=deg,
                donnes=donnes, frappe={k: dict(n=len(v), min=min(v), max=max(v), moyenne=m(v)) for k, v in fr.items()})


def ecarts(gc, dc):
    """Liste de phrases : ce qui diffère entre les deux relevés. ATP du joueur à périmètre égal (doc 343 §4)."""
    out = []
    for k in ("pvmax", "evp", "dfp", "ata", "atp_base", "atp_affiche", "table"):
        if k in gc["joueur"] and gc["joueur"].get(k) != dc["joueur"].get(k):
            out.append(f"joueur {k} : GC {gc['joueur'][k]}, DC {dc['joueur'].get(k)}")
    restant = list(dc["monstres"])
    for m in gc["monstres"]:
        if not restant:
            out.append(f"{m['classe']} {m['pos']} : absent côté DC")
            continue
        n = min(restant, key=lambda x: sum((u - v) ** 2 for u, v in zip(m["pos"], x["pos"])))
        restant.remove(n)
        for k in ("pvmax", "atp", "evp", "dfp", "ata"):
            if m[k] != n[k]:
                out.append(f"{m['classe']} {m['pos']} {k} : GC {m[k]}, DC {n[k]}")
        if m.get("bp") != n.get("bp"):
            out.append(f"{m['classe']} BattleParam : GC {m.get('bp')}, DC {n.get('bp')}")
    out += [f"monstre {x['vt']} {x['pos']} : absent côté GC" for x in restant]
    coups = lambda r: [c for e in r.get("essais", [{"coups": r.get("coups", [])}]) for c in e.get("coups", [])]
    dg, dd = sorted({c[1] for c in coups(gc)}), sorted({c[1] for c in coups(dc)})
    if dg and dd and (min(dg) > max(dd) or min(dd) > max(dg)):
        out.append(f"dégâts reçus : GC {dg}, DC {dd}")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    liste = lambda f: (lambda s: [f(x) for x in s.split(",")])
    ap.add_argument("nom")
    ap.add_argument("--episode", type=int, choices=(1, 2), default=2)
    ap.add_argument("--etage", type=int, default=8)
    ap.add_argument("--variante", type=liste(int), help="carte,placements (défaut : tirage du GC)")
    ap.add_argument("--difficulte", type=int, choices=range(4), default=0, help="0 Normal ... 3 Ultimate")
    ap.add_argument("--essais", type=int, default=4, help="essais par côté (doc 343 : au moins 4)")
    ap.add_argument("--trames", type=int, default=3600, help="coups reçus : trames par essai (0 : pas de relevé)")
    ap.add_argument("--frappe", type=int, default=0, help="coups donnés : trames par essai")
    ap.add_argument("--ecart", type=float, default=25.0)
    ap.add_argument("--position", type=liste(float), help="X,Y,Z où poser le joueur à l'arrivée (vague)")
    ap.add_argument("--joueur", type=liste(int), help="ATP,ATA : stats du joueur forcées des deux côtés")
    ap.add_argument("--pv", type=int, default=PV_ESSAI)
    ap.add_argument("--gdi", default=str(P220 / "gdi/disc.gdi"))
    ap.add_argument("--etiquette", default="dc", help="nom du relevé DC dans resultats.json (dc, ep, gc-dc…)")
    ap.add_argument("--iso", default=str(dolphin.ISO))
    ap.add_argument("--carte", default=str(P220 / "carte-gc"))
    ap.add_argument("--console", default=str(P220 / "flycast-base"), help="console Flycast inventée (jamais p160/flycast/base)")
    ap.add_argument("--sortie", default=str(P220 / "banc"))
    ap.add_argument("--dolphin", default=str(dolphin.DOSSIER), help="dossier des réglages Dolphin (-u) et du verrou")
    ap.add_argument("--coeurs", default="0-2")
    ap.add_argument("--ecran-dc", type=int, default=151)
    ap.add_argument("--ecran-gc", type=int, help="écran Dolphin (défaut : premier libre de :141 à :149 ; Lieux : :94 à :99)")
    ap.add_argument("--gc-seul", action="store_true")
    ap.add_argument("--dc-seul", action="store_true")
    a = ap.parse_args()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))     # arrêt propre : les consoles ferment leurs processus
    if not (151 <= a.ecran_dc <= 159 or 93 <= a.ecran_dc <= 99):       # :151 à :159 coordination, :93 à :99 Lieux
        ap.error("écran Flycast : :151 à :159 ou :93 à :99")
    if pathlib.Path(a.console).resolve() == (P220.parent / "p160/flycast/base").resolve():
        ap.error("console personnelle refusée")
    if a.etiquette in ("gc", "ecarts", "resume"):
        ap.error("étiquette réservée")
    d = pathlib.Path(a.sortie) / a.nom
    d.mkdir(parents=True, exist_ok=True)
    res = json.loads((d / "resultats.json").read_text()) if (d / "resultats.json").exists() else {}
    if not a.dc_seul:
        res["gc"] = cote_gc(a, d)
        (d / "resultats.json").write_text(json.dumps(res, indent=1))
    if not a.gc_seul:
        res[a.etiquette] = cote_dc(a, d, res.get("gc"))
    res["resume"] = {k: resume(v) for k, v in res.items() if isinstance(v, dict) and "essais" in v}
    if "gc" in res:
        res["ecarts"] = {k: ecarts(res["gc"], v) for k, v in res.items()
                         if k not in ("gc", "ecarts", "resume") and isinstance(v, dict) and "joueur" in v}
        for k, l in res["ecarts"].items():
            print(f"{k} : {len(l)} écart(s)")
            print(*l, sep="\n")
    (d / "resultats.json").write_text(json.dumps(res, indent=1))
    print("résultats :", d / "resultats.json")
    return 0 if "gc" in res and res.get("ecarts") else 1


if __name__ == "__main__":
    sys.exit(main())
