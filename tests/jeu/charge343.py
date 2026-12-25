#!/usr/bin/env python3
"""Phase 343 (docs/dc/542-charge-memoire.md) : charge de la mémoire en plein combat, quatre personnages (Flycast, hors ligne).

  python3 -I tests/jeu/charge343.py --image DISC.gdi --sortie DIR --nom N --quete labo431 7 [autres étages]
  python3 -I tests/jeu/charge343.py --image DISC.gdi --sortie DIR --nom N 7:4:0 ...            jeu libre, épisode 2
  python3 -I tests/jeu/charge343.py --image DISC.gdi --sortie DIR --nom N --episode 1 2:0:0 ...
      [--equipe A,B,C,D] [--salles 4] [--ecran 95] [--coeurs 4-9]

Étapes, chacune avec ses creux : chargement (seul), vagues (toutes les vagues de toutes les salles créées par la fonction du jeu, ce qu'il
ne fait jamais : un majorant), arrivées (trois équipiers PNJ, un par un, au milieu des monstres), combat (les PNJ se battent, le joueur
frappe, une technique de niveau 30 toutes les dix images, monstres tenus en vie), morts (PV à 1 : morts et butin, deux fois).
--salles 4 : seulement la plus grosse vague des quatre salles les plus denses, le plus que quatre joueurs séparés peuvent réveiller.
Relevés : charge343.s, posé sur syMalloc et THeap_heap_alloc. Un refus = une allocation rendue nulle. Rien n'est écrit sur le disque."""
import argparse
import collections
import json
import math
import pathlib
import struct
import subprocess
import sys
import tempfile
import time

ICI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "tools"), str(ICI.parents[1] / "tools" / "dc")]
import ta340 as T  # noqa: E402

SONDE, ETAT, JOURNAL = 0x8DF40000, 0x8DF41000, 0x8DF41100
SYMALLOC, TABLE = 0x8C379C6A, 0x8C379CC4                    # l'original ; le mot qui mène à la table des fonctions
ALLOC, ALLOC_N = 0x8C122AC8, 0x44                           # THeap_heap_alloc (sans adresse relative au PC)
VAGUE = 0x8C09E638                                          # map_enemy_sets_spawn_wave(salle, vague)
CAMERA = 0x8C47F984                                         # position de la caméra
SETS, COMPTES = 0x8C47F754, 0x8C47F7A0                      # map_enemy_sets, map_enemy_set_counts
CHARGE_EN_COURS = 0xBC4                                     # joueur : requête de modèle en cours
# technique d'attaque : (création, liste de cibles en 3e argument) ; adresses de puissance302
TECHNIQUES = [(0x8C0B24F4, False), (0x8C0B8004, True), (0x8C0B1E04, True), (0x8C0B79A4, False), (0x8C0B2D2C, True), (0x8C0B8FCC, False),
              (0x8C0B5904, True)]
LOURDE = "RAcaseal,FOnewm,RAcaseal,FOmar"


def assembler():
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        subprocess.run(["sh-elf-as", "--isa=sh4", "-little", "-o", d / "c.o", ICI / "charge343.s"], check=True)
        subprocess.run(["sh-elf-objcopy", "-O", "binary", "-j", ".text", d / "c.o", d / "c.bin"], check=True)
        nm = subprocess.run(["sh-elf-nm", d / "c.o"], check=True, capture_output=True, text=True).stdout
        sym = {l.split()[2]: int(l.split()[0], 16) for l in nm.splitlines()}
        return (d / "c.bin").read_bytes()[:sym["copie"]], sym


def saut(vers):
    """mov.l @(4,PC),r0 ; jmp @r0 ; nop ; nop ; adresse : 12 octets, à une adresse multiple de 4."""
    return struct.pack("<4HI", 0xD001, 0x402B, 0x0009, 0x0009, vers)


