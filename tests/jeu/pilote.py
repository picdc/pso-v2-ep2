"""Flycast piloté sur un écran virtuel (phase 160, lot 9). Rien ne s'affiche sur le bureau.

Chaque Partie a son dossier (réglages, cartes mémoire, états), son écran Xvfb et ses processus ; elle n'arrête que les
siens. Écran et dossier sont pris de façon sûre (phase 425) : deux suites en parallèle ne se gênent pas. Flycast tourne sans aucun réseau (espace réseau vide) : « Enable = no » ne suffit pas, son modem émulé se
connecte par Internet (DCNet) à un vrai serveur.

Par défaut (phase 484, docs/dc/630-gel-console.md) : le Flycast STRICT, qui émule les caches du SH-4 et s'arrête, comme la console,
sur un accès mémoire mal aligné. PSO_FLYCAST=normal : le Flycast installé, plus rapide, qui ne voit pas ces fautes.
Construction : tests/jeu/flycast_strict/construire.sh. Réglages : tests/jeu/flycast_strict/README.md. Les ordres passent par le Lua intégré à Flycast (flycast.lua), exécutés entre deux images du jeu."""
import fcntl
import os
import pathlib
import re
import select
import shutil
import signal
import socket
import struct
import subprocess
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parents[1]
F = REPO.parent / "scratch" / "p160" / "flycast"
BASE = F / "base-essai"                              # console à l'identité inventée (identite.py) : jamais dans le dépôt
NEWSERV = pathlib.Path(os.environ.get("PSO_NEWSERV", F.parent / "newserv"))  # sources et binaire de newserv
BASES = {1: BASE, 2: F / "base-essai2", 3: F / "base-essai3", 4: F / "base-essai4"}      # autres consoles inventées, pour jouer à plusieurs
STRICT = os.environ.get("PSO_FLYCAST", "strict") != "normal"
FLYCAST_STRICT = pathlib.Path(os.environ.get("PSO_FLYCAST_STRICT", F.parents[1] / "flycast-strict/flycast"))
LENT = 8 if STRICT else 1                            # l'interpréteur strict est plus lent : délais en temps réel multipliés
FAUTE = re.compile(r"^P484 (EXCEPTION|\w+-NON-ALIGNE|DENORMAL|FPU-ENABLE) .*|^P484 \w+-HORS pc=(?!8C3958E8)\w+ pr=\w+ a=0000.*|.*Flycast has stopped.*", re.M)
IP = "10.77.0.1"                                     # adresse du serveur, sur la boucle locale de l'espace isolé
CFG = """[audio]
backend = null
[config]
DiscordPresence = no
FastGDRomLoad = yes
Dreamcast.Broadcast = 0
Dreamcast.Cable = 3
Dreamcast.Language = 1
Dreamcast.Region = 1
pvr.rend = 0
rend.Resolution = 480
rend.vsync = no
[network]
Enable = no
EnableUPnP = no
[window]
fullscreen = no
height = 480
left = 0
maximized = no
top = 0
width = 640
"""
SANS_RESEAU = ["unshare", "--user", "--map-root-user", "--net"]
BOUTONS = dict(C=0, B=1, A=2, START=3, UP=4, DOWN=5, LEFT=6, RIGHT=7, Y=9, X=10)


class Panne(Exception):
    """Flycast s'est arrêté ou ne répond plus."""


ECRANS = range(100, 140)                             # écrans pris d'office (ecran=None) : ni bureau, ni :93-:99, ni :141-:159
VERROUS, OUVERTES = {}, set()                        # dossiers de partie tenus par ce processus ; ceux qui servent en ce moment


VERROUS_ECRANS = pathlib.Path("/tmp/.pso-ecrans")      # sans getuid, qui vaut 0 sous unshare ; un écran vaut pour toute la machine, pas pour une copie du dépôt


def verrou(d, nom):
    """Fichier d/nom tenu (flock), ou None s'il l'est déjà. Vaut entre tous les processus, même isolés du réseau."""
    d.mkdir(parents=True, exist_ok=True)
    f = open(d / nom, "w")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        f.close()
        return None
    return f


def ecran_servi(n):
    """Un serveur X répond déjà sur :n (lancé par un autre outil, sans notre verrou)."""
    with socket.socket(socket.AF_UNIX) as s:
        return s.connect_ex(f"/tmp/.X11-unix/X{n}") == 0


