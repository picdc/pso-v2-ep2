"""Phase 444 (docs/dc/576) : les bancs à trois et quatre consoles de Lieux, en Ultimate, avec des joueurs de force normale.

  PSO_NEWSERV=DOSSIER python3 -I tests/jeu/quatre444.py quatre370|boss371 IMAGE.gdi NOM [options du banc] [--diff 3] [--mode client|shared]

Les bancs ne sont pas modifiés. Ajouts :
- partie créée en Ultimate ; la difficulté est relue sur chaque console ;
- fiche : niveau 200, PV, défense du niveau 200 sans matériau (table de niveaux de la Ver.2), Ultimate Frame et Ultimate Shield ; attaque du banc ;
- relevé permanent (Lua, à chaque image) : chaque baisse de PV du joueur local est comptée, puis il est soigné. Un « joueur ordinaire » est
  simulé avec ces mêmes coups : Trimate sous la moitié des PV, une par seconde au plus ; on compte ses soins et ses morts. Mort, il reste
  à terre dix secondes. Il ne pare ni n'esquive rien : c'est le pire cas. Boss : après un coup, le banc le laisse reculer une seconde. Gal Gryphon
  et Olga Flow : le vrai joueur a 30 000 PV au plus, un seul coup pouvant le tuer ; le joueur simulé garde les siens ;
- butin : objets au sol comparés entre toutes les consoles et le serveur à chaque comparaison ; à quatre et à la fin, chacun en ramasse, et les
  sacs sont comparés. Boss : chaque monstre lâche toujours quelque chose, comme dans ultime442.py."""
import json
import pathlib
import re
import struct
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools")]
import butin438 as B  # noqa: E402
import campagne as C  # noqa: E402
import croises463  # noqa: E402
import deux346 as D  # noqa: E402
import enligne  # noqa: E402
import ep2_enligne  # noqa: E402
import multi  # noqa: E402
import ultime442 as U  # noqa: E402
import visite  # noqa: E402
from echange427 import objet  # noqa: E402
from pilote import Panne, Partie  # noqa: E402

L = B.L
# niveau 200, sans matériau : PV et DFP de la fiche (table de niveaux de la Ver.2)
FICHES = dict(HUcast=(682, 501), RAcaseal=(823, 490), FOmarl=(642, 351), FOmar=(642, 351), FOnewm=(616, 408))
ARMURE, BOUCLIER, PISTOLET = "010116", "010212", "000600"
CONSOLES, SERVEUR = [], []                                  # dans l'ordre de leur arrivée : A, B, C, D ; la console qui porte le serveur
RELEVES, BUTIN, DIFFS, CONNUS = {}, [], {}, {}
PV_REELS = 0                                                # PV au plus du vrai joueur ; 0 : les siens
A_TERRE = 600                                               # images à terre après une mort simulée, avant d'être relevé
OLGA = False
LIBRE, RECUL = False, 60                                    # boss : après un coup, le banc ne replace pas le joueur pendant ce temps
RT_OLGA, CHEF = 0x4F, 0x8C428D58                            # sa ligne dans la table des rares (doc 320) ; place du chef de partie
ETATS_U, REACTION = 0x3F, 0x100                             # bits de poison à gel ; réaction à un coup
SOIN = 60                                                   # images entre deux soins du joueur simulé


# --- Coups reçus ------------------------------------------------------------------------------------------------------------------------