class Charge(T.Mesure):
    def poser(self):
        p, (code, sym) = self.p, assembler()
        avant = p.lire(ALLOC, ALLOC_N)
        if struct.unpack_from("<H", avant)[0] != 0x5142:
            raise self.P.Panne("THeap_heap_alloc : code inattendu")
        b = code.ljust(sym["copie"], b"\0") + avant
        self.L.ecrire(p, SONDE, b)
        self.L.ecrire(p, JOURNAL, bytes(0x400))
        self.zero()
        self.L.ecrire(p, ALLOC, saut(SONDE + sym["ob"]))
        self.sy = SONDE + sym["sy"]
        self.brancher()

    def brancher(self):
        """Le mot de syMalloc dans sa table ; reposé à chaque étage si le jeu l'a refait."""
        p = self.p
        t = p.r32(p.r32(TABLE))
        if p.r32(t) not in (SYMALLOC, self.sy):
            raise self.P.Panne(f"table de syMalloc : {p.r32(t):08X}")
        p.w32(t, self.sy)

    def zero(self):
        self.L.ecrire(self.p, ETAT, struct.pack("<8I", 0, 0, 0, 0, 0xFFFFFFFF, 0xFFFFFFFF, 0, 0) * 2 + bytes(0x40))

    def relever(self, etape, **k):
        """Creux depuis le dernier relevé, puis remise à zéro."""
        p = self.p
        w = struct.unpack("<17I", p.lire(ETAT, 68))
        r = dict(quoi="etape", plan=self.plan, etape=etape, refus=w[0], refus_objets=w[8], allocations=[w[3], w[11]], **k)
        if w[3]:
            r.update(tas=w[4] * 32, bloc=w[5] * 32, tas_fin=w[6] * 32, bloc_fin=w[7] * 32, demande=w[16])
        if w[11]:
            r.update(objets=w[12], bloc_objets=w[13], objets_fin=w[14])
        if w[0]:
            r["dernier"] = [w[1], hex(w[2])]
        if w[8]:
            r["dernier_objets"] = [w[9], hex(w[10])]
        r["ta"], self.pic = max(self.pic, self.volume()), 0          # pire volume du TA depuis le dernier relevé, caméra en place
        if self.trajet:
            r["ta_trajet"], self.trajet = self.trajet, 0
        r["monstres"], r["equipe"] = len(self.monstres()), sum(bool(self.joueur(n)) for n in range(4))
        self.noter(**r)
        self.releves.append(r)
        print("  ", json.dumps(r, ensure_ascii=False), flush=True)
        self.brancher()
        self.zero()
        if p.r32(self.V.ETAGE) != self.sur:
            self.releves.pop()
            raise self.P.Panne(f"{etape} : le joueur n'est plus à l'étage {self.sur}")
        return r

    pic = trajet = 0

    def volume(self):
        """Pire volume du TA depuis le dernier appel (sonde de la phase 316), puis remise à zéro."""
        v = self.p.r32(T.ETAT + 0x268)
        self.p.w32(T.ETAT + 0xC, 1)
        self.p.images(2)
        return round(v / T.TA, 3)

    def suivre(self, bas=None):
        """Après une téléportation du banc : la caméra met une centaine d'images ou plus à rejoindre le joueur et voit l'étage de loin.
        Ce trajet est compté à part (ta_trajet, doc 548) ; fini quand la caméra est à moins de 100 du joueur."""
        for n in range(20):
            self.tenir_pv(30, bas)
            if math.dist(struct.unpack("<3f", self.p.lire(CAMERA, 12)), self.pos(self.joueur())) < 100:
                break
        else:
            raise self.P.Panne("la caméra ne rejoint pas le joueur")
        self.trajet = max(self.trajet, self.volume())

    def monstres(self):
        moi = {self.joueur(n) for n in range(4)}
        return [o for o, x in self.B.dc_monstres(self.p, self.joueur()) if o not in moi]

    def photo(self, s):
        pathlib.Path(self.p.photo("c343")).replace(self.a.sortie / f"{self.a.nom}-{self.plan.replace(':', '-')}-{s}.png")

    def tenir_pv(self, images, bas=None, frappe=False):
        """images de jeu, avec un coup du joueur si frappe ; PV des quatre à 30000 (soixante monstres tuent en une image, et un mort rentre en ville) ; PV des monstres au plus haut, ou à bas."""
        p, d, a = self.p, self.B.DC, 1 << self.P.BOUTONS["A"]
        eux = "{" + ",".join(map(str, self.eux)) + "}"
        nous = "{" + ",".join(str(self.joueur(n)) for n in range(4) if self.joueur(n)) + "}"
        haut = f"m.read16(o + {d['pvmax']})" if bas is None else str(bas)
        p.lua(f"""local m, E, N, L = flycast.memory, {eux}, {nous}, {{}}
          return function(k)
            if {str(frappe).lower()} then
              if k == 1 then flycast.input.pressButtons(1, {a}) elseif k == 6 then flycast.input.releaseButtons(1, {a}) end end
            for _, o in ipairs(N) do m.write16(o + {d['pvmax']}, 30000) m.write16(o + {d['pv']}, 30000) end
            -- un monstre mort rend sa mémoire : écrire à sa vieille adresse abîme l'objet qui l'a reprise (jeu figé, doc 542)
            L = {{}}
            for i = 0, math.min(m.read32({self.B.DC_NB}), 400) - 1 do L[m.read32({self.B.DC_ENTITES} + 4 * i)] = true end
            for _, o in ipairs(E) do if L[o] and m.read16(o + {d['pv']}) > 0 then m.write16(o + {d['pv']}, {haut}) end end
            return k >= {images} end""", 60 + images / 10)

    def aller_a(self, x, y, z, n=0):
        self.B.dc_ecrire(self.p, self.joueur(n) + self.B.DC["pos"], struct.pack("<3f", x, y, z))

    def foule(self):
        """Position du monstre qui a le plus de voisins à moins de 150."""
        self.eux = self.monstres()
        ps = [self.pos(o) for o in self.eux]
        return max(ps, key=lambda a: sum(math.dist(a, b) < 150 for b in ps)) if ps else self.pos(self.joueur())

    def arrivees(self):
        """Équipiers PNJ (paquet 0x69, commande 0 : ils suivent et se battent), un par un ; attend le modèle de chacun."""
        p, base = self.p, self.p.lire(self.joueur() + 0x7E4, 0x50)
        for k, e in enumerate(self.equipe[1:], 1):
            if self.joueur(k):
                continue
            self.L.ecrire(p, 0x8C4E8C54, self.visuel(base, e))
            p.w32(0x8C4E8CA4, 1)
            self.L.ecrire(p, self.L.TAMPON, struct.pack("<BBH4H", 0x69, 3, 0, 0, k, 0, self.a.gabarit))
            self.L.appeler(p, 0x8C110984, self.L.TAMPON)
            n = 0
            while n < 40 and (not self.joueur(k) or p.r32(self.joueur(k) + CHARGE_EN_COURS)):
                self.tenir_pv(30)
                n += 1
            self.tenir_pv(120)
            self.relever(f"arrivee {k} {e[0]}", charge=bool(self.joueur(k)) and not p.r32(self.joueur(k) + CHARGE_EN_COURS), attente=n * 30)

    def combat(self, tours, bas=None):
        """Techniques de niveau 30 lancées par les quatre à tour de rôle, là où sont les monstres ; le joueur frappe."""
        p, n = self.p, 0
        for t in range(tours):
            if t % 5 == 0:
                q, self.pic = self.foule(), max(self.pic, self.volume())
                for k in range(4):
                    if self.joueur(k):
                        self.aller_a(q[0] + 14 * math.cos(k * math.pi / 2), q[1] + 1, q[2] + 14 * math.sin(k * math.pi / 2), k)
                self.suivre(bas)
            for k in range(4):
                j = self.joueur(k)
                if not j:
                    continue
                if not self.a.techniques:
                    self.tenir_pv(10, bas, frappe=k == 0)
                    continue
                fn, liste = TECHNIQUES[self.a.techniques[n % len(self.a.techniques)]]
                n += 1
                self.L.ecrire(p, self.L.TAMPON, struct.pack("<3f", q[0], q[1] + 8, q[2]) + bytes(4) + bytes(0x100))
                self.L.appeler(p, fn, *((j, self.L.TAMPON, self.L.TAMPON + 0x10, 29) if liste else (j, self.L.TAMPON, 29)))
                self.tenir_pv(9, bas, frappe=k == 0)

    def salles_vagues(self, etage):
        p = self.p
        debut = sum(p.r32(COMPTES + 4 * f) for f in range(etage))
        b = p.lire(p.r32(SETS) + 0x48 * debut, 0x48 * p.r32(COMPTES + 4 * etage)) if p.r32(COMPTES + 4 * etage) else b""
        return collections.Counter(struct.unpack_from("<2H", b, i + 0xC) for i in range(0, len(b), 0x48)), len(b) // 0x48

    def etapes(self, etage):
        p = self.p
        self.relever("chargement")
        sv, total = self.salles_vagues(etage)
        if self.a.salles:
            par = {}
            for (salle, v), n in sv.items():
                par[salle] = max(par.get(salle, (0, 0)), (n, v))
            sv = {(s, v): n for s, (n, v) in sorted(par.items(), key=lambda x: -x[1][0])[:self.a.salles]}
        for salle, v in sv:
            self.L.appeler(p, VAGUE, salle, v)
            p.images(4)
        self.foule()
        self.tenir_pv(120)
        self.photo("vagues")
        self.relever("vagues", vagues=len(sv), creees=sum(sv.values()), places=total)
        q = self.foule()
        self.aller_a(q[0], q[1] + 1, q[2] + 12)
        self.suivre()
        self.arrivees()
        self.combat(10)
        self.photo("combat")
        self.combat(10)
        self.relever("combat")
        for k in range(2):
            self.combat(5, 1)
            self.relever(f"morts {k + 1}")

    def charger(self, etage):
        """Tout le banc sur l'étage où l'on est (le chargement vient d'avoir lieu, sonde remise à zéro avant)."""
        p, self.releves, self.eux, self.sur, t0 = self.p, [], [], etage, time.time()
        self.brancher()
        for w, o in T.EMISSION.items():
            if p.r32(w) != o:
                p.w32(w, o)
        self.L.installer(p)
        total = self.salles_vagues(etage)[1]
        fini = True
        try:
            self.etapes(etage)
        except self.P.Panne as e:
            fini = str(e)
            v = p.r32(0x8C58C960)
            p.images(120)
            j = self.joueur()
            self.photo("interrompu")
            self.noter(quoi="interrompu", plan=self.plan, erreur=fini, etage=p.r32(self.V.ETAGE), images_dessinees=p.r32(0x8C58C960) - v, joueur=hex(j),
                       pv=j and p.r32(j + self.B.DC["pv"]) & 0xFFFF, etat=j and hex(p.r32(j + 0x34)), mode=[p.r32(self.V.MODE + 4 * i) for i in range(6)])
            print("  INTERROMPU", e, flush=True)
        normal = self.releves
        mini = lambda c, l: min((r[c] for r in l if c in r), default=None)                  # noqa: E731
        bilan = dict(quoi="bilan", plan=self.plan, variante=p.r32(self.V.VARIANTE), equipe=self.a.equipe, refus=sum(r["refus"] for r in normal),
                     refus_objets=sum(r["refus_objets"] for r in normal), tas=mini("tas", normal), bloc=mini("bloc", normal), objets=mini("objets", normal),
                     bloc_objets=mini("bloc_objets", normal), demande=max(r.get("demande", 0) for r in normal[1:]) if normal[1:] else None, ta=max((r["ta"] for r in normal[1:]), default=None), ta_trajet=max((r.get("ta_trajet", 0) for r in normal[1:]), default=None), monstres=max(r["monstres"] for r in normal), places=total,
                     quatre=max(r["equipe"] for r in normal), complets=all(r.get("charge", True) for r in normal), fini=fini, duree=round(time.time() - t0))
        self.noter(**bilan)
        j = struct.unpack("<I", p.lire(JOURNAL, 4))[0]
        if j:
            l = [struct.unpack("<3I", p.lire(JOURNAL + 16 + 16 * i, 12)) for i in range(min(j, 64))]
            self.noter(quoi="refus", plan=self.plan, liste=[["objets" if e != ETAT else "tas", t, hex(a)] for e, t, a in l])
            self.L.ecrire(p, JOURNAL, bytes(0x400))
        print(json.dumps(bilan, ensure_ascii=False), flush=True)

    def tout(self, plans):
        import quete341
        self.sonde = T.construire(self.a.sortie / self.a.nom)
        with self.P.Partie(str(self.a.image), f"c343-{self.a.nom}", self.a.ecran, self.a.coeurs) as p:
            if self.a.episode == 1:
                self.p = p
                T.poser_sonde(p, *self.sonde)
                p.w32(0x8C034CE4, 0xE001000B)
                p.w32(0x8C034CE8, 0x00090009)
                p.images(60)
                p.accelerer()
                self.B.dc_menu(p, self.V, 1)
                f, a = self.C.fiche(p), self.F.APPARENCE
                f[a:a + 0x50] = self.visuel(f[a:a + 0x50], self.equipe[0])
                self.C.poser_fiche(p, f)
            else:
                self.ouvrir(p)
            self.plan = "pose"
            self.poser()
            if self.a.quete:
                self.prendre(self.a.quete)
            for q in plans:
                self.plan = f"{self.a.quete}@{q[0]}" if self.a.quete else f"{'ep1-' if self.a.episode == 1 else ''}{q[0]}:{q[1]}:{q[2]}"
                print(self.plan, flush=True)
                self.brancher()
                self.zero()
                try:
                    if self.a.quete:
                        quete341.aller(p, q[0])
                    else:
                        self.B.dc_aller(p, self.V, q[0], (q[1], q[2]))
                        p.images(300)
                    self.charger(q[0])
                except self.P.Panne as e:
                    self.noter(quoi="panne", plan=self.plan, erreur=str(e))
                    print("PANNE", self.plan, e, flush=True)
                    if p.p.poll() is not None:
                        break


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plans", nargs="+")
    ap.add_argument("--image", required=True, type=pathlib.Path)
    ap.add_argument("--sortie", required=True, type=pathlib.Path)
    ap.add_argument("--nom", required=True)
    ap.add_argument("--quete")
    ap.add_argument("--episode", type=int, default=2, choices=(1, 2))
    ap.add_argument("--equipe", default=LOURDE, help="quatre classes, le joueur d'abord")
    ap.add_argument("--gabarit", type=int, default=1, help="modèle de PNJ du jeu (armes, techniques)")
    ap.add_argument("--salles", type=int, default=0, metavar="N", help="seulement la plus grosse vague des N salles les plus denses")
    ap.add_argument("--techniques", type=lambda t: [int(x) for x in t.split(",") if x], default=list(range(len(TECHNIQUES))),
                    help="rangs dans TECHNIQUES (vide : aucune)")
    ap.add_argument("--ecran", type=int, default=95)
    ap.add_argument("--coeurs", default="4-9")
    a = ap.parse_args()
    if not 93 <= a.ecran <= 99:
        ap.error("écran :93 à :99")
    if T.REPO in a.sortie.resolve().parents:
        ap.error("--sortie hors du dépôt")
    a.sortie.mkdir(parents=True, exist_ok=True)
    a.image = a.image.resolve()
    T.EQUIPES[a.equipe] = [(c, -1) for c in a.equipe.split(",")]
    return Charge(a, T.Image(a.image)).tout([tuple(int(x, 0) for x in q.split(":")) for q in a.plans])


if __name__ == "__main__":
    sys.exit(main())
