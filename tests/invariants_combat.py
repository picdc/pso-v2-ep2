"""Invariants du combat et des personnages (phase 160, lot 2) : soins, dégâts, précision, états, techniques, niveaux.

Les vraies fonctions tournent sur deux combattants fabriqués (CIBLE, SOURCE) ou sur le joueur de pso-ram.bin. Sont
remplacés : les effets visuels et les sons (EFFETS), et PSOV2Encryption_next, qui rend un tirage choisi ; ses appels
sont comptés. Un tirage de plus ou de moins désynchronise le jeu en ligne."""
import itertools
import random
import struct

import essais as E
from banc import ARENA, en_flottant, flottant
from invariants import noms, regle

A = ARENA + 0x20000
CIBLE, SOURCE, STATS_C, STATS_S, SPHERE, ARME, DIVERS = (A + 0x1000 * i for i in range(7))
JOUEURS, DIFF, LOCAL, REGLES_BATAILLE, EN_QUETE, VER2 = 0x8C42D92C, 0x8C480EC0, 0x8C428D48, 0x8C42D95C, 0x8C4ED300, 0x8C2EE530
MODE_BATAILLE, EPREUVE = 0x8C42D820, 0x8C527F40
JEU = 0x10                                           # get_current_sequence : en jeu (0xF : tirages par rand)
ENNEMI, MORT, TOUCHE, GROS, RATE, INVINCIBLE, CACHE = 0x1234, 0x800, 0x200, 0x400, 0x100, 0x4000000, 0x2000000
MARQUE = 0x8000000                                   # sphère touchée par le jet de précision
EFFETS = ("TEffHit_create", "TEffClitical_create", "snd_play_se_at_pos", "TParticleCtrl_spawn_once_flags",
          "TParticleCtrl_spawn_counted_flags", "TLightFlash_ctor", "TEffFreeze_ctor", "TTecZondeEff_ctor2",
          "TObjAction_show_miss_text", "TObjAction_show_damage_number", "TObjAction_show_hp_text",
          "TObjAction_show_tp_text", "TObjAction_show_exp_text", "TObjAction_show_meseta_text",
          "send_update_entity_stat", "player_send_change_hp", "TParticleCtrl_set_owner_id", "TObjAction_send_state_update",
          "TObjAction_charge_photon_blast")
GENRE_ECLATS = {1: 0xF1, 2: 0xF2, 4: 0xE3, 8: 0x10D}  # particule d'un coup selon le genre de la cible
CHAMPS = {                                           # TObjAction, puis TObjPlayer
    "id": (0x20, "H"), "drap": (0x34, "I"), "x": (0x3C, "f"), "z": (0x44, "f"), "spheres": (0xDC, "I"), "n_spheres": (0xE0, "i"),
    "stats": (0x184, "I"), "pvmax": (0x198, "h"), "ptmax": (0x19A, "h"), "mat_pv": (0x19C, "h"), "mat_pt": (0x19E, "h"),
    "b_atp": (0x1A2, "h"), "b_ecart": (0x1A4, "h"), "b_evp": (0x1A6, "h"), "b_dfp": (0x1A8, "h"),
    "atp": (0x1AA, "h"), "ecart": (0x1AC, "h"), "evp": (0x1AE, "h"), "dfp": (0x1B0, "h"), "ata": (0x1B2, "h"), "lck": (0x1B4, "h"),
    "tueur": (0x1B6, "H"), "coups": (0x1B8, "I"),
    "a_feu": (0x1C0, "h"), "a_foudre": (0x1C2, "h"), "a_glace": (0x1C4, "h"), "a_ombre": (0x1C6, "h"), "a_lumiere": (0x1C8, "h"),
    "feu": (0x1CA, "h"), "foudre": (0x1CC, "h"), "glace": (0x1CE, "h"), "ombre": (0x1D0, "h"), "lumiere": (0x1D2, "h"),
    "genre": (0x2BC, "I"), "special": (0x302, "h"), "force": (0x304, "h"), "type": (0x308, "h"),
    "vx": (0x318, "f"), "vz": (0x320, "f"), "pv": (0x330, "h"), "pt": (0x332, "h"), "pk": (0x7B0, "i")}
for _i in range(5):                                  # états : durable, passager, attaque, défense, étourdissement
    CHAMPS |= {f"t{_i}": (0x2C0 + 12 * _i, "i"), f"m{_i}": (0x2C4 + 12 * _i, "f"), f"n{_i}": (0x2C8 + 12 * _i, "i")}
S7 = ("atp", "mst", "evp", "pv", "dfp", "ata", "lck")


def stats(atp=50, mst=0, evp=50, pv=100, dfp=50, ata=500, lck=10, esp=0, recul=10.0, niveau=0, exp=0, meseta=0):
    return struct.pack("<8hff3i", atp, mst, evp, pv, dfp, ata, lck, esp, 20.0, recul, niveau, exp, meseta)


class Scene:
    """Deux combattants ; tirage : valeur rendue par tous les tirages, dans [0 ; 1[."""

    def __init__(self, j):
        self.j, self.b = j, j.b
        self.hasard()

    def hasard(self, tirage=0.5, **faux):
        self.tirage = int(tirage * 65536) / 65536
        f = {"get_current_sequence": JEU, "PSOV2Encryption_next": int(tirage * 65536) << 16 | 0x7FFF}
        self.j.faux(f | dict.fromkeys(EFFETS, 0) | {"TParticleCtrl_spawn_once_flags": DIVERS + 0xE00} | faux)

    def entite(self, o, **c):
        st = STATS_C if o == CIBLE else STATS_S
        d = dict(id=ENNEMI if o == CIBLE else 0, spheres=SPHERE, n_spheres=1, stats=st, pvmax=1000, pv=1000, ptmax=100, pt=100,
                 b_atp=100, b_ecart=20, b_evp=200, b_dfp=100, ata=100, lck=10, type=0 if o == CIBLE else 1, tueur=0xFFFF)
        d |= c
        for k in ("atp", "ecart", "evp", "dfp"):     # valeurs de combat : celles de base, sauf demande
            d.setdefault(k, d["b_" + k])
        m = bytearray(0x1000)
        struct.pack_into("<I", m, 0x18, E.VT_DEFAUT)
        for k, v in d.items():
            struct.pack_into("<" + CHAMPS[k][1], m, CHAMPS[k][0], v)
        self.b.poke(o, m)

    def sphere(self, *l, pos=(0.0, 0.0, 0.0)):
        """[(drapeaux, défense)] : sphères de la cible."""
        self.b.poke(SPHERE, b"".join(struct.pack("<4f8xI3ff", 0, 0, 0, 5.0, f, *pos, d) for f, d in l))

    def duel(self, cible=None, source=None, spheres=((MARQUE, 0.0),), sc=None, ss=None):
        self.entite(CIBLE, **{"n_spheres": len(spheres)} | (cible or {}))
        self.entite(SOURCE, **(source or {}))
        self.sphere(*spheres)
        self.b.poke(STATS_C, stats(**(sc or {}))), self.b.poke(STATS_S, stats(**(ss or {})))

    def lire(self, champ, o=CIBLE):
        a, t = CHAMPS[champ]
        return struct.unpack("<" + t, self.b.peek(o + a, struct.calcsize(t)))[0]

    def ecrire(self, champ, v, o=CIBLE):
        a, t = CHAMPS[champ]
        self.b.poke(o + a, struct.pack("<" + t, v))

    def coup(self, k=1.0):
        x = self.j("TObjAction_take_physical_damage", CIBLE, SOURCE, fargs=[flottant(k)])
        return en_flottant(x.f[0]), x

    def attaque(self, genre, force, sphere=SPHERE, suite=False):
        """receive_attack : la structure Attack est sur la pile."""
        self.b.poke(E.SP, struct.pack("<if", genre, force))
        x = self.j("TObjAction_receive_attack", CIBLE, SOURCE, sphere, suite=suite)
        return en_flottant(x.f[0]), x


def lu(j, a, n):
    """Octets désignés par un pointeur que le jeu a rendu ; un pointeur fou est une faute, pas un arrêt."""
    try:
        return j.b.peek(a, n)
    except ValueError as e:
        j.fautes.append(str(e))
        return bytes(n)


def appels(x, nom):
    return [y[1:] for y in x.journal if y[0] == noms()[nom]]


def suivant(j, deja, *a):
    """Appel enchaîné ; le journal du banc s'allonge d'un appel à l'autre : ne garde que la fin."""
    x = j(*a, suite=True)
    n = len(x.journal)
    del x.journal[:deja]
    return x, n


def entiers(l):
    """Nombres affichés (3e argument, 16 bits)."""
    return [(y[2] + 0x8000 & 0xFFFF) - 0x8000 for y in l]


def eclats(x):
    return [y[1] for y in appels(x, "TParticleCtrl_spawn_once_flags")]


def ailleurs(j, x, point):
    """Effets d'un coup : tous au point touché, avec les mêmes réglages (les pointeurs mènent à la pile du jeu, encore lisible)."""
    for nom, k, regl in (("TEffHit_create", 0, None), ("TEffClitical_create", 0, None), ("TParticleCtrl_spawn_once_flags", 0, (0x40, 0x50)),
                         ("TObjAction_show_damage_number", 1, None), ("TObjAction_show_hp_text", 1, None), ("snd_play_se_at_pos", 1, None)):
        for y in appels(x, nom):
            if struct.unpack("<3f", lu(j, y[k], 12)) != point or regl and y[2] not in regl:
                return f"{nom} en {struct.unpack('<3f', lu(j, y[k], 12))}, réglage {y[2]:X}"
    return ""


def tirages(x):
    return len(appels(x, "PSOV2Encryption_next"))


def f32(x):
    return en_flottant(flottant(x))


def part(base, m):
    """(short)(base * m) du jeu, en simple précision."""
    return int(f32(base * m))


def proche(a, b, rel=1e-4, marge=0.01):
    return abs(a - b) <= marge + rel * abs(b)


# ---- précision -------------------------------------------------------------------------------------------------
@regle("PREC-1")
def precision_sens(j):
    """Croît avec l'ATA et le facteur, décroît avec l'ESQ ; un seul tirage, aucun si la cible est morte ou invincible."""
    s = Scene(j)

    def jet(ata, evp, k, t, drap=0):
        s.hasard(t)
        s.duel(dict(evp=evp, drap=drap), dict(ata=ata), [(0, 0.0)] * 3)
        x = j("TObjAction_roll_hit", CIBLE, SOURCE, 1, fargs=[flottant(k)])
        marques = [s.b.r32(SPHERE + 0x2C * i + 0x18) for i in range(3)]
        if x.r[0] not in (0, 1) or marques != [0, MARQUE * x.r[0], 0] or s.lire("coups") != x.r[0]:
            fautes.append(f"jet {ata}/{evp} : rend {x.r[0]}, marques {marques}")
        if s.lire("pv") != 1000 or bool(s.lire("drap") & RATE) != (not x.r[0] and not drap):
            fautes.append(f"jet {ata}/{evp}, drapeaux {drap:X} : PV changés ou raté mal noté")
        if drap and (x.r[0] or x.journal) or tirages(x) > 1:
            fautes.append(f"drapeaux {drap:X} : {tirages(x)} tirages, rend {x.r[0]}")
        return x.r[0]
    fautes = []
    for t in (0.0, 0.1, 0.35, 0.7, 0.999):
        for k in (0.5, 1.0, 1.69):
            for serie in ([jet(a, 150, k, t) for a in (-5, 0, 1, 31, 60, 90, 130, 200)], [jet(100, e, k, t) for e in (900, 500, 400, 200, 100, 0)]):
                if serie != sorted(serie):
                    yield f"tirage {t}, facteur {k} : {serie} n'est pas croissant"
        if not jet(200, 100, 1.0, t) or jet(10, 400, 1.0, t):
            yield f"tirage {t} : ATA 200 contre ESQ 100 doit toucher, 10 contre 400 rater"
        for d in (MORT, INVINCIBLE, MORT | INVINCIBLE):
            jet(200, 0, 1.0, t, d)
        yield from fautes
        fautes.clear()
    s.duel()
    if j("TObjAction_roll_hit", CIBLE, 0, 0, fargs=[flottant(1.0)]).r[0]:
        yield "sans attaquant : touche"


@regle("PREC-2")
def precision_formule(j):
    """Chance = (facteur x ATA - ESQ / 5) %, moins 0,2 % par unité de distance pour un tir."""
    s, rng = Scene(j), random.Random(1)
    for n in range(260):
        k, ata, evp = rng.choice((0.1, 0.35, 0.5, 0.7, 1.0, 1.3, 1.69)), rng.randrange(0, 250), rng.randrange(0, 600)
        dx, dz = (rng.uniform(-150, 150), rng.uniform(-150, 150)) if n % 2 else (0, 0)
        p = (k * ata - evp * 0.2) * 0.01 - (dx * dx + dz * dz) ** 0.5 * 0.002
        for t in {max(0.0, min(0.9999, p - 0.001)), max(0.0, min(0.9999, p + 0.001))}:
            if abs(t - p) < 0.0005 or abs(p) < 1e-4:
                continue
            s.hasard(t)
            s.duel(dict(evp=evp), dict(ata=ata, x=40 + dx if n % 4 == 1 else 9.0, z=dz - 30 if n % 4 == 1 else 9.0), [(0, 0.0)])
            s.sphere((0, 0.0), pos=(40.0, 8.0, -30.0))
            s.b.poke(DIVERS, struct.pack("<3f", 40 + dx, 5.0, dz - 30))
            if n % 2:                                # tir : depuis l'attaquant, ou depuis un point donné
                x = j("TObjAction_roll_hit_from_point", CIBLE, SOURCE, SPHERE, 0 if n % 4 == 1 else DIVERS, fargs=[flottant(k)])
                etat = s.lire("coups"), s.lire("tueur")
                if etat != ((2, 0) if x.r[0] else (0, 0xFFFF)) or len(appels(x, "TObjAction_show_miss_text")) == x.r[0]:
                    yield f"tir : drapeaux, attaquant {etat}, rend {x.r[0]}"
            else:
                x = j("TObjAction_roll_hit", CIBLE, SOURCE, 0, fargs=[flottant(k)])
            if x.r[0] != (t <= p) or tirages(x) != (p > 0) or s.b.r32(SPHERE + 0x18) != MARQUE * x.r[0] \
                    or bool(s.lire("drap") & RATE) == x.r[0]:
                yield f"ATA {ata}, ESQ {evp}, facteur {k}, distance {dx:.0f} {dz:.0f}, tirage {t:.4f} : rend {x.r[0]}, {tirages(x)} tirages"
    for drap, qui, sph, n in ((INVINCIBLE, SOURCE, SPHERE, 0), (0, 0, SPHERE, 0), (0, SOURCE, 0, 0), (MORT, SOURCE, SPHERE, 1)):
        s.hasard(0.0)                                # d'origine, le tir tire même sur une cible morte (pas roll_hit)
        s.duel(dict(drap=drap), dict(ata=200))
        x = j("TObjAction_roll_hit_from_point", CIBLE, qui, sph, 0, fargs=[flottant(1.0)])
        if (x.r[0], tirages(x)) != (n, n):
            yield f"tir, drapeaux {drap:X} : rend {x.r[0]}, {tirages(x)} tirages"