def surveiller(p):
    """Pose le relevé permanent. Il passe avant les ordres du banc, qui soigne aussi : chaque coup est vu une fois."""
    p.lua(f"""local m = flycast.memory
      local JO, PL, PV, MX, DR = {visite.JOUEUR}, {enligne.EMPLACEMENT}, {D.PV}, {U.PV_MAX}, {D.DRAPEAUX}
      EQ = {{ n = 0, coups = 0, total = 0, pire = 0, soins = 0, morts = 0, vraies = 0, dernier = -1000, leve = 0, touche = -1000, gros = {{}} }}
      local j0, v0, mort
      local function f32(a) return string.unpack('<f', string.pack('<I4', m.read32(a) & 0xFFFFFFFF)) end
      local function voir()
        local j = m.read32(JO + 4 * (m.read32(PL) & 3))
        if j < 0x8C010000 or j >= 0x8D000000 or m.read32(0x8C527F44) == 0 then j0 = nil return end
        local pv, mx = m.read16(j + PV), m.read16(j + MX)
        if pv >= 0x8000 then pv = 0 end
        if mx == 0 or mx >= 0x8000 then return end
        if j ~= j0 then j0, v0, mort = j, pv, false if mx ~= {PV_REELS} then EQ.mx = mx end EQ.pv = EQ.pv or EQ.mx end
        EQ.n = EQ.n + 1
        local o = {str(OLGA).lower()} and GOL and GOL.o                    -- Olga Flow : comment le contrôleur finit (doc 576 §4)
        if o and not EQ.fin then
          local ici = m.read16(o + {D.ID}) & 0xF000 == 0x1000 and m.read16(o + 4) & 1 == 0
          local st, tm = m.read32(o + 0x3DC), m.read32(o + 0x3E8)
          local e = m.read32({D.ETATS_E}) + 12 * m.read16(o + 0x30)
          if ici and st <= 8 then EQ.plot = {{st, tm, e}} end
          if EQ.plot and EQ.plot[1] == 7 then
            local q = EQ.plot
            local d = string.format("%x/%x", m.read32(q[3]) & 0xFFFFFFFF, m.read32(q[3] + 4) & 0xFFFFFFFF)
            if d ~= EQ.fiche then EQ.fiche = d EQ.suivi = (EQ.suivi or "") .. string.format(" pas %d fiche %s;", q[2], d) end
            if not ici or st ~= 7 then
              EQ.fin = string.format("fini au pas %d, meneur %d, local %d, joueur %.0f %.0f %.0f,%s", q[2], m.read32({multi.MENEUR}), m.read32(PL),
                f32(j + {D.POS}), f32(j + {D.POS} + 4), f32(j + {D.POS} + 8), EQ.suivi or "")
            end
          end
        end
        if pv < v0 and not ({PV_REELS} > 0 and mx ~= {PV_REELS}) then     -- sinon : le jeu a recalculé les PV au plus et rogné les PV
          local d = v0 - pv
          EQ.touche = EQ.n
          EQ.coups, EQ.total = EQ.coups + 1, EQ.total + d
          if EQ.n >= EQ.leve then EQ.pv = EQ.pv - d end
          if d > EQ.pire then EQ.pire = d EQ.gros[#EQ.gros + 1] = string.format("%d:%d:%x", EQ.n, d, GOL and GOL.vu and GOL.vu[0] or 0) end
        end
        if EQ.pv <= 0 then EQ.morts, EQ.pv, EQ.leve = EQ.morts + 1, EQ.mx, EQ.n + {A_TERRE}
        elseif EQ.pv < EQ.mx / 2 and EQ.n - EQ.dernier >= {SOIN} then EQ.soins, EQ.pv, EQ.dernier = EQ.soins + 1, EQ.mx, EQ.n end
        if m.read32(j + DR) & {D.MORT} ~= 0 then
          if not mort then
            EQ.vraies, mort = EQ.vraies + 1, true
            EQ.tue = (EQ.tue or "") .. string.format(" image %d, PV %d puis %d, phase %d;", EQ.n, v0, pv, m.read16(j + 0x30A))
          end
          v0 = pv
        else
          mort = false
          if {PV_REELS} > 0 and mx ~= {PV_REELS} then mx = {PV_REELS} m.write16(j + MX, mx) end
          m.write16(j + PV, mx) m.write16(j + {D.EDK}, 100) m.write16(j + {D.EDK_BONUS}, 100)
          v0 = mx
        end
      end
      if not VOIR then local avant = flycast_callbacks.vblank flycast_callbacks.vblank = function()
        local ok, e = pcall(VOIR)
        if not ok then EQ.faute = e end
        local j, la = m.read32(JO + 4 * (m.read32(PL) & 3)), nil
        if {str(LIBRE).lower()} and EQ.n - EQ.touche < {RECUL} and j >= 0x8C010000 and j < 0x8D000000 then
          la = {{}}
          for _, a in ipairs({{{D.POS}, {D.AVANT}}}) do for i = 0, 8, 4 do la[j + a + i] = m.read32(j + a + i) end end
        end
        avant()
        for a, x in pairs(la or {{}}) do m.write32(a, x & 0xFFFFFFFF) end
      end end
      VOIR = voir""")