def ouvrir_ecran(ecran=None):
    """(numéro, processus Xvfb, verrou à fermer après lui). ecran=None : premier libre d'ECRANS. Xvfb dit quand il est prêt (-displayfd),
    mais avec cette option il ne pose pas /tmp/.Xn-lock. Il ne refuse un écran pris que dans le même espace réseau : lancé d'un autre
    (unshare -rn), il remplacerait le fichier socket, puis l'effacerait en s'arrêtant (phase 425b). D'où notre verrou."""
    for n in ECRANS if ecran is None else [ecran]:
        v = verrou(VERROUS_ECRANS, str(n))
        if not v:
            continue
        if not ecran_servi(n):
            r, w = os.pipe()
            x = subprocess.Popen(["Xvfb", f":{n}", "-displayfd", str(w), "-screen", "0", "640x480x24", "+extension", "GLX", "-nolisten", "tcp"],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, pass_fds=[w])
            os.close(w)
            dit = b""                                         # « n », puis la fin de ligne à part : fermer entre les deux tuerait Xvfb
            while not dit.endswith(b"\n") and select.select([r], [], [], 30)[0]:
                m = os.read(r, 16)
                if not m:
                    break
                dit += m
            os.close(r)
            pret = dit == b"%d\n" % n
            if pret:
                return n, x, v
            x.terminate()
            x.wait()
        v.close()
    raise Panne("aucun écran libre" if ecran is None else f"écran :{ecran} déjà pris")


def prendre_dossier(nom, autre=False):
    """Dossier de partie, verrouillé jusqu'à la fin de ce processus (on relit ses fichiers après la partie). S'il sert déjà :
    Panne, ou nom~2, nom~3… avec autre=True."""
    racine = F / "parties"
    for k in range(1, 100 if autre else 2):
        d = racine / (nom if k == 1 else f"{nom}~{k}")
        if d in OUVERTES:
            continue
        if d not in VERROUS:
            f = verrou(racine / ".verrous", d.name)
            if not f:
                continue
            VERROUS[d] = f
        OUVERTES.add(d)
        return d
    raise Panne(f"partie « {nom} » déjà en cours")