@regle("PREC-3")
def portee(j):
    """Une attaque de monstre ne vise que ce qui est dans sa portée et son angle."""
    s = Scene(j)
    for dz, dx, rayon, portee_, angle, tour, want in (
            (10, 0, 5, 20, 0x1000, 0, 1), (30, 0, 5, 20, 0x1000, 0, 0), (24, 0, 5, 20, 0x1000, 0, 1), (26, 0, 5, 20, 0x1000, 0, 0),
            (10, 10, 5, 20, 0x1FF0, 0, 0), (10, 10, 5, 20, 0x2010, 0, 1), (-10, 0, 5, 20, 0x1000, 0, 0), (-10, 0, 5, 20, 0x1000, 0x8000, 1),
            (0, 10, 5, 20, 0x100, 0x4000, 1), (0, -10, 5, 20, 0x100, 0x4000, 0), (0, -10, 5, 20, 0x100, 0xC000, 1)):
        s.hasard(0.0)
        s.duel(dict(x=dx, z=dz, evp=0), dict(ata=200), [(0, 0.0)])
        s.b.poke(SPHERE + 0xC, struct.pack("<f", rayon))
        s.b.w32(SOURCE + 0x33C, DIVERS), s.b.w32(SOURCE + 0x64, tour)
        s.b.poke(DIVERS, struct.pack("<4hfI", 0, 0, 0, 0, portee_, angle))
        r = j("TObjAction_find_hit_sphere", CIBLE, SOURCE, fargs=[flottant(1.0)]).r[0]
        if r != want:
            yield f"cible en {dx},{dz}, tour {tour:X}, portée {portee_}+{rayon}, angle {angle:X} : rend {r}"
        for n, want2 in ((2, want), (0, 0)):         # la première sphère atteinte est visée ; sans sphère, rien
            s.ecrire("n_spheres", n)
            x = j("TObjAction_find_hit_sphere", CIBLE, SOURCE, fargs=[flottant(1.0)])
            if x.r[0] != want2 or s.b.r32(SPHERE + 0x18) != MARQUE * want2:
                yield f"cible en {dx},{dz}, {n} sphères : rend {x.r[0]}"
    s.duel(dict(z=10.0, evp=0), dict(ata=200), [(0, 0.0)] * 3)
    s.b.w32(SOURCE + 0x33C, DIVERS)
    s.b.poke(DIVERS, struct.pack("<8xfI", 4.0, 0x1000))
    for i, (z, rayon) in enumerate(((30.0, 1.0), (2.0, 9.0), (-8.0, 5.0))):
        s.b.poke(SPHERE + 0x2C * i, struct.pack("<4f", 0, 0, z, rayon))
    for evp, want in ((0, 1), (1100, 0)):           # 2e sphère, et « MISS » sur elle si le jet rate
        s.ecrire("evp", evp)
        x = j("TObjAction_find_hit_sphere", CIBLE, SOURCE, fargs=[flottant(1.0)])
        l = [s.b.r32(SPHERE + 0x2C * i + 0x18) for i in range(3)]
        if x.r[0] != want or l != [0, MARQUE * want, 0] or len(appels(x, "TObjAction_show_miss_text")) == want:
            yield f"trois sphères, ESQ {evp} : rend {x.r[0]}, marques {l}"
        x = j("TObjAction_try_hit", CIBLE, SOURCE, 2, fargs=[flottant(1.0)])
        if x.r[0] != want or s.b.r32(SPHERE + 0x58 + 0x18) != MARQUE * want:
            yield f"jet direct, ESQ {evp} : rend {x.r[0]}"
    s.duel(dict(evp=0, spheres=0), dict(ata=200))
    s.b.w32(SOURCE + 0x33C, DIVERS)                  # sans sphères, d'origine : distance <= portée au carré
    for z, want in ((15.9, 1), (16.1, 0), (-5.0, 0)):
        s.ecrire("z", z)
        s.hasard(0.0, TObjAction_try_hit=1)
        r = j("TObjAction_find_hit_sphere", CIBLE, SOURCE, fargs=[flottant(1.0)]).r[0]
        if r != want:
            yield f"cible sans sphères à {z}, portée 4 : rend {r}"


# ---- dégâts physiques ------------------------------------------------------------------------------------------
def immunise(cible, source, pk=0):
    """Coup physique : les PV ne bougent que chez le client concerné (pas la cible distante, ni l'attaquant distant hors mode PK)."""
    return cible == 2 or source == 2 and not (cible == 1 and pk)


@regle("DEG-1")
def degats_bornes(j):
    """Dégâts jamais négatifs ; PV = PV - dégâts, au moins 0 ; mort exactement à 0 ; marques des sphères effacées."""
    s, rng = Scene(j), random.Random(2)
    for n in range(500):
        s.hasard(rng.choice((0.0, 0.02, 0.5, 0.999)))
        pvmax = rng.choice((1, 40, 1000, 9999))
        pv = rng.randint(1, pvmax)
        tc, ts = rng.choice((0, 0, 1, 1, 2, 3)), rng.choice((0, 1, 1, 2))
        sph = [(rng.choice((0, MARQUE, MARQUE | 6)), rng.choice((0.0, 5.0, 500.0))) for _ in range(rng.randrange(1, 5))]
        atp = rng.choice((0, 30, 200, 1000, 5000))
        drap, pk, g = rng.choice((0, 0, 0, CACHE, CACHE | INVINCIBLE)), rng.randrange(2) if ts == 2 else 0, rng.choice((1, 2, 4, 8))
        s.duel(dict(type=tc, id=ENNEMI if tc == 0 else tc, pv=pv, pvmax=pvmax, b_dfp=rng.choice((0, 100, 900)), drap=drap,
                    genre=g, feu=rng.randrange(-50, 150)),
               dict(type=ts, pk=pk, id=ENNEMI + 1 if ts == 0 else 0, b_atp=atp, b_ecart=rng.choice((0, 50)), lck=rng.choice((0, 10, 100)),
                    a_feu=rng.choice((0, 40))), sph)
        s.sphere(*sph, pos=(7.0, 8.0, 9.0))
        d, x = s.coup(rng.choice((0.5, 0.9, 1.7, 3.0)))
        apres, f = s.lire("pv"), s.lire("drap")
        want = pv if immunise(tc, ts, pk) else max(0, pv - int(d))
        qui = f"cible {tc} {pv}/{pvmax}, source {ts}, ATP {atp}, drapeaux {drap:X}"
        if not 0 <= d < 32768 or apres != want:
            yield f"{qui} : dégâts {d}, PV {apres}, attendu {want}"
        elif f != drap | ((RATE if d <= 0 else TOUCHE | (GROS if d > pvmax / 4 else 0)) | (MORT if apres == 0 else 0)):
            yield f"{qui} : dégâts {d}, PV {apres}, drapeaux {f:X}"
        envoi, jauge = len(appels(x, "TObjAction_send_state_update")), len(appels(x, "TObjAction_charge_photon_blast"))
        if (envoi, jauge) != (int(d > 0 and not immunise(tc, ts, pk)), int(d > 0 and tc == 1)):
            yield f"{qui} : {envoi} envois d'état, {jauge} charges de jauge"
        coups = len(appels(x, "TEffHit_create")) + len(appels(x, "TEffClitical_create"))
        if eclats(x) != [GENRE_ECLATS[g]] * coups or len(appels(x, "snd_play_se_at_pos")) != len(appels(x, "TEffClitical_create")) or drap and coups:
            yield f"{qui} : {coups} coups, particules {eclats(x)}"
        if a := ailleurs(j, x, (7.0, 8.0, 9.0)):
            yield f"{qui} : {a}"
        if any(s.b.r32(SPHERE + 0x2C * i + 0x18) != m & ~MARQUE for i, (m, _d) in enumerate(sph)):
            yield f"{qui} : marques des sphères non effacées"
        if d > 0 and not any(m & MARQUE for m, _d in sph):
            yield f"{qui} : dégâts sans sphère touchée"
        if s.lire("tueur") != (ENNEMI + 1 if ts == 0 else 0) or s.lire("pv", SOURCE) != 1000:
            yield f"{qui} : dernier attaquant {s.lire('tueur'):X}"


@regle("DEG-2")
def degats_refuses(j):
    """Cible morte ou invincible, attaquant absent ou sans identité : 0, aucun tirage, rien ne change."""
    s = Scene(j)
    s.hasard(0.0)
    for drap, ident in ((MORT, 0), (INVINCIBLE, 0), (MORT | CACHE, 0), (MORT | INVINCIBLE, 0), (0, 0xFFFF), (0, None)):
        s.duel(dict(drap=drap), dict(id=ident or 0, b_atp=5000))
        avant = s.b.peek(CIBLE, 0x350)
        x = j("TObjAction_take_physical_damage", CIBLE, SOURCE if ident is not None else 0, fargs=[flottant(1.0)])
        if en_flottant(x.f[0]) != 0 or tirages(x) or s.b.peek(CIBLE, 0x350) != avant:
            yield f"drapeaux {drap:X}, attaquant {ident} : {en_flottant(x.f[0])}, {tirages(x)} tirages, ou cible changée"
        if len(appels(x, "TObjAction_show_miss_text")) != (drap == INVINCIBLE):
            yield f"drapeaux {drap:X} : texte raté"
    for qui, nom in ((2, 0), (1, 1), (3, 1)):        # TObjPlayer : un joueur distant calcule ses dégâts chez lui
        s.duel(dict(type=qui, id=qui), dict(type=0, id=ENNEMI, b_atp=900))
        x = j("TObjPlayer_take_physical_damage", CIBLE, SOURCE, fargs=[flottant(1.0)])
        if (en_flottant(x.f[0]) > 0) != nom or (s.lire("pv") < 1000) != nom:
            yield f"joueur de type {qui} : {en_flottant(x.f[0])}"


@regle("DEG-3")
def critique(j):
    """Critique : x1,5, si tirage x 200 <= min(chance, 100) ; x 500 en Ultimate pour un joueur."""
    s = Scene(j)
    for dif, qui, lck in itertools.product((0, 2, 3), (0, ENNEMI + 1), (0, 1, 30, 99, 100, 101, 9999)):
        seuil = min(lck, 100) / (500 if dif == 3 and qui == 0 else 200)
        l = {}
        for t in {0.0, max(0.0, seuil - 2e-4), min(0.9999, seuil + 2e-4), 0.9999}:
            s.hasard(t)
            s.b.w32(DIFF, dif)
            s.duel(dict(pv=9999, pvmax=9999, genre=1), dict(id=qui, type=int(qui == 0), lck=lck, b_atp=1000, b_ecart=0))
            d, x = s.coup()
            l[t <= seuil] = d
            if (len(appels(x, "TEffClitical_create")), len(appels(x, "TEffHit_create"))) != ((1, 0) if t <= seuil else (0, 1)):
                yield f"difficulté {dif}, attaquant {qui:X}, chance {lck}, tirage {t:.4f} : critique {t > seuil}"
        if not proche(l[True], 1.5 * l[False]):
            yield f"critique {l[True]}, normal {l[False]}"


@regle("DEG-4")
def degats_formule(j):
    """(ATP + tirage x écart + éléments) / 5 - DEF / 5 - sphère, x facteur ; bonus de l'arme contre le genre de la cible."""
    s, rng = Scene(j), random.Random(3)
    el = ("feu", "foudre", "glace", "ombre", "lumiere")
    for n in range(250):
        t, genre, k = rng.choice((0.3, 0.6, 0.95)), rng.choice((0, 1, 2, 4, 8, 3)), rng.choice((0.5, 0.9, 1.7))
        s.hasard(t)
        res, add = [rng.randrange(0, 101) for _ in el], [rng.choice((0, 0, 30, 80)) for _ in el]
        bonus = [(rng.randrange(0, 6), rng.randrange(-30, 60)) for _ in range(3)]
        atp, ecart, dfp, sph = rng.randrange(0, 1500), rng.randrange(0, 200), rng.randrange(0, 800), rng.choice((0.0, 12.0))
        s.duel(dict(pv=9999, pvmax=9999, genre=genre, b_dfp=dfp, **dict(zip(el, res))),
               dict(b_atp=atp, b_ecart=ecart, lck=0, **{"a_" + e: v for e, v in zip(el, add)}), [(MARQUE, sph), (0, 0.0), (MARQUE, 0.0)])
        s.b.poke(SOURCE + 0x2FC, b"".join(struct.pack("<Bb", *b) for b in bonus))
        want = (atp + ecart * s.tirage) * 0.2
        for g, pct in bonus:
            if g and {1: 1, 2: 2, 3: 4, 4: 8}.get(g) == genre:
                want *= 1 + pct / 100
        want += sum(a * (100 - r) / 100 for a, r in zip(add, res))
        want = [max(0.0, want - dfp * 0.2 - f) * k for f in (sph, 0.0)]
        d, x = s.coup(k)
        vus = entiers(appels(x, "TObjAction_show_damage_number"))
        if not proche(d, sum(want)) or len(vus) != 2 or any(abs(a - b) > 1 for a, b in zip(vus, want)):
            yield f"ATP {atp}+{ecart}, DEF {dfp}, genre {genre}, bonus {bonus} : {d}, affiché {vus}, attendu {want}"


@regle("RECUL-1")
def recul(j):
    """Le recul éloigne de l'attaquant, de (20 - résistance), jamais négatif ; rien pour un joueur distant ou un invincible."""
    s = Scene(j)
    for (dx, dz), r, typ, drap in itertools.product(((3, 4), (-30, 40), (0, -9), (0, 0)), (0.0, 5.0, 10.0, 20.0, 35.0), (0, 1, 2), (0, INVINCIBLE)):
        s.duel(dict(x=dx, z=dz, type=typ, drap=drap, vx=99, vz=99), dict(x=0, z=0), sc=dict(recul=r))
        j("TObjAction_apply_knockback", CIBLE, SOURCE)
        n = (dx * dx + dz * dz) ** 0.5
        v = max(0.0, 20 - r) / n if n else 0
        want = (99, 99) if typ == 2 or drap else (dx * v, dz * v)
        got = s.lire("vx"), s.lire("vz")
        if not all(proche(a, b, 1e-3) for a, b in zip(got, want)):
            yield f"de {dx},{dz}, résistance {r}, type {typ}, drapeaux {drap:X} : {got}, attendu {want}"


# ---- attaques typées : éléments, soin, états -------------------------------------------------------------------
ELEMENTS = {1: "feu", 2: "glace", 3: "foudre", 4: "lumiere", 19: "glace"}
BENIN = (6, 7, 8, 9, 10)                             # soin, Anti, Reverser, Shifta, Deband : passent toujours