def nom(p):
    return "ABCD"[CONSOLES.index(p)]


def coups(p, quoi, dire=False):
    """Relevé cumulé de cette console : par minute de présence, sur la vitesse normale du jeu (60 images par seconde)."""
    v = p.lua("""return EQ and table.concat({EQ.n, EQ.coups, EQ.total, EQ.pire, EQ.soins, EQ.morts, EQ.vraies, EQ.mx or 0}, " ")
      .. "|" .. table.concat(EQ.gros, " ") .. "|" .. (EQ.faute or "") .. "|" .. (EQ.tue or "")""")
    if not v:
        return
    n, gros, faute, tue = v.split("|")
    x = dict(zip(("images", "coups", "total", "pire", "soins", "morts", "vraies", "pv_max"), map(int, n.split())), gros=gros.split()[-4:])
    if faute:
        x["faute"] = faute
    if tue:
        x["tue"] = tue
    RELEVES[nom(p)] = dict(x, quoi=quoi)
    if dire:
        print("     coups reçus", nom(p), quoi, x, flush=True)


# --- Butin à plusieurs --------------------------------------------------------------------------------------------------------------------

def debout():
    return [p for p in CONSOLES if p.p.poll() is None]


def sacs(p):
    """{place: {numéro: contenu}} de tous les joueurs, vus par cette console."""
    r = {i: {} for i in range(4)}
    for o, n, t, q, _c, vt in B.titems(p):
        if t in (1, 2) and q in r:
            r[q][n] = B.lire_objet(p, o, vt)
    return r


def comparer(ps, avec_sacs):
    with ThreadPoolExecutor(4) as t:
        vus = list(t.map(lambda p: (p.r32(enligne.ETAGE), B.sol(p), B.titems(p)), ps))
        s, bs = B.serveur(ps[0])
        f = {}
        for p, (etage, tab, it) in zip(ps, vus):
            if d := B.differences(tab, s, (nom(p), "serveur")):
                f[f"sol {nom(p)}/serveur"] = d
            ici, au_sol = {n for e, n in tab if e == etage}, {n for _o, n, etat, _p, _c, _v in it if etat == 0}
            if au_sol ^ ici:
                f[f"fantômes {nom(p)}"] = dict(objet_sans_entree=[hex(n) for n in au_sol - ici], entree_sans_objet=[hex(n) for n in ici - au_sol])
        if avec_sacs:
            places = [p.r32(enligne.EMPLACEMENT) for p in ps]
            for p, v in zip(ps, t.map(sacs, ps)):
                for q, i in zip(ps, places):
                    if d := B.differences(v[i], bs[i][0], (nom(p), "serveur")):
                        f[f"sac de {nom(q)} vu par {nom(p)}"] = d
            for q, i in zip(ps, places):
                if (m := (B.argent(q), bs[i][1]))[0] != m[1]:
                    f[f"mésètas de {nom(q)}, console et serveur"] = m
    return f, len(s)


def accord(quoi, avec_sacs=False, essais=12):
    ps = debout()
    for k in range(essais):
        f, n = comparer(ps, avec_sacs)
        if not f:
            break
        ps[0].images(20)
    BUTIN.append(dict(quoi=quoi, consoles=len(ps), au_sol=n, sacs=avec_sacs, attente=20 * k, ecarts=f))
    print("BUTIN FAUTE" if f else "BUTIN OK", {a: b for a, b in BUTIN[-1].items() if a != "ecarts" or b}, flush=True)