class Partie:
    def __init__(self, gdi, nom, ecran=None, coeurs="0-3", vite=True, serveur=False, vmu=None, patch=None, chez=None, console=None, vmu2=None):
        """Flycast strict, sauf PSO_FLYCAST=normal. ecran : numéro voulu (Panne s'il est pris), ou None : un écran libre, et un autre nom si la partie « nom » tourne déjà.
        chez : autre Partie avec serveur ; celle-ci entre dans son espace réseau isolé, avec la deuxième console.
        vmu, vmu2 : cartes A1 et A2 à la place de celles de la console d'essai."""
        base = BASES[console or (2 if chez else 1)]
        self.p = self.x = self.log = self.verrou_ecran = None
        self.d = prendre_dossier(nom, ecran is None)
        try:
            self._lancer(gdi, base, ecran, coeurs, vite, serveur, vmu, patch, chez, vmu2)
        except BaseException:
            self.fermer()
            raise

    def _lancer(self, gdi, base, ecran, coeurs, vite, serveur, vmu, patch, chez, vmu2):
        if STRICT and not os.access(FLYCAST_STRICT, os.X_OK):
            raise Panne(f"Flycast strict absent ({FLYCAST_STRICT}) : tests/jeu/flycast_strict/construire.sh, ou PSO_FLYCAST=normal")
        if self.d.exists():
            shutil.rmtree(self.d)
        for s in ("config/flycast", "data/flycast", "cache", "pont"):
            (self.d / s).mkdir(parents=True)
        cfg = CFG
        lancer = [*SANS_RESEAU, "taskset", "-c", coeurs]
        if serveur:
            cfg = CFG.replace("[network]\n", f"[network]\nDCNet = no\nDNS = {IP}\n")
            self.serveur(NEWSERV, self.d / "serveur", patch)
            lancer += ["sh", "-c", f'ip link set lo up && ip addr add {IP}/24 dev lo && cd "$1" && shift && '
                       '{ setpriv --pdeathsig TERM "$1" > newserv.log 2>&1 <> ordres & } && shift && exec "$@"', "sh",
                       str(self.d / "serveur"), str(NEWSERV / "build-newserv/newserv")]
        if chez:
            cfg = CFG.replace("[network]\n", f"[network]\nDCNet = no\nDNS = {IP}\n")
            lancer = ["nsenter", "--user", "--net", "--preserve-credentials", "-t", str(chez.p.pid), "taskset", "-c", coeurs]
            for _ in range(20):                      # au tout début, l'autre processus est encore dans le réseau du PC
                if not subprocess.run([*lancer[:6], "sh", "-c", 'test -z "$(ip route show default)" && '
                                       'test "$(ip -o link | wc -l)" = 1 && ip addr show lo | grep -q ' + IP],
                                      capture_output=True).returncode:
                    break
                time.sleep(0.25)
            else:
                raise Panne("l'espace réseau de l'autre partie n'est pas isolé : Flycast n'est pas lancé")
        if STRICT:
            cfg = cfg.replace("[config]\n", "[config]\nDynarec.Enabled = no\n")
        (self.d / "config/flycast/emu.cfg").write_text(cfg)
        shutil.copy(ICI / "flycast.lua", self.d / "config/flycast/flycast.lua")
        shutil.copy(base / "dc_nvmem.bin", self.d / "data/flycast/dc_nvmem.bin")
        shutil.copy(vmu or base / "vmu_save_A1.bin", self.d / "data/flycast/MK-51193_vmu_save_A1.bin")
        if STRICT:                                   # la 2.6 ne connaît pas les cartes par jeu : même fichier sous l'autre nom
            (self.d / "data/flycast/vmu_save_A1.bin").symlink_to("MK-51193_vmu_save_A1.bin")
        shutil.copy(vmu2 or base / "vmu_save_A2.bin", self.d / "data/flycast/vmu_save_A2.bin")
        if subprocess.run([*SANS_RESEAU, "sh", "-c", "test $(ls /sys/class/net | wc -l) -le 1 || test -z \"$(ip route)\""],
                          capture_output=True).returncode:
            raise Panne("impossible de couper le réseau : Flycast n'est pas lancé")
        self.log = open(self.d / "flycast.log", "wb")
        self.n = 0
        n, self.x, self.verrou_ecran = ouvrir_ecran(ecran)
        self.ecran = f":{n}"
        env = {k: v for k, v in os.environ.items() if k not in ("WAYLAND_DISPLAY", "XDG_SESSION_TYPE")}
        env |= dict(DISPLAY=self.ecran, SDL_VIDEODRIVER="x11", SDL_VIDEO_DRIVER="x11", SDL_AUDIODRIVER="dummy",
                    SDL_AUDIO_DRIVER="dummy", SDL_JOYSTICK_HIDAPI="0", GDK_BACKEND="x11", LD_LIBRARY_PATH=str(F / "lib"),
                    XDG_CONFIG_HOME=str(self.d / "config"),
                    XDG_DATA_HOME=str(self.d / "data"), XDG_CACHE_HOME=str(self.d / "cache"), PSO_PONT=str(self.d / "pont"))
        # Phase 391 : rendu sur la carte graphique par VirtualGL (EGL), s'il est présent ; PSO_FLYCAST_GPU=0 garde llvmpipe.
        gpu = []
        if os.environ.get("PSO_FLYCAST_GPU", "1") != "0" and shutil.which("vglrun"):
            gpu = ["vglrun", "-d", "egl"]
        else:
            env |= dict(LIBGL_ALWAYS_SOFTWARE="1", LP_NUM_THREADS="2")
        self.vite = vite
        self.p = subprocess.Popen([*lancer, *gpu, str(FLYCAST_STRICT) if STRICT else "/usr/bin/flycast", str(pathlib.Path(gdi).resolve())], env=env,
                                  stdout=self.log, stderr=subprocess.STDOUT)

    @staticmethod
    def serveur(src, d, patch=None):
        """Dossier de travail de newserv : données liées, réglages et comptes propres à la partie. patch : .s envoyé d'office."""
        (d / "system").mkdir(parents=True)
        for x in (src / "newserv/system").iterdir():
            if x.name not in ("config.json", "config.example.json", "players", "licenses"):
                (d / "system" / x.name).symlink_to(x)
        (d / "system/players").mkdir()
        (d / "system/licenses").mkdir()
        t = (src / "newserv/system/config.example.json").read_text()
        for k in ("LocalAddress", "ExternalAddress"):
            t, n = re.subn(rf'("{k}": )"[^"]*"', rf'\1"{IP}"', t)
            assert n == 1, k
        if patch:
            c = d / "system/client-functions"
            c.unlink()
            shutil.copytree(src / "newserv/system/client-functions", c)
            shutil.copy(ICI / "Appel.s", c)
            shutil.copy(patch, c)
            assert t.count('"AutoPatches": [') == 1
            t = t.replace('"AutoPatches": [', f'"AutoPatches": ["{pathlib.Path(patch).stem}",')
        assert t.count('  // "RunInteractiveShell": false,') == 1
        t = t.replace('  // "RunInteractiveShell": false,', '  "RunInteractiveShell": true,')
        (d / "system/config.json").write_text(t)
        os.mkfifo(d / "ordres")

    def ordre(self, texte, n=40):
        """Une ligne tapée à la console de newserv, par exemple « cc $npc 10 1 »."""
        with open(self.d / "serveur/ordres", "w") as f:
            f.write(texte + "\n")
        self.images(n)

    def appel(self, fn, *a, n=10):
        """Appelle une fonction du jeu sur la console (B2, tests/jeu/Appel.s) ; demande patch=."""
        self.ordre("cc $patch Appel " + " ".join(f"{k}=0x{v & 0xFFFFFFFF:X}" for k, v in zip(("fn", "a", "b", "c"), (fn, *a))), n)

    def __enter__(self):
        return self

    def __exit__(self, *_a):
        self.fermer()

    def fautes(self):
        """Ce que le Flycast strict a noté et qu'une console refuserait : accès non alignés, exceptions, flottants dénormalisés, et les accès près
        de l'adresse 0 (pointeur nul ; la console y lit sa ROM), sauf njMemCopy 8C3958E8, d'origine."""
        f = self.d / "flycast.log"
        return [m[0][:400] for m in FAUTE.finditer(f.read_text(errors="replace"))] if f.exists() else []

    def fermer(self):
        for q in (self.p, self.x):
            if q and q.poll() is None:
                q.send_signal(signal.SIGTERM)
                try:
                    q.wait(5)
                except subprocess.TimeoutExpired:
                    q.kill()
                    q.wait()
        if self.verrou_ecran:
            self.verrou_ecran.close()
        if self.log:
            self.log.close()
            for x in self.fautes()[:5]:
                print(f"FLYCAST STRICT, {self.d.name} : {x[:200]}", file=sys.stderr)
        OUVERTES.discard(self.d)

    def lua(self, code, delai=30):
        """Exécute du Lua entre deux images ; si le code rend une fonction, elle est rappelée à chaque image."""
        self.n += 1
        o, r = self.d / "pont/ordre.lua", self.d / "pont/reponse"
        r.unlink(missing_ok=True)
        t = o.with_suffix(".tmp")
        t.write_text(f"--{self.n}\n{code}")
        t.rename(o)
        fin = time.time() + delai * LENT
        while time.time() < fin:
            if r.exists():
                i, ok, v = r.read_bytes().split(b"\n", 2)
                if int(i) not in (self.n, 0):
                    raise Panne(f"réponse {i} pour l'ordre {self.n}")
                if ok != b"ok":
                    raise Panne(v.decode(errors="replace"))
                return v.decode(errors="replace")
            if self.p.poll() is not None:
                raise Panne(f"Flycast arrêté ({self.p.returncode}) : {self.journal()}")
            time.sleep(0.004)
        raise Panne("plus de réponse : le jeu ou l'émulateur est bloqué")

    def journal(self):
        return (self.d / "flycast.log").read_bytes()[-600:].decode(errors="replace")

    def touche(self, sens, t):
        subprocess.run(["xdotool", "mousemove", "320", "240", sens, t], env=dict(os.environ, DISPLAY=self.ecran), check=True)

    def accelerer(self, oui=True):
        """Avance rapide de Flycast (barre d'espace tenue)."""
        if self.vite:
            self.touche("keydown" if oui else "keyup", "space")

    def images(self, n):
        self.lua(f"return function(k) return k >= {n} end", 10 + n / 10)

    def r32(self, a):
        return int(self.lua(f"return lire({a}, 4)"), 16)

    def lire(self, a, n):
        h = self.lua(f"return lire({a & ~3}, {(n + (a & 3) + 3) & ~3})")
        b = b"".join(struct.pack("<I", int(h[i:i + 8], 16)) for i in range(0, len(h), 8))
        return b[a & 3:(a & 3) + n]

    def copier_memoire(self, f):
        """Les 16 Mo de mémoire, d'un seul coup, pendant que le jeu attend l'écran dans njWaitVSync (entre deux trames)."""
        f = pathlib.Path(f).resolve()
        self.lua(f"""local m = flycast.memory
          return function(k)
            if k > 600 then error("le jeu n'attend jamais l'écran") end
            local d = (m.read32(0x8C58D144) - m.read32(0x8C58D148)) & 0xFFFFFFFF      -- entrée, sortie de njWaitVSync
            if d == 0 or d >= 0x80000000 then return false end
            local h = assert(io.open("{f}", "wb"))
            for a = 0x8C000000, 0x8CFFFFFF, 0x1000 do
              local t = {{}}
              for i = 0, 1023 do t[i + 1] = string.pack("<I4", m.read32(a + 4 * i) & 0xFFFFFFFF) end
              h:write(table.concat(t))
            end
            h:close()
            return true
          end""", 60)
        if f.stat().st_size != 0x1000000:
            raise Panne(f"copie de la mémoire incomplète : {f}")

    def w32(self, a, v):
        self.lua(f"flycast.memory.write32({a}, {v & 0xFFFFFFFF})")

    def bouton(self, nom, tenu=4, apres=10):
        b = 1 << BOUTONS[nom]
        self.lua(f"flycast.input.pressButtons(1, {b}); return function(k) if k == {tenu} then "
                 f"flycast.input.releaseButtons(1, {b}) end return k >= {tenu + apres} end")

    def photo(self, nom):
        f = self.d / f"{nom}.png"
        subprocess.run(["import", "-window", "root", str(f)], env=dict(os.environ, DISPLAY=self.ecran), check=True)
        return f