@regle("ELEM-1")
def elements(j):
    """Dégâts d'élément = (puissance + TEC / 2) x (100 - résistance) / 500 : décroissants, 0 à 100."""
    s = Scene(j)
    for genre, champ in [(0, None), *ELEMENTS.items()]:
        for force, mst in ((0.0, 0), (-50.0, 0), (300.0, 0), (300.0, 500), (300.0, -40), (2200.0, 900)):
            avant = None
            for res in (-100, -20, 0, 1, 25, 50, 99, 100):
                s.hasard(0.99)
                s.duel(dict(pv=5000, pvmax=5000, **{champ: res} if champ else {}), ss=dict(mst=mst))
                d, x = s.attaque(genre, force)
                want = (max(0, force) + max(0, mst) / 2) * (100 - res if champ else 100) / 500
                if not proche(d, want) or s.lire("pv") != max(0, 5000 - int(d)) or champ and res == 100 and d != 0:
                    yield f"attaque {genre}, puissance {force}, TEC {mst}, résistance {res} : {d}, attendu {want}, PV {s.lire('pv')}"
                if champ and avant is not None and d > avant:
                    yield f"attaque {genre} : la résistance {res} augmente les dégâts"
                if s.lire("drap") != TOUCHE | (MORT if s.lire("pv") == 0 else 0) or s.lire("coups") != 4 or s.lire("tueur"):
                    yield f"attaque {genre} : drapeaux {s.lire('drap'):X}"
                avant = d
            s.duel(dict(pv=777, pvmax=5000, **{champ: 130} if champ else {}))
            d, _x = s.attaque(genre, 300.0)          # d'origine : au-delà de 100, dégâts négatifs rendus, mais PV inchangés
            if champ and s.lire("pv") != 777:
                yield f"attaque {genre}, résistance 130 : PV {s.lire('pv')}"
        for g, cache in itertools.product((0, 1, 2, 4, 8), (0, CACHE)):
            s.duel(dict(pv=5000, pvmax=5000, genre=g, drap=cache))
            s.sphere((0, 0.0), pos=(7.0, 8.0, 9.0)), s.b.poke(CIBLE + 0x324, struct.pack("<3f", 1, 2, 3))
            x = s.attaque(genre, 300.0, 0)[1]        # sans sphère : au centre de la cible
            if a := ailleurs(j, x, (1.0, 2.0, 3.0)):
                yield f"attaque {genre} sans sphère : {a}"
            d, x = s.attaque(genre, 300.0)
            if a := ailleurs(j, x, (7.0, 8.0, 9.0)):
                yield f"attaque {genre} : {a}"
            want = [] if cache else [0xB9, 0xBA] * (genre == 3) + ([GENRE_ECLATS[g]] if g else [])
            vus = entiers(appels(x, "TObjAction_show_damage_number")), len(appels(x, "TEffHit_create"))
            if eclats(x) != want or vus != (([], 0) if cache else ([int(d)], int(genre != 3))):
                yield f"attaque {genre} sur un genre {g} : particules {eclats(x)}, affichage {vus}"
        for typ, drap, want in ((0, 0x10000000, 4940), (1, 0x10000000, 4940), (2, 0x10000000, 5000), (2, 0, 5000)):
            s.duel(dict(pv=5000, pvmax=5000, type=typ, id=typ or ENNEMI, drap=drap))
            d, x = s.attaque(genre, 300.0)           # ce drapeau ôte les dégâts d'une cible distante, pas la valeur rendue
            if s.lire("pv") != want or s.lire("coups") != (4 if typ != 2 or not drap else 0):
                yield f"attaque {genre}, drapeaux {drap:X}, type {typ} : {s.lire('pv')} PV"
        s.duel(dict(pv=5000, pvmax=5000), dict(id=0x4001))  # piège : sans TEC
        s.b.poke(STATS_S, stats(mst=900))
        if not proche(s.attaque(genre, 300.0)[0], 60.0):
            yield f"attaque {genre} d'un objet : la TEC compte"


@regle("ELEM-2")
def attaques_bornes(j):
    """Toute attaque (types -1 à 22), sur toute cible : 0 <= PV <= max ; mort si et seulement si 0 PV ; tirages fixes."""
    s, rng = Scene(j), random.Random(4)
    for genre in range(-1, 23):
        for n in range(40):
            s.hasard(rng.choice((0.0, 0.03, 0.3, 0.999)))
            dif, boss = rng.randrange(4), rng.randrange(2)
            s.b.w32(DIFF, dif)
            s.hasard(s.tirage, is_boss_area=boss)
            pvmax = rng.choice((1, 300, 9999))
            pv, tc, ts = rng.randint(1, pvmax), rng.choice((0, 0, 1, 2, 3)), rng.choice((0, 1, 2))
            ident = {0: ENNEMI + 1, 1: 0, 2: 2}[ts]
            drap = rng.choice((0, 0, 0, CACHE, INVINCIBLE, MORT, 0x10000000))
            if drap == MORT:
                pv = 0
            pk = ts == 2 and rng.randrange(2)
            s.duel(dict(type=tc, id=tc or ENNEMI, pv=pv, pvmax=pvmax, drap=drap, genre=rng.choice((1, 2, 4, 8)),
                        **{e: rng.randrange(-30, 101) for e in ELEMENTS.values()}, ombre=rng.randrange(0, 60)),
                   dict(type=ts, id=ident, pk=pk), [(rng.choice((0, 0, 0, 0x100, 0x4000000)), 0.0)], ss=dict(mst=rng.choice((0, 400))))
            sph, force = rng.choice((0, SPHERE)), rng.choice((-5.0, 0.0, 30.0, 400.0, 9000.0))
            s.b.poke(SPHERE + 0x1C, struct.pack("<3f", 7, 8, 9)), s.b.poke(CIBLE + 0x324, struct.pack("<3f", 1, 2, 3))
            s.point = (7.0, 8.0, 9.0) if sph else (1.0, 2.0, 3.0)
            d, x = s.attaque(genre, force, sph)
            force = max(0.0, force)
            apres, f = s.lire("pv"), s.lire("drap")
            qui = f"attaque {genre}, cible {tc} {pv}/{pvmax} {drap:X}, source {ts}, difficulté {dif}"
            if not 0 <= apres <= pvmax or (f & MORT != 0) != (apres == 0) and genre != 8:
                yield f"{qui} : PV {apres}, drapeaux {f:X}"
            intouchable = drap == INVINCIBLE or sph and s.b.r32(SPHERE + 0x18)
            mort = drap == MORT and genre != 8
            if (mort or intouchable and genre not in (*BENIN, 20)) and (apres != pv or f != drap or tirages(x) or d):
                yield f"{qui} : cible morte ou intouchable changée"
            if genre != 6 and genre != 8 and apres > pv or genre == 6 and apres < pv:
                yield f"{qui} : PV {pv} -> {apres}"
            if tc == 2 and genre not in BENIN and apres != pv:
                yield f"{qui} : PV d'un joueur distant changés"
            if ts == 2 and not (pk and tc in (1, 3)) and genre not in BENIN and apres != pv:
                yield f"{qui} : PV changés par un joueur distant"
            if not mort and not (intouchable and genre not in (*BENIN, 20)):
                prive = genre not in BENIN if tc == 2 else ts == 2 and (tc == 0 or not pk and genre not in BENIN)
                envoi, jauge = len(appels(x, "TObjAction_send_state_update")), len(appels(x, "TObjAction_charge_photon_blast"))
                if (envoi, jauge) != (int(not prive), int(tc == 1)):
                    yield f"{qui}, PK {pk} : {envoi} envois d'état, {jauge} charges de jauge"
                aura = {9: 0x1FB, 10: 0x1FC, 11: 0x1FD, 12: 0x1FE}.get(genre)
                if aura and eclats(x) != ([] if drap & CACHE else [aura]):
                    yield f"{qui} : particules {eclats(x)}"
                if a := genre not in (2, 3, 15, 16, 17, 18) and ailleurs(j, x, s.point):    # états : au centre, voir ETAT-1
                    yield f"{qui} : {a}"
                if aura:
                    i = 2 + (genre in (10, 12))
                    if (s.lire(f"t{i}"), s.lire(f"n{i}")) != (genre, (int(force) * 10 + 40) * 30) or len(appels(x, "TParticleCtrl_set_owner_id")) != (not drap & CACHE):
                        yield f"{qui} : état {s.lire(f't{i}')}, durée {s.lire(f'n{i}')}"
                if genre == 8 and (dif == 3) != (apres == 1) and pv > 1 and pvmax > 1:
                    yield f"{qui} : Reverser laisse {apres} PV"
            elif not mort and entiers(appels(x, "TObjAction_show_damage_number")) != [0]:
                yield f"{qui} : pas de 0 affiché"
            if tirages(x) > (genre in (2, 3, 5)):
                yield f"{qui} : {tirages(x)} tirages"
    for ident in (0xFFFF, None):                     # attaquant sans identité, ou absent
        s.hasard(0.0)
        s.duel(source=dict(id=ident or 0))
        s.b.poke(E.SP, struct.pack("<if", 1, 300.0))
        x = j("TObjAction_receive_attack", CIBLE, SOURCE if ident else 0, SPHERE)
        if x.f[0] or x.journal or s.lire("pv") != 1000:
            yield f"attaquant {ident} : {en_flottant(x.f[0])}, {s.lire('pv')} PV"


@regle("SOIN-1")
def soin(j):
    """Resta rend puissance + TEC, au plus jusqu'au maximum ; un mort n'est pas soigné ; les dégâts rendus sont nuls."""
    s = Scene(j)
    for pv, force, mst, typ in itertools.product((0, 1, 500, 999, 1000), (0.0, -5.0, 75.0, 600.0, 2000.0), (-10, 0, 300), (0, 1, 2)):
        s.duel(dict(pv=pv, type=typ, id=typ or ENNEMI, drap=0 if pv else MORT), ss=dict(mst=mst))
        d, x = s.attaque(6, force)
        want = min(1000, pv + int(max(0, force)) + max(0, mst)) if pv else 0
        textes = [y[2:] for y in appels(x, "TObjAction_show_hp_text")]
        if s.lire("pv") != want or d or tirages(x) or s.lire("drap") != (0 if pv else MORT) \
                or textes != ([(0, int(max(0, force)) + max(0, mst))] if pv else []):
            yield f"{pv} PV, soin {force}, TEC {mst} : {s.lire('pv')}, attendu {want}"


@regle("ELEM-3")
def chances_elements(j):
    """Glace : gel, 12,5 % puis plus avec la puissance, 40 % au plus (20 % en Ultimate) ; foudre : choc 1/15 (2,5 %)."""
    s = Scene(j)
    for dif, (genre, force, p) in itertools.product((0, 3), (
            (2, 0.0, .125), (2, 250.0, .125), (2, 330.0, .175), (2, 490.0, .275), (2, 690.0, .4), (2, 9000.0, .4), (3, 0.0, 1 / 15), (3, 9000.0, 1 / 15))):
        p = (min(p, 0.2) if genre == 2 else 0.025) if dif == 3 else p
        for t, (typ, ident) in itertools.product((0.0, p - 3e-4, p + 3e-4, 0.999), ((0, 0), (0, 1), (1, 1), (0, ENNEMI + 1))):
            s.hasard(t)
            s.b.w32(DIFF, dif)
            s.duel(dict(type=typ, id=2 if typ else ENNEMI, genre=4, pv=9999, pvmax=9999), dict(id=ident, type=1 if ident == 0 else 2 if ident < 9 else 0))
            _d, x = s.attaque(genre, force)
            joue = typ == 1 or ident == 0            # seul le client qui touche, ou le joueur touché, tire
            want = {2: 0x20, 3: 4}[genre] if joue and t < p else 0
            if s.lire("drap") & 0x3F != want or tirages(x) != joue:
                yield f"attaque {genre}, puissance {force}, difficulté {dif}, tirage {t:.4f}, source {ident:X} : états {s.lire('drap') & 0x3F:X}, {tirages(x)} tirages"


@regle("MEGID-1")
def megid(j):
    """Megid : mort si tirage < (puissance - résistance aux ténèbres) % ; jamais chez un boss, sauf joueur en Ultimate."""
    s = Scene(j)
    for (force, res), boss, dif, src in itertools.product(((45.0, 0), (100.0, 30), (30.0, 60), (100.0, 100), (200.0, 0)), (0, 1), (0, 3), (0, ENNEMI + 1)):
        p = (force - res) / 100
        for t in {0.0, min(0.999, max(0.0, p - 5e-4)), min(0.999, max(0.0, p + 5e-4)), 0.999}:
            s.hasard(t, is_boss_area=boss)
            s.b.w32(DIFF, dif)
            s.duel(dict(ombre=res), dict(id=src, type=int(src == 0)))
            _d, x = s.attaque(5, force)
            permis = not boss or dif == 3 and src >= 0x1000
            if len(appels(x, "TEffHit_create")) != permis or ailleurs(j, x, (0.0, 0.0, 0.0)):
                yield f"Megid, boss {boss} : {len(appels(x, 'TEffHit_create'))} impacts"
            s.duel(dict(ombre=res, drap=CACHE), dict(id=src, type=int(src == 0)))
            if appels(s.attaque(5, force)[1], "TEffHit_create"):
                yield "Megid sur une cible cachée : impact visible"
            s.duel(dict(ombre=res), dict(id=src, type=int(src == 0)))
            _d, x = s.attaque(5, force)
            tue = permis and t < p
            if (s.lire("pv"), s.lire("drap"), tirages(x)) != ((0, 0xA00, 1) if tue else (1000, 0, int(permis))):
                yield f"Megid {force} contre {res}, boss {boss}, difficulté {dif}, tirage {t:.4f} : {s.lire('pv')} PV, {tirages(x)} tirages"


# ---- états -----------------------------------------------------------------------------------------------------
INFLIGER = {"poison": (0, 15, 1), "paralysis": (0, 16, 2), "slow": (1, 17, 8), "confusion": (1, 18, 0x10), "freeze": (1, 2, 0x20), "shock": (1, 3, 4)}
SIGNES = {"poison": ([37], [11]), "paralysis": ([38], [12]), "slow": ([39], [13]), "confusion": ([36], [14]), "freeze": ([], [15]), "shock": ([33], [16])}
TYPE_DE = {1: 15, 2: 16, 4: 3, 8: 17, 0x10: 18, 0x20: 2}


def bien_places(x):
    """Particules au centre de la cible, sons à sa position."""
    return all(y[0] == CIBLE + 0x324 and y[2] == 0x50 for y in appels(x, "TParticleCtrl_spawn_once_flags")) and \
        all(y[1:] == (CIBLE + 0x3C, 0, 0) for y in appels(x, "snd_play_se_at_pos"))


def coherence(s, qui):
    """Un état au plus par famille ; chaque stat = base + part de ses états, exactement."""
    f = s.lire("drap")
    for masque, i in ((3, 0), (0x3C, 1)):
        b, t = f & masque, s.lire(f"t{i}")
        if b & (b - 1) or TYPE_DE.get(b, 0) != t:
            yield f"{qui} : drapeaux {f:X}, état {t}"
    for champ, l in (("evp", (0, 1)), ("atp", (2,)), ("ecart", (2,)), ("dfp", (3,))):
        base = s.lire("b_" + champ)
        want = base + sum(part(base, s.lire(f"m{i}")) for i in l)
        if s.lire(champ) != want:
            yield f"{qui} : {champ} {s.lire(champ)} au lieu de {want} (base {base})"