def ramasser(quoi, etage, chacun=2):
    """Chaque console de l'étage prend des objets différents, l'une après l'autre ; puis les sacs sont comparés partout."""
    ps = [p for p in debout() if p.r32(enligne.ETAGE) == etage]
    for p in debout():
        if not getattr(p, "appel_pose", False):
            L.installer(p)
            p.appel_pose = True
    pris = []
    for _ in range(chacun):
        for p in ps:
            ici = [n for _o, n, _c in B.au_sol(p) if n not in [x[1] for x in pris]]
            if ici:
                pris.append((nom(p), ici[0], B.prendre(p, ici[0], 5)))
    print("BUTIN pris", [(q, hex(n), ok) for q, n, ok in pris], flush=True)
    accord(quoi + ", ramassé", avec_sacs=True)
    BUTIN[-1]["pris"] = [(q, ok) for q, _n, ok in pris]


# --- Comparaison des monstres -----------------------------------------------------------------------------------------------------------

def comparer_ultimate(comparer):
    """En Ultimate, le code d'origine (8C012E2C) ôte les six bits d'état du 6x0A et envoie chaque état une seule fois, en 6x9C. Il expire à
    l'heure de chaque console, et sa fin n'est jamais envoyée : ces bits peuvent différer, en épisode 1 aussi. Comptés, pas jugés. De même la
    réaction au dernier coup sur un monstre déjà mort des deux côtés, à dégâts égaux."""
    def f(a, b):
        n, eb = {}, []
        for x, y in zip(a["ennemis"], b["ennemis"]):
            d = x["drapeaux"] ^ y["drapeaux"]
            m = d & ETATS_U if U.DIFF == 3 else 0
            if m:
                n["état en Ultimate"] = n.get("état en Ultimate", 0) + 1
            if d & REACTION and x["drapeaux"] & y["drapeaux"] & D.MORT and x["degats"] == y["degats"]:
                m |= REACTION
                n["réaction d'un mort"] = n.get("réaction d'un mort", 0) + 1
            eb.append({**y, "drapeaux": y["drapeaux"] ^ m})
        if len(a["ennemis"]) == len(b["ennemis"]):
            b = {**b, "ennemis": eb}
        e, info = comparer(a, b)
        info["connus"].update(n)
        for k, v in n.items():
            CONNUS[k] = max(CONNUS.get(k, 0), v)
        return e, info
    return f


def coups_serveur(f):
    """{identifiant: [(total, drapeaux)]} des 6x0A reçus par le serveur, dans l'ordre. Le 6x0A porte aussi les drapeaux du monstre (+8)."""
    vus = {}
    for t in re.split(r"(?m)^(?=[A-Z] \d+ 20)", pathlib.Path(f).read_text(errors="replace")):
        if not re.match(r".*\[Commands\] Received from C-\d+.*command=(?:60|62|6C|6D|C9|CB) ", t):
            continue
        b = b"".join(bytes.fromhex(x.replace(" ", "")) for x in re.findall(r"(?m)^[0-9A-F]{4,8} \| ((?:[0-9A-F]{2} ){1,16})", t))
        i = 4
        while i + 4 <= len(b) and b[i + 1]:
            if b[i] == 0x0A and i + 12 <= len(b):
                e, _n, d, dr = struct.unpack_from("<HHHI", b, i + 2)
                vus.setdefault(e, []).append((d, dr))
            i += 4 * b[i + 1]
    return vus


def memes_drapeaux(ecarts, journal_serveur):
    """Coups croisés dont les drapeaux diffèrent aussi : si chaque côté a exactement le total et les drapeaux d'un des deux derniers 6x0A, seul
    le total reste à juger par la règle de quatre370."""
    lire, vus = lambda x: isinstance(x, tuple) and x[2]["degats"] != x[3]["degats"] and x[2]["drapeaux"] != x[3]["drapeaux"], None
    r = {}
    for paire, e in ecarts.items():
        l = []
        for x in e.get("ennemis", []):
            if lire(x):
                vus = coups_serveur(journal_serveur) if vus is None else vus
                if {(y["degats"], y["drapeaux"]) for y in x[2:4]} == set(vus.get(0x1000 + x[0], [])[-2:]):
                    x = (*x[:3], {**x[3], "drapeaux": x[2]["drapeaux"]}, *x[4:])
            l.append(x)
        r[paire] = {**e, "ennemis": l} if "ennemis" in e else e
    return r


def croises_arrivant(sans_croises):
    """La règle de quatre370 compte une seule console avec l'avant-dernier total. Un arrivant copie l'état du chef : si c'est lui qui l'a, ils sont
    deux. Même règle sans l'arrivant (le dernier de la liste), s'il a le total du chef et n'a encore jamais frappé ce monstre."""
    def f(ecarts, releves, journal_serveur):
        reste, vus = sans_croises(memes_drapeaux(ecarts, journal_serveur), releves, journal_serveur)
        if not reste or len(releves) < 3:
            return reste, vus
        r2, v2 = sans_croises(reste, releves[:-1], journal_serveur)
        env = croises463.messages(journal_serveur, 0)[0]
        for i in v2:
            n = int(i, 16)
            if releves[-1]["ennemis"][n - 0x1000]["degats"] != releves[0]["ennemis"][n - 0x1000]["degats"] or (len(releves), n) in {(c, e) for c, e, _d in env}:
                return reste, vus
        return r2, {**vus, **{i: [*x, "copié du chef"] for i, x in v2.items()}}
    return f


# --- Pose -------------------------------------------------------------------------------------------------------------------------------