@regle("ETAT-1")
def etats_un_par_un(j):
    """Chaque état : qui peut l'avoir, sa durée, sa baisse d'ESQ ; à la fin tout est rendu."""
    s = Scene(j)
    s.hasard()
    for (nom, (i, typ, bit)), (ident, genre), evp in itertools.product(
            INFLIGER.items(), ((0, 1), (0, 4), (ENNEMI, 1), (ENNEMI, 4), (0x1000, 1)), (0, 7, 333, 900)):
        joueur, machine = ident < 0x1000, genre == 4
        permis = {"poison": joueur and not machine, "paralysis": not machine, "slow": ident <= 0x1000, "shock": machine}.get(nom, True)
        s.duel(dict(id=ident, genre=genre, b_evp=evp, type=int(joueur)))
        avant = s.b.peek(CIBLE, 0x350)
        j("TObjAction_inflict_" + nom, CIBLE, 0)
        qui = f"{nom} sur {ident:X} genre {genre}, ESQ {evp}"
        if not permis:
            if s.b.peek(CIBLE, 0x350) != avant:
                yield f"{qui} : aurait dû être refusé"
            continue
        yield from coherence(s, qui)
        s.ecrire("drap", CACHE)
        x = j("TObjAction_inflict_" + nom, CIBLE, 0)
        if x.journal or s.lire("drap") != CACHE | bit:
            yield f"{qui}, caché : effet visible, ou drapeaux {s.lire('drap'):X}"
        s.ecrire("drap", 0)
        x = j("TObjAction_inflict_" + nom, CIBLE, 0)
        glace = [y[1:] for y in appels(x, "TEffFreeze_ctor")]
        if eclats(x) != [38 if nom == "freeze" else SIGNES[nom][0][0]] or not bien_places(x) or glace != [(CIBLE, SPHERE, 150)] * (nom == "freeze"):
            yield f"{qui} : particules {eclats(x)}, glace {glace}"
        if nom in ("freeze", "paralysis", "shock"):  # immunités ; un gel en cours n'est pas renouvelé
            for drap, n, refus in ((0x8000, 0, nom == "freeze"), (0x1000000, 0, nom != "freeze"), (0x20, 5, nom == "freeze"), (0x20, 0, 0)):
                s.ecrire("drap", drap), s.ecrire("n1", n)
                j("TObjAction_inflict_" + nom, CIBLE, SPHERE)
                if (s.lire("evp"), s.lire("drap")) != (evp, drap) and refus or not refus and not s.lire("drap") & bit:
                    yield f"{qui}, drapeaux {drap:X}, {n} images : {s.lire('drap'):X}"
            s.ecrire("drap", 0), s.ecrire("n1", 0)
            j("TObjAction_inflict_" + nom, CIBLE, 0)
        baisse = {"paralysis": -.15, "shock": -.15}.get(nom, 0) * (not joueur) + (-.3 if nom == "freeze" else 0)
        duree = {"poison": 45, "paralysis": 0 if joueur else 210, "slow": 210, "confusion": 300, "freeze": 150, "shock": 210}[nom]
        if (s.lire("drap"), s.lire(f"t{i}"), s.lire(f"n{i}"), s.lire("evp")) != (bit, typ, duree, evp + part(evp, baisse)):
            yield f"{qui} : drapeaux {s.lire('drap'):X}, durée {s.lire(f'n{i}')}, ESQ {s.lire('evp')}"
        n, vus, deja = 0, 0, len(x.journal)
        while n < 400:
            x, deja = suivant(j, deja, "TObjAction_update_" + nom, CIBLE)
            l = eclats(x), [y[0] for y in appels(x, "snd_play_se_at_pos")], [y[1] for y in appels(x, "TParticleCtrl_set_owner_id")]
            if any(l):
                vus += 1
                if l != SIGNES[nom] + ([ident] * (nom != "freeze"),) or not bien_places(x):
                    yield f"{qui}, image {n} : particules et sons {l}"
            if not x.r[0]:
                break
            n += 1
        sans_fin = joueur and nom in ("poison", "paralysis") or ident == 0x1000 and nom == "slow"
        periodes = n // 45 + (nom == "paralysis" and joueur) if nom != "slow" or ident < 0x1000 else 0
        if vus != periodes:                          # rappel visuel toutes les 45 images
            yield f"{qui} : {vus} rappels en {n} images"
        if sans_fin:                                 # d'origine : poison et paralysie d'un joueur durent jusqu'au remède
            if nom == "slow" and n or nom != "slow" and n != 400 or not s.lire("drap") & bit:
                yield f"{qui} : {n} images, drapeaux {s.lire('drap'):X}"
            continue
        if n != duree - 1 or s.lire("drap") or s.lire("evp") != evp or any(s.b.peek(CIBLE + 0x2C0 + 12 * i, 12)):
            yield f"{qui} : fini après {n} images, drapeaux {s.lire('drap'):X}, ESQ {s.lire('evp')}"


@regle("ETAT-2")
def etats_melanges(j):
    """Suites d'états, de remèdes et d'images tirées au hasard : jamais de baisse oubliée ni comptée deux fois."""
    rng = random.Random(5)
    ops = [("inflict_" + n, 0) for n in INFLIGER] * 3 + [("update_" + n, 0) for n in INFLIGER] + [
        ("update_attack_status", 0), ("update_defense_status", 0), ("cure_poison", 0), ("cure_paralysis", 0),
        ("apply_attack_status", 9), ("apply_attack_status", 11), ("apply_defense_status", 10), ("apply_defense_status", 12)] * 2 + [
        ("clear_status_effects", 0), ("reset_all_status", 0)]
    for g in range(80):
        s = Scene(j)
        s.hasard()
        ident = (0, ENNEMI)[g % 2]
        s.duel(dict(id=ident, genre=(1, 4)[g // 2 % 2], type=1 - g % 2, b_evp=rng.randrange(1, 900), b_atp=rng.randrange(1, 1400),
                    b_ecart=rng.randrange(0, 200), b_dfp=rng.randrange(1, 700)))
        suite = []
        for k in range(30):
            nom, typ = rng.choice(ops)
            suite.append(nom)
            s.b.poke(E.SP, struct.pack("<if", typ, float(rng.randrange(0, 33))))
            if nom.startswith("update") and rng.random() < 0.5:
                for i in range(4):                   # dernière image des états en cours
                    if s.lire(f"n{i}") > 1:
                        s.ecrire(f"n{i}", 1)
            avant = s.lire("drap")
            j("TObjAction_" + nom, CIBLE, 0, suite=k > 0)
            f = list(coherence(s, f"suite {g}, après {suite[-3:]}"))
            if avant & 0x3F & ~s.lire("drap") and "inflict" not in nom and s.b.r32(CIBLE + 0x34C) != s.lire("drap") & 0x3F:
                f.append(f"suite {g} : {nom} n'a pas noté les états restants (+0x34C)")
            if nom in ("clear_status_effects", "reset_all_status"):
                if s.lire("evp") != s.lire("b_evp") or s.lire("drap") & 0x3F or s.lire("t2") == 11 or s.lire("t3") == 12 \
                        or nom[0] == "r" and any(s.b.peek(CIBLE + 0x2C0, 60)):
                    f.append(f"suite {g} : {nom} laisse un état")
            if f:
                yield f[0]
                break


@regle("ETAT-3")
def soutien(j):
    """Shifta, Deband, Jellen, Zalure, niveaux 0 à 32 : part exacte, durée finie, remplacement sans cumul, stat rendue."""
    s = Scene(j)
    s.hasard()
    for quoi, i, aide, gene, champs in (("attack", 2, 9, 11, ("atp", "ecart")), ("defense", 3, 10, 12, ("dfp",))):
        for typ, niv, typ2 in itertools.product((aide, gene), range(33), (aide, gene)):
            base = dict(b_atp=731 + niv, b_ecart=97, b_dfp=613 - niv)
            s.duel(base)
            ok = {"atp": base["b_atp"], "ecart": 97, "dfp": base["b_dfp"]}
            for k, (t, n) in enumerate(((typ, niv), (typ2, 32 - niv))):
                s.b.poke(E.SP, struct.pack("<if", t, float(n)))
                x = j(f"TObjAction_apply_{quoi}_status", CIBLE, suite=k > 0)
                if len(appels(x, "TLightFlash_ctor")) != k + 1:
                    yield f"état {t} : {len(x.journal)} éclairs"
                m = (1.3 * n + 10) / 100 if t == aide else -(n + 10) / 100
                for c in champs:
                    if abs(s.lire(c) - ok[c] * (1 + m)) > 1.001 or (s.lire(c) - ok[c]) * m < 0:
                        yield f"état {t} niveau {n} (rang {k}) : {c} {ok[c]} -> {s.lire(c)}"
                if s.lire(f"t{i}") != t or s.lire(f"n{i}") != (10 * n + 40) * 30:
                    yield f"état {t} niveau {n} : durée {s.lire(f'n{i}')}"
            s.ecrire(f"n{i}", 46)
            signe = {9: (0x1FB, 0x2002A), 11: (0x1FD, 0x2002B), 10: (0x1FC, 0x2002C), 12: (0x1FE, 0x2002D)}[typ2]
            deja = len(x.journal)
            for k in range(2):
                x, deja = suivant(j, deja, f"TObjAction_update_{quoi}_status", CIBLE)
                l = [*eclats(x), *[y[0] for y in appels(x, "snd_play_se_at_pos")]]
                if l != [*signe] * (k == 0) or not bien_places(x) or len(appels(x, "TLightFlash_ctor")) != (k == 0) or not x.r[0] or s.lire(f"n{i}") != 45 - k:
                    yield f"état {typ2}, {45 - k} images restantes : particule et son {l}"
            for n, want in ((2, 1), (1, 0)):
                s.ecrire(f"n{i}", n)
                r = j(f"TObjAction_update_{quoi}_status", CIBLE, suite=True).r[0]
                if r != want or bool(s.lire(f"t{i}")) != want:
                    yield f"état {typ2}, {n} images restantes : rend {r}"
            if any(s.lire(c) != ok[c] for c in ("atp", "ecart", "dfp")) or any(s.b.peek(CIBLE + 0x2C0, 48)):
                yield f"états {typ} puis {typ2}, niveau {niv} : stats non rendues"
        s.duel(dict(drap=CACHE))
        if j(f"TObjAction_apply_{quoi}_status", CIBLE).journal:
            yield f"{quoi} : effet visible sur une cible cachée"
        for typ in (0, 1, 2):                        # joueur distant : sans durée en cours, l'état est retiré d'office
            s.duel(dict(type=typ, atp=150, ecart=30, dfp=150, t2=9, m2=.5, t3=10, m3=.5))
            r = j(f"TObjAction_update_{quoi}_status", CIBLE).r[0]
            got = s.lire("atp"), s.lire("ecart"), s.lire("dfp"), s.lire(f"t{i}")
            want = (150, 30, 150, aide) if typ != 2 else (100, 20, 150, 0) if i == 2 else (150, 30, 100, 0)
            if r or got != want:
                yield f"{quoi}, type {typ}, durée 0 : {got}"


@regle("ETAT-4")
def poison_etourdi(j):
    """Le poison retire 1/450 des PV, au moins 1, toutes les 45 images, et ne tue jamais ; l'étourdissement finit."""
    s = Scene(j)
    s.hasard()
    for pv, n in itertools.product((1, 2, 449, 900, 5000, 9999), (0, 43, 44)):
        s.duel(dict(id=0, type=1, pv=pv, pvmax=9999, drap=1, t0=15, n0=n))
        r = j("TObjAction_update_poison", CIBLE).r[0]
        want = max(1, pv - max(1, int(pv / 450))) if n == 44 else pv
        if abs(s.lire("pv") - want) > (pv > 1000) or s.lire("pv") < 1 or s.lire("n0") != (n + 1) % 45 or r != (pv > 1 or n < 44):
            yield f"poison, {pv} PV, image {n} : {s.lire('pv')}, attendu {want}, rend {r}"
    for duree in (1, 30, 90):
        s.duel(dict(genre=1))
        s.attaque(20, float(duree))
        if s.lire("t4") != 20 or s.lire("n4") != duree:
            yield f"étourdi {duree} images : état {s.lire('t4')}"
        n = 0
        while s.lire("drap") & 0x4000 and n < 200:
            j("TObjAction_update_paralysis", CIBLE, suite=True)
            n += 1
        if n != duree or s.lire("t4") or s.lire("pv") != 1000:
            yield f"étourdi {duree} images : fini après {n}"


# ---- armes spéciales -------------------------------------------------------------------------------------------
@regle("SPEC-1")
def speciaux(j):
    """Coup spécial : vols et coûts plafonnés, PV, PT et meseta dans leurs bornes, nombre de tirages propre à chaque type."""
    s = Scene(j)
    s.b.poke(ARME, bytes(0x400))
    plafond = {1: 30, 2: 25, 3: 20}
    for genre, dif, (arme, mult), force, fort, cache in itertools.product(range(15), (0, 3), ((1, 1), (3, .5), (9, .33)), (3, 40, 100), (0, 1), (0, CACHE)):
        for t in (0.0, 0.3, 0.999):
            s.hasard(t, TObjPlayer_get_equipped_item=ARME, get_current_map_area=3)
            s.b.w32(DIFF, dif)
            s.b.poke(ARME + 0x136, bytes([arme]))
            pv = (60, 3000)[fort]
            # source : monstre ou joueur non local n'envoie rien ; id 0 (donc une arme), type 0 (pas de paquet)
            s.duel(dict(pv=pv, pvmax=3000, genre=1, b_dfp=0, drap=cache, id=ENNEMI), dict(type=0, id=0, pv=400, pt=80, ptmax=200, b_atp=250, b_ecart=0, lck=0,
                   special=genre, force=force), sc=dict(exp=300), ss=dict(meseta=(199, 200)[fort], exp=1000, niveau=49))
            x = j("TObjAction_receive_player_attack", CIBLE, SOURCE, SPHERE)
            apres, vie, pt, f = s.lire("pv"), s.lire("pv", SOURCE), s.lire("pt", SOURCE), s.lire("drap")
            mes, exp = struct.unpack("<i", s.b.peek(STATS_S + 0x20, 4))[0], s.b.r32(STATS_S + 0x1C)
            qui = f"spécial {genre} ({force}), arme {arme}, difficulté {dif}, cible {pv} PV, tirage {t}"
            if not 0 <= apres <= pv or not 0 <= vie <= 1000 or not 0 <= pt <= 200 or mes < 0 or (f & MORT != 0) != (apres == 0):
                yield f"{qui} : PV {apres}, attaquant {vie} PV {pt} PT, {mes} meseta, drapeaux {f:X}"
            gel = min((0.2 if dif == 3 else 0.4), force / 100 * mult)
            coup = lambda k: 1 + (not cache)         # écart d'ATP, puis critique si la cible est visible
            n = {1: 2, 2: 2, 3: 2, 4: 2 * fort, 5: 2, 6: 2, 7: 1 + 2 * (t < gel), 8: 1 + 2 * (t < force / 100 * mult), 10: 1, 11: 1, 12: 3, 13: 1}.get(genre, 0)
            if cache:
                n = {1: 1, 2: 1, 3: 1, 4: fort, 5: 1, 6: 1, 7: 1 + (t < gel), 8: 1 + (t < force / 100 * mult), 12: 2}.get(genre, n)
            if tirages(x) != n:
                yield f"{qui} : {tirages(x)} tirages au lieu de {n}"
            vol = {1: pv * force / 100, 2: 200 * force / 100, 3: 300 * force / 100}.get(genre)
            if vol is not None:
                vol = int(max(1.0, min(vol, (dif + 1) * plafond[genre]) * mult + 1e-4))
                if (vie - 400, pt - 80, exp - 1000) != tuple(vol if genre == g else 0 for g in (1, 2, 3)) and not (genre == 2 and pt == 200):
                    yield f"{qui} : vol de {vie - 400} PV, {pt - 80} PT, {exp - 1000} exp. au lieu de {vol}"
            elif (vie, pt, mes) != (300 if genre == 6 else 400, 64 if genre == 5 else 80, (199, 0)[fort] if genre == 4 else (199, 200)[fort]) or exp != 1000:
                yield f"{qui} : coût {400 - vie} PV, {80 - pt} PT, reste {mes} meseta"
            if genre in (0, 14) and (apres != pv or f & ~cache):
                yield f"{qui} : effet sans spécial"


@regle("SPEC-2")
def chances_speciaux(j):
    """Gel, paralysie, confusion : (force - résistance) % x arme ; mort subite : contre les ténèbres, -50 % sur un joueur ;
    +30 à un androïde en Ultimate ; feu et foudre : selon le niveau ; Devil's : 1 chance sur 2 de couper les PV."""
    s = Scene(j)
    s.b.poke(ARME, bytes(0x400))
    for genre, dif, android, (arme, mult), force, joueur, boss in itertools.product(
            (7, 8, 11, 12), (0, 3), (0, 1), ((0, 1), (2, .5), (4, .5), (5, .33), (8, .33)), (12, 45, 90), (0, 1), (0, 1)):
        plus = 30 if dif == 3 and android and genre != 11 else 0
        p = (force + plus - 10) / 100 * mult - (0.5 if genre == 11 and joueur else 0)
        p = min(p, 0.2 if dif == 3 else 0.4) if genre == 7 else p
        for t in {min(0.9999, max(0.0, p + e)) for e in (-5e-4, 5e-4)}:
            s.hasard(t, TObjPlayer_get_equipped_item=ARME, get_current_map_area=3, is_boss_area=boss)
            s.b.w32(DIFF, dif)
            s.b.poke(ARME + 0x136, bytes([arme]))
            s.duel(dict(id=joueur or ENNEMI, type=joueur, genre=1, ombre=10), dict(genre=4 * android, id=0, type=0, special=genre, force=force),
                   sc=dict(esp=10))
            x = j("TObjAction_receive_player_attack", CIBLE, SOURCE, SPHERE)
            f = s.lire("drap")
            got = f & MORT if genre == 11 else f & {7: 0x20, 8: 2, 12: 0x10}[genre]
            want = t < p and not (genre == 8 and joueur) and not (genre == 11 and boss)
            if bool(got) != want or genre == 11 and (s.lire("pv") == 0) != want:
                yield f"spécial {genre} ({force}), arme {arme}, difficulté {dif}, androïde {android}, joueur {joueur}, tirage {t:.4f} : {f:X}"
            signe = eclats(x), [y[1] for y in appels(x, "TParticleCtrl_spawn_counted_flags")], len(appels(x, "TObjAction_show_miss_text"))
            if genre == 11 and signe != (([200], [0x101], 0) if want else ([], [], 1)):
                yield f"mort subite, boss {boss} : effets {signe}"
    for genre, niv, force, res, cache in itertools.product((9, 10), (0, 49, 199), (0, 1, 4), (0, 40, 100), (0, CACHE)):
        g = (1, 2, 4, 8)[(niv + force) % 4]
        s.hasard(0.999, TObjPlayer_get_equipped_item=ARME)
        s.duel(dict(genre=g, drap=cache, feu=res if genre == 9 else 7, foudre=res if genre == 10 else 7),
               dict(type=0, special=genre, force=force), ss=dict(niveau=niv))
        s.sphere((0, 0.0), pos=(7.0, 8.0, 9.0))
        x = j("TObjAction_receive_player_attack", CIBLE, SOURCE, SPHERE)
        d = en_flottant(x.f[0])
        want = (niv / (5 - force) + (force + 1) * 20) * (100 - res) / 100
        if not proche(d, want) or s.lire("pv") != max(0, 1000 - int(d)) or s.lire("drap") != cache | TOUCHE | (MORT if s.lire("pv") == 0 else 0):
            yield f"spécial {genre} ({force}), niveau {niv}, résistance {res} : {d}, attendu {want}"
        a = ailleurs(j, x, (7.0, 8.0, 9.0))
        vus = eclats(x), [y[1] for y in appels(x, "TParticleCtrl_spawn_counted_flags")], len(appels(x, "TEffHit_create")), entiers(appels(x, "TObjAction_show_damage_number"))
        if vus != (([], [], 0, []) if cache else ([0xB9, 0xBA] * (genre == 10) + [GENRE_ECLATS[g]], [0x18] * (genre == 9), int(genre == 9), [int(d)])) or a:
            yield f"spécial {genre}, genre {g} : effets {vus} {a}"
    for dif, (tc, src, joue), t in itertools.product((0, 3), ((0, 0, 1), (0, 1, 0), (1, 1, 1)), (0.02, 0.03, 0.06, 0.07)):     # choc
        s.hasard(t, TObjPlayer_get_equipped_item=ARME)
        s.b.w32(DIFF, dif)
        s.duel(dict(genre=4, type=tc, id=3 if tc else ENNEMI), dict(type=0, id=src, special=10, force=0))
        x = j("TObjAction_receive_player_attack", CIBLE, SOURCE, SPHERE)
        if (s.lire("drap") & 0x3F, tirages(x)) != (4 if joue and t < (0.025 if dif == 3 else 1 / 15) else 0, joue):
            yield f"foudre, difficulté {dif}, cible {tc}, source {src}, tirage {t} : {s.lire('drap') & 0x3F:X}, {tirages(x)} tirages"
    s.b.w32(DIFF, 0)
    for zone, joueur, t, force in itertools.product((3, 10, 11, 14), (0, 1), (0.49, 0.51), (0, 50, 100)):
        s.hasard(t, TObjPlayer_get_equipped_item=ARME, get_current_map_area=zone)
        s.b.poke(ARME + 0x136, b"\0")
        s.duel(dict(id=joueur or ENNEMI, type=joueur), dict(type=0, special=13, force=force))
        x = j("TObjAction_receive_player_attack", CIBLE, SOURCE, SPHERE)
        want = 1000 if zone > 10 or joueur or t > 0.5 else 1000 - max(1, 1000 * (100 - force) // 100)
        if s.lire("pv") != want:
            yield f"Devil's ({force}), zone {zone}, joueur {joueur}, tirage {t} : {s.lire('pv')} PV, attendu {want}"
        if eclats(x) != [0x1F0, 0x1F1] * (want < 1000) or len(appels(x, "TObjAction_show_miss_text")) != (want == 1000):
            yield f"Devil's, zone {zone}, joueur {joueur} : effets {eclats(x)}"


@regle("SPEC-3")
def speciaux_en_ligne(j):
    """Qui paie, qui gagne et quel paquet part : attaquant local (1), distant (2) ou PNJ (3) ; en bataille, entre joueurs, tout passe par le réseau."""
    s = Scene(j)
    s.b.poke(ARME, bytes(0x400))
    for genre, bataille, tc, (ts, pk), cache in itertools.product(range(1, 7), (0, 1), (0, 1, 2), ((1, 0), (2, 0), (2, 1), (3, 0)), (0, CACHE)):
        s.hasard(0.5, TObjPlayer_get_equipped_item=ARME, TObjAction_take_physical_damage=0, get_current_map_area=3)
        s.b.w32(MODE_BATAILLE, bataille)
        s.duel(dict(type=tc, id=(ENNEMI, 1, 2)[tc], pv=500, pt=90, drap=cache),
               dict(type=ts, id=ts - 1, pk=pk, pv=400, pt=50, special=genre, force=10, drap=cache), sc=dict(exp=100), ss=dict(meseta=1000))
        s.sphere((0, 0.0), pos=(7.0, 8.0, 9.0))
        x = j("TObjAction_receive_player_attack", CIBLE, SOURCE, SPHERE)
        relais, rien = bataille and tc == 1 and ts == 2, bataille and tc == 2
        immune = immunise(tc, ts, pk)
        env = [(y[0], y[2], y[3]) for y in appels(x, "send_update_entity_stat")]
        coup = [y[:2] for y in appels(x, "TObjAction_take_physical_damage")]
        got = s.lire("pv") - 500, s.lire("pt") - 90, s.lire("pv", SOURCE) - 400, s.lire("pt", SOURCE) - 50, s.b.r32(STATS_S + 0x20) - 1000
        perte, texte, gerbe, exp = [0] * 5, [], [], 0
        if genre < 3:
            v = (30, 10)[genre - 1]                  # 10 % de 500 plafonnés à 30 ; 10 % de 100
            want = [(SOURCE, 2 + genre, v), (CIBLE, genre - 1, v)][:2 if relais else int(ts == 1 and not rien)]
            if not relais and not rien and ts != 2:
                perte[genre - 1] = -v
                perte[genre + 1] = v if ts == 3 else 0
                texte, gerbe = [(("hp", "tp")[genre - 1], 10, v)] * (ts == 1), [0x10A] * (ts == 3 and not cache)
        elif genre == 3:
            want = []
            if tc == 0:
                exp, texte, gerbe = 0 if immune else 10, [("exp", 10, 10)] * (not cache), [0x10A] * (not cache)
            else:
                texte = [("miss", 0, 0)]             # pas d'expérience volée à un joueur
        else:
            v = {4: 200, 5: 10, 6: 100}[genre]
            want, gerbe = [(SOURCE, 6 - genre, v)] if relais else [], [0x1F0] * (not cache)
            if not relais and not rien and (bataille or not (genre == 4 and immune or genre == 6 and ts == 2)):
                perte[{4: 4, 5: 3, 6: 2}[genre]] = -v
                texte = [("meseta", 0, -200 & 0xFFFFFFFF)] * (genre == 4)
        qui = f"spécial {genre}, bataille {bataille}, cible {tc}, source {ts}, PK {pk}"
        if env != want or got != tuple(perte) or coup != [(CIBLE, SOURCE)] * (not rien or genre == 3) or s.b.r32(STATS_S + 0x1C) != exp:
            yield f"{qui} : envois {env}, variations {got}, {len(coup)} coups"
        if len(appels(x, "player_send_change_hp")) != (genre == 6 and ts == 1 and not bataille):
            yield f"{qui} : envoi des PV"
        if (len(appels(x, "TObjAction_send_state_update")), len(appels(x, "TObjAction_charge_photon_blast"))) != (not immune, tc == 1):
            yield f"{qui} : envoi d'état ou jauge"
        textes = [(n, *((0, 0) if n == "miss" else y[2:])) for n in ("hp", "tp", "exp", "meseta", "miss") for y in appels(x, f"TObjAction_show_{n}_text")]
        gerbes = [y[:2] for y in appels(x, "TParticleCtrl_spawn_counted_flags")]
        a = ailleurs(j, x, (7.0, 8.0, 9.0))
        chocs = len(appels(x, "TEffHit_create")), len(appels(x, "TEffClitical_create"))
        if textes != texte or gerbes != [(SOURCE + 0x324, g) for g in gerbe]:
            yield f"{qui} : textes {textes}, gerbes {gerbes}"
        if chocs != ((0, 0) if cache or genre == 3 and tc else (int(genre < 4), int(genre > 3))) or a:
            yield f"{qui} : impacts {chocs} {a}"
        if s.lire("drap") != cache | (TOUCHE if genre < 3 or genre == 3 and tc == 0 else 0):
            yield f"{qui} : drapeaux {s.lire('drap'):X}"
    s.b.w32(MODE_BATAILLE, 0)
    for genre, k in ((1, .6), (2, .6), (3, .6), (4, 3), (5, 3), (6, 3), (7, .6), (8, .6), (12, .6)):     # force du coup qui suit
        s.hasard(0.1, TObjPlayer_get_equipped_item=ARME, get_current_map_area=3)
        s.duel(dict(b_dfp=0, pv=9999, pvmax=9999), dict(type=0, b_atp=500, b_ecart=0, special=genre, force=100, lck=0), ss=dict(meseta=999))
        s.b.poke(ARME + 0x136, b"\0")
        j("TObjAction_receive_player_attack", CIBLE, SOURCE, SPHERE)
        if not proche(9999 - s.lire("pv") - (30 if genre == 1 else 0), 100 * k):
            yield f"spécial {genre} : coup de {9999 - s.lire('pv')}, attendu {100 * k}"
    for drap, ident, sph in ((INVINCIBLE, 0, 0), (0, 0xFFFF, 0), (0, None, 0), (0, 0, 0x4000000)):     # refusé : 0 affiché
        s.hasard(0.0, TObjPlayer_get_equipped_item=ARME)
        s.duel(dict(drap=drap), dict(id=ident or 0, special=1, force=50), [(sph, 0.0)])
        x = j("TObjAction_receive_player_attack", CIBLE, SOURCE if ident is not None else 0, SPHERE)
        if x.f[0] or s.lire("pv") != 1000 or entiers(appels(x, "TObjAction_show_damage_number")) != [0] or len(x.journal) != 1:
            yield f"coup spécial refusé ({drap:X}, {ident}, {sph:X}) : {s.lire('pv')} PV, {len(x.journal)} effets"


# ---- techniques ------------------------------------------------------------------------------------------------
TECHS = "FOIE GIFOIE RAFOIE BARTA GIBARTA RABARTA ZONDE GIZONDE RAZONDE GRANTS DEBAND JELLN ZARUA SIFTA LUCKER RESTA ANTI REVERSER MEGID".split()
GENRES = (1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 10, 11, 12, 9, 14, 6, 7, 8, 5)        # type d'attaque de chaque technique


def ligne(j, t, niv):
    b = lu(j, j("tech_get_level_params", t, niv).r[0], 0x40)
    v = struct.unpack("<3f7i20x2i", b[:0x24] + b[0x24:0x28] + b[0x28:0x3C] + b[0x38:0x40])
    return dict(puissance=v[0], portee=v[2], cout=v[4], delai=v[5], genre=v[7], angle=v[8], duree=v[10], nom=b[0x28:0x38].split(b"\0")[0].decode())


@regle("TECH-1")
def techniques_niveaux(j):
    """19 techniques x 30 niveaux : ordre et type fixes ; coût et portée croissants, délai décroissant ; niveau borné à 0..29."""
    for bataille in (0, 1):
        j.faux({"battle_rules_get_enabled": bataille})
        for t in range(19):
            l = [ligne(j, t, n) for n in range(30)]
            if any((x["nom"], x["genre"]) != (TECHS[t], GENRES[t]) for x in l):
                yield f"technique {t} : {l[0]['nom']}, type {l[0]['genre']}"
            for p, q in zip(l, l[1:]):
                if q["cout"] < p["cout"] or q["portee"] < p["portee"] or q["delai"] > p["delai"] or q["angle"] < p["angle"]:
                    yield f"{TECHS[t]} : {p} puis {q}"
            if any(x["cout"] <= 0 or x["delai"] < 0 or x["duree"] <= 0 or not 0 <= x["angle"] <= 0x10000 for x in l):
                yield f"{TECHS[t]} : valeur hors bornes"
            if not bataille and t not in (14, 17) and [x["cout"] - l[0]["cout"] for x in l] != [n // 2 for n in range(30)]:
                yield f"{TECHS[t]} : le coût n'augmente pas d'un PT tous les deux niveaux"
            if any(ligne(j, t, n) != l[29] for n in (30, 31, 100, 0x7FFFFFFF)) or any(ligne(j, t, n) != l[0] for n in (-1, -4)):
                yield f"{TECHS[t]} : niveau hors de 0..29 non borné"
            if {k: v for k, v in ligne(j, t, -1000).items() if k != "duree"} != {k: v for k, v in l[0].items() if k != "duree"}:
                yield f"{TECHS[t]} : niveau -1000"       # d'origine, la durée seule suit le niveau négatif


PALIERS = {                                          # portée (règle, pas), champ +0x18, pas de la durée, cône (pas, départ) en degrés
    0: ("4", 10, 20, 10, (5, 30)), 1: ("4", 5, 25, 0, None), 2: ("5", 10, 28, 5, (5, 40)), 3: ("5", 30, 25, 10, (20, 50)), 4: ("5", 10, 24, 5, (30, 120)),
    5: ("4", 4, 30, 5, None), 6: ("4", 10, 24, 10, None), 7: ("5", 20, 25, 5, None), 8: ("5", 30, 30, 5, None), 9: ("5", 30, 28, 5, None),
    10: ("1", 17, 28, 5, None), 11: ("4", 4, 28, 10, None), 12: ("4", 4, 28, 10, None), 13: ("1", 17, 28, 5, None), 15: ("1", 15, 30, 5, None),
    16: ("1", 15, 26, 5, None), 18: ("5", 20, 28, 5, (10, 40))}
TABLE_TECH, FORMES, ECHELLES = 0x8C310248, 0x8C310708, 0x8C310754


@regle("TECH-3")
def techniques_formule(j):
    """Coût, portée, délai, durée et cône de chaque niveau = formule d'origine appliquée à la table des techniques."""
    for bataille, t in itertools.product((0, 1), range(19)):
        j.faux({"battle_rules_get_enabled": bataille})
        base = bytes(j.b.peek(TABLE_TECH + 0x40 * t, 0x40))
        echelle = struct.unpack("<2f", j.b.peek(ECHELLES + 8 * t, 8))[1]
        for n in range(30):
            m = bytearray(base)
            portee_, = struct.unpack_from("<f", m, 8)
            cout, delai, f18, _g, angle = struct.unpack_from("<5i", m, 0x10)
            duree, f3c = struct.unpack_from("<2i", m, 0x38)
            if t in PALIERS:
                mode, pas, p18, pd, cone = PALIERS[t]
                portee_ = {"1": max(0, n - 1) * pas, "4": portee_ + max(0, n - 4) * pas, "5": portee_ + n // 5 * pas}[mode]
                cout = int((cout + n // 2) * (echelle if bataille else 1))
                delai, f18 = delai - max(0, n - 4), f18 + n * p18
                duree = duree - min(n, 15) // pd * 5 if pd else 40
                angle = int((n // 5 * cone[0] + cone[1]) * 65536 / 360) if cone else angle
                f3c = 0 if mode == "1" and n <= 1 else f3c
            struct.pack_into("<f", m, 8, portee_)
            struct.pack_into("<3i", m, 0x10, cout, max(0, delai), f18)
            struct.pack_into("<i", m, 0x20, angle)
            struct.pack_into("<2i", m, 0x38, duree if duree > 0 else 10, f3c)
            if (g := lu(j, j("tech_get_level_params", t, n).r[0], 0x40)) != m:
                yield f"{TECHS[t]} niveau {n + 1}, bataille {bataille} : champs {[f'+{i:X}' for i in range(0, 64, 4) if g[i:i + 4] != m[i:i + 4]]}"
                break


PAS = {0: 25, 1: 8, 2: 12, 3: 10, 4: 28, 5: 40, 6: 34, 7: 20, 8: 25, 9: 75, 15: 5, 18: 4}     # puissance par niveau, avant le 16


# classe : (technique, champ niveau, champ paramètres)
CLASSES = {"Foie": (0, 0xCA, 0xD4), "GiFoie": (1, 0x7E, 0x90), "RaFoie": (2, 0x7E, 0x90), "Barta": (3, 0xCA, 0xD4), "GiBarta": (4, 0xCA, 0xD4),
           "RaBarta": (5, 0x7E, 0x90), "Zonde": (6, 0xCA, 0xD4), "GiZonde": (7, 0xCA, 0xD4), "RaZonde": (8, 0x7E, 0x90), "Grants": (9, 0x7E, 0x90),
           "Deband": (10, 0xBE, 0x78), "Jelin": (11, 0x7E, 0x90), "Zarua": (12, 0x7E, 0x90), "Sifta": (13, 0xBE, 0x78),
           "Resta": (15, 0xBE, 0x78), "Megid": (18, 0xCA, 0xD4)}
MOINS_FORT_AU_16 = ("Foie", "RaFoie", "RaZonde", "Megid")                     # défaut d'origine : voir docs/dc/270
BONUS_BATAILLE, BONUS_EPREUVE = 0x8C47FD04, 0x8C47FD50


@regle("TECH-2")
def techniques_puissance(j):
    """La puissance croît à chaque niveau, sauf quatre techniques au niveau 16 ; les bonus de mode s'ajoutent à la fin."""
    def puissance(c, n):
        t, lv, par = CLASSES[c]
        j.b.poke(DIVERS, bytes(0x200))
        j.b.poke(DIVERS + lv - 2, struct.pack("<2h", n, n))
        j(f"TTec{c}_init_params", DIVERS)
        if j.b.r32(DIVERS + par + 0x1C) != GENRES[t]:
            fautes.append(f"{c} : paramètres d'une autre technique")
        return en_flottant(j.b.r32(DIVERS + par))
    fautes = []
    for c, (t, _lv, _par) in CLASSES.items():
        j.b.poke(BONUS_BATAILLE, bytes(0x98))
        j.faux({"battle_rules_get_enabled": 0})
        l = [puissance(c, n) for n in range(30)]
        j.faux({"battle_rules_get_enabled": 1})
        b = [puissance(c, n) for n in range(30)]
        depart, = struct.unpack("<f", j.b.peek(TABLE_TECH + 0x40 * t, 4))
        ech, (f0, f1) = struct.unpack("<f", j.b.peek(ECHELLES + 8 * t, 4))[0], struct.unpack("<2h", j.b.peek(FORMES + 4 * t, 4))
        for n in range(30):                          # formule : base + pas x niveau, et une autre droite à partir du niveau 16
            v = depart + PAS[t] * n if t in PAS else n
            if not proche(b[n], v * ech) or not proche(l[n], f0 + f1 * n if n >= 15 and t in PAS and t != 15 else v):
                yield f"{c} niveau {n + 1} : {l[n]}, en bataille {b[n]}"
                break
        for qui, x in (("", l), (" en bataille", b)):
            recul = [n for n in range(1, 30) if x[n] <= x[n - 1]]
            if recul != ([15] if c in MOINS_FORT_AU_16 and not qui else []) or x[0] < 0:
                yield f"{c}{qui} : la puissance baisse aux niveaux {[n + 1 for n in recul]} : {x}"
        if any(p > q for p, q in zip(b, l[:15])):
            yield f"{c} : plus fort en bataille"
        j.b.poke(BONUS_BATAILLE, struct.pack("<38f", *[100 + i for i in range(19)], *[200 + i for i in range(19)]))
        for mode, x, plus in ((1, b, 100 + t), (0, l, 0)):
            j.faux({"battle_rules_get_enabled": mode})
            if not proche(puissance(c, 7), x[7] + plus):
                yield f"{c} : bonus de mode {mode}"
        j.b.w32(EPREUVE, DIVERS)
        if not proche(puissance(c, 7), l[7] + 200 + t):
            yield f"{c} : bonus de l'épreuve"
        j.b.w32(EPREUVE, 0)
        if c in ("Foie", "Barta", "GiBarta", "Megid"):      # projectiles : vitesse et portée
            for n in (0, 4, 5, 14, 29):
                puissance(c, n)
                x, v = ligne(j, t, n), struct.unpack("<f", j.b.peek(TABLE_TECH + 0x40 * t + 4, 4))[0]
                puissance(c, n)
                vit, por = (en_flottant(j.b.r32(DIVERS + a)) for a in (0x68, 0x74))
                if por != x["portee"] or c != "GiBarta" and vit != v + (max(0, n - 4) if c == "Foie" else n // 5 * 2):
                    yield f"{c} niveau {n + 1} : vitesse {vit}, portée {por}"
        yield from fautes
        fautes.clear()
        if c == "Resta":                             # le calcul affiché et celui du soin sont les mêmes
            j.b.poke(BONUS_BATAILLE, bytes(0x98))
            if any(not proche(en_flottant(j("tech_resta_heal_amount", n).f[0]), l[n]) for n in range(30)):
                yield "Resta : tech_resta_heal_amount diffère"
    if en_flottant(j("technique_add_mode_modifier", 19, fargs=[flottant(5.0)]).f[0]) != 5.0:
        yield "technique 19 : bonus lu hors de la table"


def joueur(j):
    return j.b.r32(JOUEURS + 4 * j.b.r32(LOCAL))


def pret(j, p, terrain=1):
    """Joueur du vidage, libre, sur le terrain, qui connaît toutes les techniques."""
    for a, v in ((0x34, 0), (0x310, 0x11E), (0x3CC, 0), (0x350, 0), (0x37C, terrain)):
        j.b.w32(p + a, v)
    j.b.poke(p + 0x3BC, bytes([29]))


@regle("PT-2")
def cout_techniques(j):
    """Lancer demande PT >= coût, retire exactement ce coût, une fois, et n'envoie qu'un paquet ; jamais de PT négatifs."""
    p = joueur(j)
    pret(j, p)
    lance = {"local_player_has_window_lock": 0, "TObjPlayer_actions_enabled": 1, "local_player_can_warp": 1, "send_subcommand": 0}

    fautes = []

    def peut(t, n, tp, **c):
        j.b.poke(p + 0x404, bytes([n & 255] * 19)), j.b.poke(p + 0x332, struct.pack("<h", tp))
        j.b.poke(p + 0x3BD, struct.pack("<BxxH", n & 255, t)[:1]), j.b.poke(p + 0x3C0, struct.pack("<h", t))
        r = j("player_can_cast_technique", p, t).r[0]
        if not (c or fautes) and j("player_tech_cast_conditions_met", p, t).r[0] != r:
            fautes.append(f"{TECHS[t]} niveau {n}, {tp} PT : les deux contrôles diffèrent")
        return r
    for t in range(19):
        for n in (0, 1, 7, 14, 15, 22, 29):
            j.faux(lance)
            cout = ligne(j, t, n)["cout"]
            for tp in (0, cout - 1, cout, cout + 1, 999):
                r = peut(t, n, tp)
                if r != (tp >= cout):
                    yield f"{TECHS[t]} niveau {n}, {tp} PT, coût {cout} : lancement {r}"
                x = j("player_cast_technique_send_6x48", p)
                reste, env = struct.unpack("<h", j.b.peek(p + 0x332, 2))[0], appels(x, "send_subcommand")
                if reste != max(0, tp - cout) or len(env) != 1:
                    yield f"{TECHS[t]} niveau {n}, {tp} PT : reste {reste}, {len(env)} paquets"
                elif (o := lu(j, env[0][0], 8))[:2] != b"\x48\x02" or struct.unpack("<2h", o[4:]) != (t, min(n, 14)):
                    yield f"{TECHS[t]} niveau {n} : paquet {o.hex()}"
        if peut(t, -1, 999):
            yield f"{TECHS[t]} : lancée sans être apprise"
        for nom, v in (("local_player_has_window_lock", 1), ("TObjPlayer_actions_enabled", 0), ("local_player_can_warp", 0)):
            j.faux(lance | {nom: v})
            if peut(t, 5, 999, menu=nom) != (nom == "local_player_can_warp" and t != 14):
                yield f"{TECHS[t]} : lancée avec {nom} = {v}"
        j.faux(lance)
        for a, v in ((0x37C, 0), (0x37C, 15), (0x310, 0), (0x3CC, 2), (0x34, 2), (0x34, 4), (0x34, 0x20000), (0x34, CACHE), (EPREUVE - p, DIVERS)):
            avant = j.b.r32(p + a)
            j.b.w32(p + a, v)
            if peut(t, 5, 999) != (p + a == EPREUVE and t != 17):
                yield f"{TECHS[t]} : lancée avec +{a:X} = {v:X}"
            j.b.w32(p + a, avant)
        yield from fautes
        fautes.clear()
    j.faux(lance)
    for terrain, typ in ((1, 2), (0, 1), (15, 1), (1, 3)):      # joueur distant, ou en ville : rien
        pret(j, p, terrain)
        j.b.poke(p + 0x308, struct.pack("<h", typ)), j.b.poke(p + 0x332, struct.pack("<h", 500)), j.b.w32(p + 0x30C, 0)
        j.b.poke(p + 0x404, bytes(19)), j.b.poke(p + 0x3BD, bytes(5))
        n = len(j("player_cast_technique_send_6x48", p).journal)
        if (n, j.b.r32(p + 0x30C) & 0xFFFF, 500 - struct.unpack("<h", j.b.peek(p + 0x332, 2))[0]) != ((1, 4, 4) if (terrain, typ) == (1, 3) else (0, 0, 0)):
            yield f"terrain {terrain}, type {typ} : {n} paquets"
    for v in range(-128, 128):                       # niveaux et numéros abîmés : ramenés dans les bornes
        n = v if -1 <= v <= 29 else 29
        j.b.poke(DIVERS, struct.pack("<2bxx2h", 14, v, v, 0)), j.b.poke(DIVERS + 0x48, struct.pack("<19b", *[v] * 19))
        a, b = j("get_technique_level", DIVERS, 3).r[0], j("tech_level_clamp", DIVERS).r[0]
        if a & 255 != min(n, 14) & 255 or b & 255 != min(n, 14) & 255:
            yield f"niveau {v}, plafond 14 : {a:X}, {b:X}"
        hors = j("get_technique_level", DIVERS, v).r[0]
        j.b.poke(DIVERS, b"\x7F")                    # plafond fou : reste le niveau 30
        a, b = j("get_technique_level", DIVERS, 3).r[0], j("tech_level_clamp", DIVERS).r[0]
        if a & 255 != n & 255 or b & 255 != n & 255 or hors & 255 != (min(n, 14) if 0 <= v < 19 else 0) & 255:
            yield f"niveau {v} : {a:X}, {b:X}, technique {v} : {hors:X}"
        if j("tech_state_get_selected", DIVERS).r[0] != (v if 0 <= v < 19 else 0):
            yield f"technique choisie {v} : {j('tech_state_get_selected', DIVERS).r[0]:X}"
        if -1 <= v <= 29:
            j("tech_level_split_override", v, DIVERS + 0x80, DIVERS + 0x81)
            if struct.unpack("<2b", j.b.peek(DIVERS + 0x80, 2)) != (min(v, 14), max(0, v - 14)):
                yield f"niveau {v} coupé en {j.b.peek(DIVERS + 0x80, 2).hex()}"


# ---- caractéristiques et niveaux -------------------------------------------------------------------------------
CLASSE, FICHE_MARQUES, OBJET_MARQUES = 0x815, 0x3B0, 0xEC


def sept(j, a):
    return struct.unpack("<7h", lu(j, a, 14))


@regle("STAT-1")
def fiche_plafonnee(j):
    """À la sauvegarde, stats, niveau, expérience et meseta sont ramenés dans les bornes de la classe, et la fiche marquée :
    8 stats, 2 niveau, 4 expérience, 0x20 meseta ; une fiche correcte est copiée telle quelle, sans marque."""
    p = joueur(j)
    st, out = j.b.r32(p + 0x184), DIVERS
    for c in range(9):
        maxi = sept(j, j("class_get_max_stats", c).r[0])
        seuil = j("class_get_exp_for_level", c, 199).r[0]
        j.b.poke(p + CLASSE, bytes([c]))
        bon = [m // 2 for m in maxi] + [40, 12, 345, 6789]
        essais = [(None, 0, 0, 0)]
        for i, m in enumerate(maxi):                 # d'origine, des PV négatifs sont marqués mais pas corrigés
            essais += [(i, 0, 0, 0), (i, m, m, 0), (i, m + 1, m, 8), (i, 32767, m, 8), (i, -1, -1 if i == 3 else 1, 8), (i, -32768, -32768 if i == 3 else 1, 8)]
        essais += [(7, -1, 1, 8), (7, 32767, 32767, 0), (8, -1, 0, 2), (8, 0, 0, 0), (8, 199, 199, 0), (8, 200, 199, 2), (9, -1, 0, 4),
                   (9, seuil, seuil, 0), (9, seuil + 1, seuil, 4), (10, -1, 0, 0x20), (10, 999999, 999999, 0), (10, 1000000, 999999, 0x20)]
        for i, v, want, marque in essais:
            l = list(bon)
            if i is not None:
                l[i] = v
            entree = struct.pack("<8hff3i", *l[:8], 20.0, 10.0, *l[8:])
            j.b.poke(st, entree), j.b.w32(p + FICHE_MARQUES, 0), j.b.poke(out, b"\xEE" * 0x30)
            j("player_clamp_stats_to_class_max", p, out, 0)
            if i is not None:
                l[i] = want
            if j.b.peek(out, 0x28) != struct.pack("<8hff3i", *l[:8], 20.0, 10.0, *l[8:]) + b"\xEE" * 4:
                yield f"classe {c}, champ {i} = {v} : {struct.unpack('<8hff3i', j.b.peek(out, 0x24))}"
            if j.b.r32(p + FICHE_MARQUES) != marque or j.b.peek(st, 0x24) != entree:
                yield f"classe {c}, champ {i} = {v} : marque {j.b.r32(p + FICHE_MARQUES):X}, attendu {marque:X}"


@regle("STAT-2")
def ajouts_plafonnes(j):
    """Ajouter à une stat (matériau, objet, niveau) la garde entre 0 et le maximum de la classe, et rend le trop-plein."""
    p = joueur(j)
    st = j.b.r32(p + 0x184)
    for c, (i, nom) in itertools.product(range(9), enumerate(("atp", "mst", "evp", "hp", "dfp", "ata", "lck"))):
        maxi = sept(j, j("class_get_max_stats", c).r[0])
        j.b.poke(p + CLASSE, bytes([c]))
        for v, n in itertools.product((0, 1, maxi[i] - 2, maxi[i] - 1, maxi[i]), (-50, -1, 0, 1, 2, 2000)):
            if v < 0:
                continue                             # stat sans maximum (TEC des androïdes) : 0 seulement
            l = [5, 6, 7, 8, 9, 10, 11]
            l[i] = v
            j.b.poke(st, struct.pack("<7h", *l))
            x = j("player_add_stat_" + nom, p, n)
            l[i] = max(0, min(maxi[i], v + n))
            trop = v + n - maxi[i] if v + n >= 0 else 0
            if sept(j, st) != tuple(l) or (x.r[0] + 0x8000 & 0xFFFF) - 0x8000 != trop:
                yield f"classe {c}, {nom} {v} + {n} : {sept(j, st)}, rend {x.r[0]:X}"


@regle("STAT-3")
def stats_de_combat(j):
    """PV et PT max, ATP, ESQ, DEF, ATA suivent la fiche ; recalculer ne change rien et garde Shifta et Deband ; pas de PT à un androïde."""
    s, rng = Scene(j), random.Random(6)
    for n in range(120):
        st = dict(atp=rng.randrange(1, 1400), mst=rng.randrange(0, 900), evp=rng.randrange(1, 700), pv=rng.randrange(1, 1500), dfp=rng.randrange(1, 500),
                  ata=rng.randrange(10, 2000), lck=rng.randrange(0, 101), niveau=rng.randrange(200))
        machine, k1, k2 = n % 3 == 0, rng.choice((1.0, 1.45, 1.85)), rng.choice((1.0, 1.45))
        mat, (lo, hi), m2, m3 = (rng.randrange(0, 250), rng.randrange(0, 250)), sorted(rng.sample(range(300), 2)), rng.choice((0, .23, -.4)), rng.choice((0, .36, -.1))
        s.duel(dict(pv=7, pt=3, genre=4 if machine else 1, mat_pv=mat[0], mat_pt=mat[1], m2=m2, m3=m3))
        s.b.poke(STATS_C, stats(**st))
        s.b.poke(DIVERS, struct.pack("<4h", lo, hi, 70, 0)), s.b.poke(DIVERS + 0x40, struct.pack("<6h16xi", 5, 11, 12, 13, 14, 15, 21))
        for fiche in (STATS_C, 0):
            r = j("entity_compute_derived_stats", CIBLE, fiche, DIVERS, DIVERS + 0x40, fargs=[flottant(k1), flottant(k2)]).r[0]
            pv = int(f32(st["pv"] + st["niveau"]) * f32(k1) + mat[0] + 1e-4)
            pt = 0 if machine else int(f32(st["mst"] + st["niveau"]) * f32(k2) + mat[1] + 1e-4)
            b = dict(b_atp=st["atp"] + lo, b_ecart=hi - lo, b_evp=st["evp"] + 5, b_dfp=st["dfp"] + 21, evp=st["evp"] + 5, lck=st["lck"],
                     feu=11, glace=12, foudre=13, lumiere=14, ombre=15, ptmax=pt)
            b |= dict(ata=int((st["ata"] + 70) * 0.1 + 1e-4), atp=b["b_atp"] + part(b["b_atp"], m2), ecart=hi - lo + part(hi - lo, m2), dfp=b["b_dfp"] + part(b["b_dfp"], m3))
            faux = {k: (s.lire(k), v) for k, v in b.items() if s.lire(k) != v}
            if faux or abs(s.lire("pvmax") - pv) > 1 or r != 1:
                yield f"{st}, facteurs {k1} {k2}, matériaux {mat} : (lu, attendu) {faux}, PV max {s.lire('pvmax')} {pv}"
            # une nouvelle fiche remplit PV et PT ; un recalcul n'y touche pas (sauf PT d'un androïde)
            if (s.lire("pv"), s.lire("pt")) != ((s.lire("pvmax"), pt) if fiche else (7, 0 if machine else 3)):
                yield f"recalcul {not fiche} : {s.lire('pv')} PV, {s.lire('pt')} PT"
    for fiche, arme, armure, want in ((0, DIVERS, DIVERS, 0), (STATS_C, 0, DIVERS, 0), (STATS_C, DIVERS, 0, 0), (STATS_C, DIVERS, DIVERS, 1)):
        s.duel(dict(stats=0))
        if j("entity_compute_derived_stats", CIBLE, fiche, arme, armure, fargs=[flottant(1.0)] * 2).r[0] != want:
            yield f"fiche {fiche:X}, attaque {arme:X}, défense {armure:X} : devrait rendre {want}"


@regle("NIV-3")
def montee_de_niveau(j):
    """Le niveau est celui que donne l'expérience, 200 au plus ; les stats sont celles de la classe à ce niveau."""
    p = joueur(j)
    st = j.b.r32(p + 0x184)
    for c in range(9):
        j.b.poke(p + CLASSE, bytes([c]))
        base = sept(j, j("player_get_base_stats", c).r[0])
        seuils = [min(j("class_get_exp_for_level", c, n).r[0], 0x7FFFFFF0) for n in range(200)]
        for n, m in ((-1, 0), (-99, 0), (200, 199), (9999, 199)):
            l = []
            for k in (n, m):
                j("class_stats_add_level_gains", c, k, DIVERS)
                l.append((sept(j, DIVERS), j("class_get_exp_for_level", c, k).r[0]))
            if l[0] != l[1]:
                yield f"classe {c}, niveau {n} : {l[0]}"
        for depart, n in ((0, 0), (0, 1), (0, 2), (0, 17), (0, 120), (0, 199), (30, 31), (30, 30), (198, 199), (199, 199), (50, 20)):
            for exp in (seuils[n], seuils[n] - 1 if n else 0, 99999999 if n == 199 else seuils[n] + 1):
                j("class_stats_add_level_gains", c, depart, DIVERS)
                s = sept(j, DIVERS)
                j.b.poke(st, struct.pack("<8hff3i", *s, 40, 20.0, 10.0, depart, exp, 777)), j.b.w32(p + FICHE_MARQUES, 0)
                j("player_apply_level_ups", p, pas=10**6)
                want = max(depart, max((i for i in range(200) if seuils[i] <= exp), default=0))
                niveau, e, mes = struct.unpack("<3i", j.b.peek(st + 0x18, 12))
                got = sept(j, st)
                j("class_stats_add_level_gains", c, want, DIVERS)
                if (niveau, e, mes) != (want, exp, 777) or got != sept(j, DIVERS) or got[6] != base[6] or j.b.r32(p + FICHE_MARQUES):
                    yield f"classe {c}, niveau {depart}, expérience {exp} : niveau {niveau}, attendu {want}, stats {got}"
    for triche in (1, 0):                            # mémoire basse abîmée : la fiche est marquée (1)
        j.b.w32(0x8C007FFC, triche), j.b.w32(p + FICHE_MARQUES, 0)
        if j("player_apply_level_ups", p, pas=10**6).r[0] != 1 or j.b.r32(p + FICHE_MARQUES) != triche:
            yield f"mémoire basse {triche} : marque {j.b.r32(p + FICHE_MARQUES)}"


@regle("NIV-4")
def annonce_du_niveau(j):
    """Le passage de niveau se fait sur le terrain, chez le joueur local, avec une fenêtre et un paquet 6x30 fidèle ;
    les bonus des objets équipés sont gardés ; revenir à un niveau donne la même fiche."""
    p = joueur(j)
    st, c = j.b.r32(p + 0x184), j("TObjPlayer_get_class", joueur(j)).r[0]
    seuil = [j("class_get_exp_for_level", c, n).r[0] for n in range(200)]
    vraie = j.b.peek(st, 0x24)
    niv = struct.unpack_from("<i", vraie, 0x18)[0]
    for terrain, local, plus in itertools.product((0, 1), (0, 1), (0, 1, 2, 5)):
        pret(j, p, terrain)
        j.faux({"is_current_area_field": terrain, "TWindowSetLevelUp_create": 0, "send_subcommand": 0})
        j.b.w32(LOCAL, 0 if local else 3), j.b.poke(st, vraie), j.b.w32(st + 0x1C, seuil[niv + plus])
        x = j("player_check_level_up", p, pas=10**6)
        monte = plus if terrain and local else 0
        env = appels(x, "send_subcommand")
        s, lv = sept(j, st), j.b.r32(st + 0x18)
        if lv != niv + monte or (len(env), len(appels(x, "TWindowSetLevelUp_create"))) != ((1, 1) if monte else (0, 0)):
            yield f"terrain {terrain}, local {local}, +{plus} : niveau {lv}, {len(env)} paquets"
        elif monte:
            b = lu(j, env[0][0], 20)
            if b[:2] != b"\x30\x05" or struct.unpack("<8h", b[4:]) != (*s[:6], lv, 0):
                yield f"paquet 6x30 {b.hex()}, fiche {s}, niveau {lv}"
            j("class_stats_add_level_gains", c, niv, DIVERS)
            a = sept(j, DIVERS)
            j("class_stats_add_level_gains", c, lv, DIVERS)
            gain = [q - r for q, r in zip(sept(j, DIVERS), a)]
            if [q - r for q, r in zip(s, sept7(vraie))] != gain:
                yield f"+{plus} : les objets équipés faussent la fiche : {sept7(vraie)} -> {s}, gains {gain}"
        elif j.b.peek(st, 0x1C) != vraie[:0x1C]:
            yield f"terrain {terrain}, local {local}, +{plus} : stats changées"
    # treize objets équipés : leurs bonus sont ôtés avant de monter, puis remis
    ote, remis = "TEffFreeze_ctor", "TTecZondeEff_ctor2"
    j.b.w32(DIVERS, *[noms()["TLightFlash_ctor"]] * 40)
    j.b.w32(DIVERS + 8 + 4 * 21, noms()[remis], noms()[ote])
    pret(j, p)
    j.b.w32(LOCAL, 0), j.b.poke(st, vraie), j.b.w32(st + 0x1C, seuil[niv + 1])
    for marques, n in ((0xC, 13), (4, 0), (8, 0)):
        j.b.poke(ARME, bytes(0x200)), j.b.w32(ARME + 0x18, DIVERS), j.b.w32(ARME + OBJET_MARQUES, marques)
        j.faux({"is_current_area_field": 1, "TWindowSetLevelUp_create": 0, "send_subcommand": 0, "TObjPlayer_get_equipped_item": ARME,
                ote: 0, remis: 0, "TLightFlash_ctor": 1})
        x = j("player_check_level_up", p, pas=10**6)
        suite = [k for k, _g in itertools.groupby(y[0] for y in x.journal if y[0] in (noms()[ote], noms()[remis]))]
        if [len(appels(x, k)) for k in (ote, remis)] != [n, n] or suite != [noms()[ote], noms()[remis]][:2 * n]:
            yield f"objets de marques {marques:X} : {len(appels(x, ote))} bonus ôtés, {len(appels(x, remis))} remis"


def sept7(b):
    return struct.unpack_from("<7h", b)


@regle("MORT-1")
def mort_et_retour(j):
    """Mort : 0 PV, états effacés, meseta porté perdu ; réanimation : PV et PT pleins, ou 1 PV en Ultimate hors quête."""
    p = joueur(j)
    st = j.b.r32(p + 0x184)
    for drap in (0, 2, 0x20):
        pret(j, p)
        j.b.w32(p + 0x34, drap), j.b.w32(p + 0x5C8, 60), j.b.w32(p + 0x580, *[flottant(1.0)] * 3)
        j("player_mark_dead", p)
        if j.b.r32(p + 0x5C8) or any(j.b.peek(p + 0x580, 12)):
            yield "mort : encore invincible, ou en mouvement"
        f, pv = j.b.r32(p + 0x34), struct.unpack("<h", j.b.peek(p + 0x330, 2))[0]
        if f != MORT or pv or j.b.r32(st + 0x20):
            yield f"mort : drapeaux {f:X}, {pv} PV, {j.b.r32(st + 0x20)} meseta"
    for dif, quete, terrain, bataille, typ in itertools.product(range(4), (0, 1), (0, 1), (0, 1), (1, 3)):
        pret(j, p, terrain)
        j.faux({"battle_rules_get_enabled": bataille})
        for a, v in ((DIFF, dif), (EN_QUETE, quete), (p + 0x34, MORT), (p + 0x330, 0)):
            j.b.w32(a, v)
        j.b.poke(p + 0x308, struct.pack("<h", typ)), j.b.poke(p + 0x198, struct.pack("<2h", 321, 123))
        for nom in ("TObjPlayer_revive", "Player_revive"):
            j(nom, p)
            pv, pt = struct.unpack("<2h", j.b.peek(p + 0x330, 4))
            dur = dif == 3 and not quete and terrain and not bataille and typ != 3
            if pv != (1 if dur else 321) or not dur and pt != 123 or j.b.r32(p + 0x34) & MORT:
                yield f"{nom}, difficulté {dif}, quête {quete}, terrain {terrain}, bataille {bataille}, type {typ} : {pv} PV, {pt} PT"


# ---- coups du joueur, jauge de Photon Blast --------------------------------------------------------------------
CHERCHER = struct.pack("<6HI", 0x6043, 0xC90F, 0x4008, 0xD101, 0x000B, 0x001E, DIVERS + 0x400)   # rend table[id & 15]


@regle("COUP-1")
def coups_du_joueur(j):
    """Une attaque normale ou forte essaie chaque cible une fois, 10 au plus, avec le facteur de son type et de son rang ;
    d'origine, une cible disparue arrête la liste : les suivantes ne sont pas touchées."""
    p = joueur(j)
    pret(j, p)
    s = Scene(j)
    j.b.poke(noms()["get_hittable_entity_by_id"], CHERCHER)
    puis, prec, combo = ([en_flottant(j.b.r32(a + 4 * i)) for i in range(3)] for a in (0x8C2F2E0C, 0x8C2F2E18, 0x8C2F2E24))
    camp = j.b.r32(j.b.r32(p + 0xDC) + 0x18) & 6
    for typ, rang, n, trou, touche in itertools.product((0, 1, 2), (0, 1, 2, 7), (0, 1, 3, 10, 11, -1), (None, 1), (0, 1)):
        s.duel(dict(id=ENNEMI), spheres=[(camp, 0.0)])
        j.b.poke(DIVERS + 0x400, struct.pack("<16I", *[0 if i == trou else CIBLE for i in range(16)]))
        j.b.poke(p + 0x754, struct.pack("<h", typ)), j.b.poke(p + 0x764, struct.pack("<h", rang)), j.b.poke(p + 0x302, b"\0\0")
        j.b.w32(p + 0x784, n, *range(10))
        s.hasard(0.5, TObjAction_roll_hit=touche, TObjAction_take_physical_damage=0, TObjAction_receive_player_attack=0, TObjAction_apply_knockback=0,
                 TObjAction_show_miss_at_sphere=0, player_play_weapon_hit_se=0, battle_score_add_damage_taken=0, TObjPlayer_get_equipped_item=0)
        x = j("TObjPlayer_process_attack_hits", p)
        vus = n if 0 <= n <= 10 else 0
        if trou is not None and vus > trou:
            vus = trou
        jets, coups = appels(x, "TObjAction_roll_hit"), appels(x, "TObjAction_take_physical_damage")
        fort, rate = appels(x, "TObjAction_receive_player_attack"), appels(x, "TObjAction_show_miss_at_sphere")
        want = (vus * (1 if touche or typ != 2 else 2), vus * touche * (typ != 2), vus * touche * (typ == 2), vus * (not touche),
                vus * touche * (typ == 1))
        if (len(jets), len(coups), len(fort), len(rate), len(appels(x, "TObjAction_apply_knockback"))) != want or x.r[0] != (vus > 0 and touche):
            yield f"type {typ}, rang {rang}, {n} cibles, trou {trou}, touche {touche} : {len(jets)} jets, {len(coups)} coups, {len(fort)} spéciaux, rend {x.r[0]}"
    for pk, typ_j, marque, n in ((0, 1, camp ^ 2, 0), (0, 1, camp ^ 4, 0), (0, 1, camp, 3), (1, 2, camp, 0), (1, 2, camp | 0x4000, 3), (1, 1, camp, 3)):
        s.hasard(0.5, TObjAction_roll_hit=1, TObjAction_take_physical_damage=0, player_play_weapon_hit_se=0, TObjPlayer_get_equipped_item=0)
        s.duel(spheres=[(marque, 0.0)])              # autre camp que le joueur, ou mode PK sans la marque 0x4000 : pas de coup
        j.b.poke(DIVERS + 0x400, struct.pack("<16I", *[CIBLE] * 16))
        j.b.w32(p + 0x784, 3, 0, 1, 2), j.b.w32(p + 0x7B0, pk), j.b.poke(p + 0x308, struct.pack("<h", typ_j)), j.b.poke(p + 0x754, b"\0\0")
        if len(appels(j("TObjPlayer_process_attack_hits", p), "TObjAction_roll_hit")) != n:
            yield f"PK {pk}, joueur {typ_j}, sphère {marque:X} : pas {n} jets"
    j.b.w32(p + 0x7B0, 0), j.b.poke(p + 0x308, struct.pack("<h", 1))
    for typ, rang in itertools.product((0, 1), (0, 1, 2)):      # facteur du jet : au tirage 0,5, la limite d'ESQ le donne
        fac = prec[typ] * combo[rang]
        for evp, want in ((int((fac * 100 - 50) * 5) - 3, 1), (int((fac * 100 - 50) * 5) + 3, 0)):
            s.hasard(0.5, battle_score_add_damage_taken=0, TObjPlayer_get_equipped_item=0, player_play_weapon_hit_se=0)
            s.duel(dict(b_evp=evp, b_dfp=0), spheres=[(camp, 0.0)])
            j.b.poke(DIVERS + 0x400, struct.pack("<I", CIBLE)), j.b.w32(p + 0x784, 1, 0)
            j.b.poke(p + 0x754, struct.pack("<h", typ)), j.b.poke(p + 0x764, struct.pack("<h", rang))
            j.b.poke(p + 0x1AA, struct.pack("<5h", 500, 0, 0, 0, 100)), j.b.poke(p + 0x1B4, b"\0\0"), j.b.poke(p + 0x1C0, bytes(10))
            x = j("TObjPlayer_process_attack_hits", p)
            if x.r[0] != want or abs(1000 - s.lire("pv") - want * int(100 * puis[typ])) > 1 or tirages(x) != 1 + 2 * want:
                yield f"type {typ}, rang {rang}, ESQ {evp} : rend {x.r[0]}, {1000 - s.lire('pv')} dégâts, {tirages(x)} tirages"


@regle("PB-1")
def jauge_photon(j):
    """Jauge : 0 à 100, puis 400 en chaîne ; « prêt » envoyé une fois en atteignant 100, « plus prêt » en repassant dessous."""
    envois = {"send_photon_blast_ready_6x39": 0, "send_clear_photon_blast_ready_6x3A": 0}
    j.faux(envois)
    for g, v in itertools.product((0.0, 0.5, 60.0, 99.5, 100.0, 250.0, 399.0, 400.0), (0.0, 0.25, 0.5, 40.0, 150.0, 1000.0)):
        for nom, want in (("photon_gauge_add", g if g >= 100 else min(100.0, g + v)),
                          ("photon_gauge_add_chain", min(400.0, g + v) if g >= 100 else min(100.0, g + v)), ("photon_gauge_subtract", g - v)):
            if nom == "photon_gauge_subtract" and g >= 100 and v > g:
                continue                             # d'origine, une jauge pleine peut passer sous 0 (retraits du jeu : 10 par 10)
            j.b.poke(DIVERS, bytes(0x100))
            j.b.poke(DIVERS + 0x3C, struct.pack("<Hxxf", 2, g))
            x = j(nom, DIVERS, fargs=[flottant(v)])
            got = en_flottant(j.b.r32(DIVERS + 0x40))
            env = [len(appels(x, n)) for n in envois]
            if "subtract" in nom and x.r[0] != (want >= 0):
                yield f"{nom} {g}, {v} : rend {x.r[0]}"
            if "subtract" in nom and g >= 100:       # marque de chaîne pleine, ôtée sous 400
                j.b.w32(DIVERS + 0x50, 3)
                j(nom, DIVERS, fargs=[flottant(v)])
                if j.b.r32(DIVERS + 0x50) != (0x80000003 if want < 100 else 1 if want < 400 else 3):
                    yield f"{nom} {g}, {v} : marques {j.b.r32(DIVERS + 0x50):X}"
            if got != max(0.0, want) or env != [int(g < 100 <= got), int(got < 100 <= g)]:
                yield f"{nom} {g}, {v} : {got}, paquets {env}"
            if bool(j.b.r32(DIVERS + 0x50) & 0x80000000) != (sum(env) > 0 or "chain" in nom and g >= 100 and g < 400 and got == 400):
                yield f"{nom} {g}, {v} : drapeaux {j.b.r32(DIVERS + 0x50):X}"
    s = Scene(j)
    for niv, d in itertools.product((-3, 0, 1, 50, 199, 250), (0, 1, 300, 20000)):
        s.duel(sc=dict(niveau=niv))
        r = en_flottant(j("damage_to_level_ratio", CIBLE, d).f[0])
        if not proche(r, d / ((max(0, min(199, niv)) + 1) * 15)):
            yield f"niveau {niv}, {d} dégâts : jauge +{r}"


@regle("PB-2")
def puissance_photon(j):
    """Puissance du Photon Blast : nulle sans mag, croît avec la synchro et le QI ; le soutien est plafonné à 20."""
    s = Scene(j)
    s.duel()
    j.b.w32(DIVERS + 0x3C, SOURCE)
    fac = {0: ("atp", .025, 2.5), 1: ("evp", .15, 15), 2: ("atp", .075, 7.5), 3: ("ata", .075, 7.5), 4: (None, 0, .5), 5: (None, 0, .1)}
    for (t, (champ, a, b)), syn, qi, base in itertools.product(fac.items(), (0, 60, 120), (0, 90, 200, 250), (0.0, 33.0)):
        j.b.poke(ARME + 0x1E4, struct.pack("<2h", qi, syn))
        for mag in (0, ARME):
            j.faux({"TObjPlayer_get_equipped_item": mag})
            r = en_flottant(j("photon_blast_compute_power", DIVERS, t, fargs=[flottant(base)]).f[0])
            st = s.lire(champ, SOURCE) if champ else 0
            want = 0 if not mag else min(20.0, qi * b) if t == 5 else st * syn * a + qi * b + base
            if not proche(r, want):
                yield f"type {t}, synchro {syn}, QI {qi} : {r}, attendu {want}"


# ---- hasard ----------------------------------------------------------------------------------------------------
@regle("ALEA-2")
def tirages_par_action(j):
    """Nombre de tirages par action, avec le vrai générateur : le même quelle que soit la difficulté."""
    s = Scene(j)
    actions = [("jet de précision", 1, lambda: j("TObjAction_roll_hit", CIBLE, SOURCE, 0, fargs=[flottant(1.0)])),
               ("coup sans sphère touchée", 1, lambda: s.coup()), ("coup, 1 sphère", 2, lambda: s.coup()), ("coup, 3 sphères", 4, lambda: s.coup()),
               ("coup trop faible", 1, lambda: s.coup()), ("coup sur cible cachée", 1, lambda: s.coup()),
               ("glace", 1, lambda: s.attaque(2, 50.0)), ("foudre", 1, lambda: s.attaque(3, 50.0)), ("Megid", 1, lambda: s.attaque(5, 50.0))]
    actions += [(f"attaque {g}", 0, lambda g=g: s.attaque(g, 50.0)) for g in range(21) if g not in (2, 3, 5)]
    for nom, n, f in actions:
        etats = {0: set(), 1: set()}                 # client de l'attaquant, autres clients
        for local, dif in itertools.product((0, 1, 3), (0, 3)):
            s.duel(dict(pv=9999, pvmax=9999, b_dfp=9000 if "faible" in nom else 0, drap=CACHE if "cachée" in nom else 0), dict(b_atp=500),
                   [(MARQUE * ("sans" not in nom), 0.0)] * (3 if "3" in nom else 1))
            s.b.w32(LOCAL, local), s.b.w32(DIFF, dif)
            j.faux(dict.fromkeys(EFFETS, 0) | {"get_current_sequence": JEU})
            j("PSOV2Encryption_init", CIBLE + 0x1D4, 77), j("PSOV2Encryption_init", DIVERS, 77, suite=True)
            s.b.poke(CIBLE + 0x1D4, s.b.peek(CIBLE + 0x1D4, 0xE8)), s.b.poke(DIVERS, s.b.peek(DIVERS, 0xE8))
            f()
            etats[local != 0].add(s.b.peek(CIBLE + 0x1D4, 0xE8))
        for autre, e in etats.items():               # d'origine, gel, choc et Megid ne sont tirés que chez l'attaquant
            j("PSOV2Encryption_init", DIVERS, 77)
            for _ in range(0 if autre and nom in ("glace", "foudre", "Megid") else n):
                j("PSOV2Encryption_next", DIVERS, suite=True)
            if e != {s.b.peek(DIVERS, 0xE8)}:
                yield f"{nom}, {'autre client' if autre else 'attaquant'} : le générateur de la cible n'a pas avancé comme prévu"