def installer(banc, module, mode, boss):
    global PV_REELS, LIBRE, OLGA
    OLGA = boss == "olga"
    LIBRE = bool(boss)
    enligne.HARD = multi.HARD = U.DIFF
    ep2_enligne.boutons = U.boutons
    if boss in ("olga", "gryphon", None):                   # étages : un coup au-delà des PV normaux est mesuré, et l'essai continue
        PV_REELS = 30000
    niveau, objets, classe = C.niveau, C.objets, C.classe
    derniere = {}

    def classe_notee(f, n):
        derniere[id(f)] = n
        classe(f, n)

    def niveau_normal(f, n, **k):
        hp, dfp = FICHES[derniere[id(f)]]
        niveau(f, n, **dict(k, hp=hp, dfp=dfp))
        C.meseta(f, 5000)

    def objets_armes(f, liste):
        if boss in ("barba", "olga"):
            liste = [(objet(PISTOLET), b"", True), *liste[1:]]
        objets(f, [*liste, (objet(ARMURE), b"", True), (objet(BOUCLIER), b"", True)])
    C.classe, C.niveau, C.objets = classe_notee, niveau_normal, objets_armes
    lancer = Partie.__init__

    def partie(p, *a, **k):
        lancer(p, *a, **k)
        if k.get("serveur"):
            SERVEUR.append(p)
    Partie.__init__ = partie
    import quatre370 as Q
    preparer = Q.preparer

    def preparer_note(p, *a):
        preparer(p, *a)
        CONSOLES.append(p)                                  # A, puis B, C et D : l'ordre des arrivées
        surveiller(p)
    Q.preparer = preparer_note
    creer = ep2_enligne.creer_ep2

    def creer_mode(p):
        creer(p)
        if mode == "shared":
            SERVEUR[0].ordre("cc $dropmode shared", 1)
            p.images(60)
    Q.creer_ep2 = module.creer_ep2 = creer_mode
    aller = enligne.aller

    def aller_note(p, e, *a):
        enligne.apparu(p)                                   # avant l'écriture de l'étage : ailleurs, le jeu ne l'afficherait jamais
        p.w32(enligne.moi(p) + B.ETAGE_J, e)                # comme les téléporteurs : sans lui, le jeu ne repose pas les objets au sol (doc 570)
        aller(p, e, *a)
        DIFFS[nom(p)] = p.r32(visite.DIFF)
        if boss and mode == "client" and e:
            B.forcer_rares(p)
        if e:
            j = enligne.moi(p)
            print("     joueur", nom(p), "PV", p.lire(j + U.PV_MAX, 2)[0] | p.lire(j + U.PV_MAX, 2)[1] << 8, "stats", struct.unpack("<8H", p.lire(j + 0x1A0, 16)), flush=True)
    enligne.aller = aller_note
    D.comparer = comparer_ultimate(D.comparer)
    photo = Partie.photo
    if boss:
        faits = []

        def photo_boss(p, n, *a, **k):
            r = photo(p, n, *a, **k)
            if p in CONSOLES and n == "ensemble":
                for q in debout():
                    coups(q, "tous là", True)
                    q.lua(f"EQ.a_quatre = EQ.n")
            if n == "fin" and p in CONSOLES and not faits:
                faits.append(1)
                for q in debout():
                    q.images(300)                           # l'objet du boss naît à la fin de sa mort
                    coups(q, "fin", True)
                    if OLGA:
                        t = q.r32(q.r32(B.RT))
                        print("     rare d'Olga Flow", nom(q), q.lire(t + 4 * RT_OLGA, 4).hex(), "chef", q.r32(CHEF), flush=True)
                        print("     fin d'Olga Flow", nom(q), q.lua("return (EQ.fin or 'pas vue') .. ' ' .. (EQ.suivi or '')"), flush=True)
                accord("butin du boss")
                ramasser("butin du boss", debout()[0].r32(enligne.ETAGE))
            return r
        Partie.photo = photo_boss
        G = module.G
        if boss == "gol":
            tout_poser(G)
    else:
        def photo_panne(p, n, *a, **k):
            r = photo(p, n, *a, **k)
            if n == "panne" and p in CONSOLES:
                coups(p, "panne", True)
            return r
        Partie.photo = photo_panne
        Q.T.sans_mort_subite = sans_bombe(Q.T.sans_mort_subite)
        garde_coups()
        Q.sans_croises = croises_arrivant(Q.sans_croises)
        accord_banc = Q.Banc.accord

        def accord_et_butin(k, quoi, *a):
            r = accord_banc(k, quoi, *a)
            for q in debout():
                coups(q, quoi, quoi.endswith("consoles") or quoi in ("avant le départ du chef", "étage vidé"))
            accord(quoi)
            if quoi == f"{k.nb} consoles" or quoi == "étage vidé":
                ramasser(quoi, k.etage)
            return r
        Q.Banc.accord = accord_et_butin
        force = Q.force                                     # pendant une arrivée le banc met 400 : sans effet sur un monstre d'Ultimate
        Q.force = lambda p, atp: force(p, 800 if atp == 400 else atp)


def garde_coups():
    """Trois arrêts de suite avec des monstres vivants et aucun coup porté : l'état des joueurs est noté et l'essai s'arrête."""
    import temple359 as T
    vider, vides = T.vider_ici, [0]

    def vider_garde(ps, t, *a, **k):
        avant = [i for i, x in D.releve(ps[0])["vivants"].items() if not x["mort"]]
        n = vider(ps, t, *a, **k)
        apres = D.releve(ps[0])["vivants"]
        reste = [i for i in avant if i in apres and not apres[i]["mort"]]
        vides[0] = 0 if n or not reste else vides[0] + 1
        if vides[0] >= 3:
            for p in ps:
                j = enligne.moi(p)
                print("SANS EFFET", nom(p), "étage", p.r32(enligne.ETAGE), "phases", struct.unpack("<3h", p.lire(j + 0x30A, 6)), "drapeaux", hex(p.r32(j + D.DRAPEAUX)),
                      hex(p.r32(j + 0x350)), "apparition", p.lire(j + 0x5B8, 12).hex(), "position", struct.unpack("<3f", p.lire(j + D.POS, 12)),
                      "vue de conversation", p.r32(0x8C47FBA0), "restent", [hex(i) for i in reste], flush=True)
                p.photo("sans-effet")
            raise Panne("trois arrêts sans aucun coup porté")
        return n
    T.vider_ici = vider_garde


def sans_bombe(sans_gaz):
    """En Ultimate, la bombe des Mericarol est aussi une mort subite (doc 278 §3), puissance en +8 des mêmes réglages que le gaz (+4)."""
    def f(p):
        debut, vues = 0x8CFD0000, []
        m = p.lire(debut, 0x2F000)
        for k in range(0, len(m) - 16, 4):
            a, b, c, d = struct.unpack_from("<4I", m, k)
            if (b - a, c - a, d - a) == (36, 84, 116) and 0x8C010000 < a < 0x8D000000 and struct.unpack("<f", p.lire(d + 0x10, 4))[0] == 55:
                vues.append(struct.unpack("<2f", p.lire(d + 4, 8)))
                p.w32(d + 8, 0)
        if any(map(any, vues)):
            print("     mort subite du Mericarol retirée,", nom(p), "(gaz, bombe) :", vues, flush=True)
        return sans_gaz(p)
    return f


def tout_poser(G):
    """Jugement large et arrêt sur les vraies morts : après l'import du banc du boss, qui change G."""
    tranche = G.tranche

    def tranche_vue(p, *a, **k):
        r = tranche(p, *a, **k)
        coups(p, "combat")
        if RELEVES.get(nom(p), {}).get("vraies", 0) > 6:
            raise Panne(f"{nom(p)} meurt sans cesse : {RELEVES[nom(p)]}")
        return r
    G.tranche, G.juger = tranche_vue, U.juger_large(G, G.juger)


def option(v, n, defaut):
    if n not in v:
        return defaut
    i = v.index(n)
    x = v[i + 1]
    del v[i:i + 2]
    return x


def main():
    v = sys.argv[1:]
    U.DIFF, mode = int(option(v, "--diff", 3)), option(v, "--mode", "client")
    banc = v.pop(0)
    boss = v[v.index("--boss") + 1] if "--boss" in v else None
    if (banc == "boss371") != bool(boss):
        sys.exit("--boss va avec boss371")
    module = __import__(banc)
    installer(banc, module, mode, boss)
    if boss and boss != "gol":                              # boss371 importe ce banc plus tard ; ici d'abord, pour poser le reste par-dessus
        __import__(module.BANCS[boss])
        tout_poser(module.G)
    sys.argv = [banc, *v]
    debut = time.time()
    faute = module.main()
    if faute == 3:
        return 3
    ecarts = [x["quoi"] for x in BUTIN if x["ecarts"]]
    print("DIFFICULTÉ", DIFFS, "; butin :", len(BUTIN), "comparaisons,", max((x["au_sol"] for x in BUTIN), default=0), "objets au sol au plus, écarts", ecarts,
          "; pris", [x["pris"] for x in BUTIN if "pris" in x])
    print("CONNUS", CONNUS)
    for q, x in sorted(RELEVES.items()):
        mn = x["images"] / 3600
        print(f"ÉQUILIBRE {q} : {x['pv_max']} PV, {mn:.1f} min, {x['coups']} coups, {x['total'] / max(mn, 0.01):.0f} PV perdus par minute, pire {x['pire']},",
              f"soins {x['soins'] / max(mn, 0.01):.1f} par minute, morts simulées {x['morts']}, vraies {x['vraies']}", x["gros"], x.get("faute", ""))
    ok = not faute and not ecarts and BUTIN and set(DIFFS.values()) == {U.DIFF} and not any(x.get("faute") for x in RELEVES.values())
    (SERVEUR[0].d / "quatre444.json").write_text(json.dumps(dict(butin=BUTIN, releves=RELEVES, diff=DIFFS), indent=1, ensure_ascii=False, default=str))
    print("QUATRE444", "RÉUSSI" if ok else "RATÉ", f"{time.time() - debut:.0f} s")
    return not ok


if __name__ == "__main__":
    sys.exit(main())