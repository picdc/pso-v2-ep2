"""Dolphin (GameCube) piloté sur un écran virtuel (phase 220, reprise de l'étude 341). Rien ne s'affiche sur le bureau.

Chaque Console a son dossier (réglages Dolphin, carte mémoire en dossier GCI, tube de manette), son espace réseau vide,
son écran Xvfb (:141 à :149) et ses processus ; elle n'arrête que les siens, par PID (Dolphin ignore souvent SIGTERM :
SIGKILL après 3 s). Un seul Dolphin à la fois (verrou dans scratch/p220/dolphin/verrou.pid).

Mémoire : le GDB stub de Dolphin (protocole RSP). Dolphin attend la connexion avant de lancer le jeu, n'accepte qu'une
connexion et ne réécoute pas. Un relais (ce module, « relais ») garde la connexion dans l'espace réseau et sert des
requêtes JSON sur un socket unix (etat/gdb.sock). Chaque requête met le jeu en pause, lit ou écrit, relance : 0,25 s.

Manette : backend « Pipe » de Dolphin, tube nommé Pipes/pad1 créé avant le lancement (les touches X11 ne passent pas).

  python3 tests/jeu/dolphin.py relais ETAT          (lancé par Console, dans l'espace réseau)
  python3 tests/jeu/dolphin.py lire NOM ADR N       (console déjà lancée sous ce nom)
"""
import json
import os
import pathlib
import shutil
import signal
import socket
import struct
import subprocess
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parents[1]
P220 = REPO.parent / "scratch" / "p220"
DOSSIER = P220 / "dolphin"
ISO = REPO.parent / "pso-v2-ep2" / "disc" / "GPOP8P.iso"
PORT = 2345
ECRANS = range(141, 150)
ECRANS_LIEUX = range(94, 100)                # session Lieux (phase 300) : écran donné explicitement
BOUTONS = ("A", "B", "X", "Y", "Z", "START", "L", "R", "D_UP", "D_DOWN", "D_LEFT", "D_RIGHT")

DOLPHIN_INI = f"""[General]
GDBPort = {PORT}
ISOPaths = 0
[Interface]
ConfirmStop = False
UsePanicHandlers = False
OnScreenDisplayMessages = False
[Analytics]
Enabled = False
PermissionAsked = True
[AutoUpdate]
UpdateTrack =
[Core]
EnableCustomRTC = True
CustomRTCValue = 0x6B8A5E00
SlotA = 8
SlotB = 255
SerialPort1 = 255
SIDevice0 = 6
SIDevice1 = 0
SIDevice2 = 0
SIDevice3 = 0
SelectedLanguage = 0
EnableCheats = False
CPUThread = True
EmulationSpeed = 0.0
[Input]
BackgroundInput = True
[DSP]
Backend = No Audio Output
DSPThread = True
"""
GFX_INI = "[Settings]\nShowFPS = False\nInternalResolution = 1\n[Hardware]\nVSync = False\n"
PAD_INI = "[GCPad1]\nDevice = Pipe/0/pad1\n" + "".join(
    f"Buttons/{b} = `Button {b.upper()}`\n" for b in ("A", "B", "X", "Y", "Z", "Start")) + """\
Main Stick/Up = `Axis MAIN Y -`
Main Stick/Down = `Axis MAIN Y +`
Main Stick/Left = `Axis MAIN X -`
Main Stick/Right = `Axis MAIN X +`
C-Stick/Up = `Axis C Y -`
C-Stick/Down = `Axis C Y +`
C-Stick/Left = `Axis C X -`
C-Stick/Right = `Axis C X +`
Triggers/L = `Button L`
Triggers/R = `Button R`
Triggers/L-Analog = `Axis L +`
Triggers/R-Analog = `Axis R +`
D-Pad/Up = `Button D_UP`
D-Pad/Down = `Button D_DOWN`
D-Pad/Left = `Button D_LEFT`
D-Pad/Right = `Button D_RIGHT`
"""


class Panne(Exception):
    """Dolphin s'est arrêté ou ne répond plus."""


# --- GDB stub ---------------------------------------------------------------------------------------------------------

class Gdb:
    """Connexion RSP au stub de Dolphin."""

    def __init__(self, port=PORT, delai=10.0):
        self.s = socket.create_connection(("127.0.0.1", port), timeout=delai)
        self.s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.tampon = b""

    def _brut(self):
        d = self.s.recv(4096)
        if not d:
            raise ConnectionError("stub fermé")
        self.tampon += d

    def envoyer(self, corps):
        b = corps.encode()
        paquet = b"$" + b + b"#%02x" % (sum(b) & 0xFF)
        for _ in range(5):
            self.s.sendall(paquet)
            while True:                              # accusé « + » ; Dolphin intercale des réponses d'arrêt en double
                while not self.tampon:
                    self._brut()
                c = self.tampon[:1]
                if c == b"+":
                    self.tampon = self.tampon[1:]
                    return
                if c == b"-":
                    self.tampon = self.tampon[1:]
                    break
                if c == b"$":
                    j = self.tampon.find(b"#")
                    if j < 0 or len(self.tampon) < j + 3:
                        self._brut()
                        continue
                    self.tampon = self.tampon[j + 3:]
                    continue
                self.tampon = self.tampon[1:]
        raise IOError("pas d'accusé")

    def recevoir(self):
        while True:
            i = self.tampon.find(b"$")
            if i >= 0:
                j = self.tampon.find(b"#", i)
                if j >= 0 and len(self.tampon) >= j + 3:
                    corps = self.tampon[i + 1:j]
                    self.tampon = self.tampon[j + 3:]
                    self.s.sendall(b"+")
                    return corps.decode("latin-1")
            self._brut()

    def requete(self, corps):
        self.envoyer(corps)
        return self.recevoir()

    def pause(self):
        self.s.sendall(b"\x03")
        self.recevoir()
        self.s.settimeout(0.15)                      # une deuxième réponse d'arrêt suit parfois : on vide
        try:
            while True:
                self._brut()
        except (socket.timeout, TimeoutError):
            pass
        finally:
            self.s.settimeout(10.0)
        self.tampon = b""

    def continuer(self):
        self.envoyer("c")

    def lire(self, adr, n):
        out = b""
        while n > 0:
            k = min(n, 0x800)
            r = self.requete("m%x,%x" % (adr, k))
            if len(r) == 3 and r.startswith("E"):
                raise IOError("lecture %08x : %s" % (adr, r))
            out += bytes.fromhex(r)
            adr, n = adr + k, n - k
        return out

    def ecrire(self, adr, data):
        r = self.requete("M%x,%x:%s" % (adr, len(data), data.hex()))
        if r != "OK":
            raise IOError("écriture %08x : %s" % (adr, r))


def relais(etat):
    """Garde LA connexion GDB et sert des requêtes JSON, une par ligne, sur etat/gdb.sock."""
    import socketserver
    import threading
    etat = pathlib.Path(etat)
    g = None
    for _ in range(240):
        try:
            g = Gdb()
            break
        except OSError:
            time.sleep(0.5)
    if g is None:
        sys.exit("stub GDB injoignable")
    print("stub :", g.requete("?"), flush=True)
    g.continuer()
    verrou, pause = threading.Lock(), [False]

    def traiter(r):
        op = r["op"]
        with verrou:
            if op == "pause":
                if not pause[0]:
                    g.pause()
                    pause[0] = True
                return {"ok": True}
            if op == "continuer":
                if pause[0]:
                    g.continuer()
                    pause[0] = False
                return {"ok": True}
            deja = pause[0]
            if not deja:
                g.pause()
            try:
                if op == "lire":
                    return {"hex": [g.lire(int(a), int(n)).hex() for a, n in r["zones"]]}
                if op == "ecrire":
                    for a, h in r["zones"]:
                        g.ecrire(int(a), bytes.fromhex(h))
                    return {"ok": True}
                return {"erreur": "op inconnue"}
            finally:
                if not deja:
                    g.continuer()

    class H(socketserver.StreamRequestHandler):
        def handle(self):
            for ligne in self.rfile:
                try:
                    rep = traiter(json.loads(ligne))
                except Exception as e:  # noqa: BLE001 : renvoyé au client
                    rep = {"erreur": repr(e)}
                self.wfile.write((json.dumps(rep) + "\n").encode())

    sock = etat / "gdb.sock"
    sock.unlink(missing_ok=True)
    srv = socketserver.ThreadingUnixStreamServer(str(sock), H)
    print("relais prêt", sock, flush=True)
    srv.serve_forever()


class Memoire:
    """Client du relais. Adresses GC, gros-boutiste."""

    def __init__(self, sock):
        self.s = socket.socket(socket.AF_UNIX)
        self.s.settimeout(120)
        self.s.connect(str(sock))
        self.f = self.s.makefile("rwb")

    def _r(self, **k):
        self.f.write((json.dumps(k) + "\n").encode())
        self.f.flush()
        rep = json.loads(self.f.readline() or "{}")
        if "erreur" in rep or not rep:
            raise Panne(rep.get("erreur", "relais fermé"))
        return rep

    def lirev(self, zones):
        """Plusieurs zones lues au même instant (une seule pause)."""
        return [bytes.fromhex(h) for h in self._r(op="lire", zones=[[a, n] for a, n in zones])["hex"]]

    def lire(self, adr, n):
        return self.lirev([(adr, n)])[0]

    def ecrire(self, adr, data):
        self._r(op="ecrire", zones=[[adr, bytes(data).hex()]])

    def ecrirev(self, zones):
        self._r(op="ecrire", zones=[[a, bytes(d).hex()] for a, d in zones])

    def pause(self):
        self._r(op="pause")

    def continuer(self):
        self._r(op="continuer")

    def u32(self, adr):
        return struct.unpack(">I", self.lire(adr, 4))[0]

    def w32(self, adr, v):
        self.ecrire(adr, struct.pack(">I", v & 0xFFFFFFFF))


# --- Console -----------------------------------------------------------------------------------------------------------

def ecran_libre(plage=ECRANS):
    for n in plage:
        if not (pathlib.Path(f"/tmp/.X11-unix/X{n}").exists() or pathlib.Path(f"/tmp/.X{n}-lock").exists()):
            return n
    raise Panne(f"aucun écran libre entre :{plage[0]} et :{plage[-1]}")


def vivant(pid):
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def arreter(pid, delai=3.0):
    """SIGTERM, puis SIGKILL après le délai."""
    if not pid or not vivant(pid):
        return
    try:
        os.kill(pid, signal.SIGTERM)
    except OSError:
        return
    fin = time.time() + delai
    while time.time() < fin and vivant(pid):
        try:
            os.waitpid(pid, os.WNOHANG)
        except ChildProcessError:
            pass
        time.sleep(0.1)
    if vivant(pid):
        os.kill(pid, signal.SIGKILL)
    try:
        os.waitpid(pid, 0)
    except ChildProcessError:
        pass


class Console:
    """Dolphin dans son espace réseau vide, sur un écran :141-:149. carte : dossier de fichiers .gci (copiés)."""

    def __init__(self, nom, carte, iso=ISO, ecran=None, coeurs="0-2", dossier=None):
        """dossier : où ranger le dossier -u et le verrou (défaut scratch/p220/dolphin)."""
        dossier = pathlib.Path(dossier or DOSSIER)
        dossier.mkdir(parents=True, exist_ok=True)
        self.verrou = dossier / "verrou.pid"
        if self.verrou.exists() and vivant(int(self.verrou.read_text() or 0)):
            raise Panne(f"un Dolphin tourne déjà (PID {self.verrou.read_text()})")
        self.d = dossier / nom
        self.u = self.d / "utilisateur"
        self.etat = self.d / "etat"
        if self.u.exists():
            subprocess.run(["rm", "-rf", str(self.u)], check=True)
        for s in ("Config", "Pipes", "GC/EUR/Card A"):
            (self.u / s).mkdir(parents=True)
        self.etat.mkdir(parents=True, exist_ok=True)
        (self.u / "Config/Dolphin.ini").write_text(DOLPHIN_INI)
        (self.u / "Config/GFX.ini").write_text(GFX_INI)
        (self.u / "Config/GCPadNew.ini").write_text(PAD_INI)
        for f in pathlib.Path(carte).glob("*.gci"):
            (self.u / "GC/EUR/Card A" / f.name).write_bytes(f.read_bytes())
        os.mkfifo(self.u / "Pipes/pad1")
        self.pids = {}
        self.tube = None
        self.mem = None
        n = ecran or ecran_libre()
        if n not in ECRANS and n not in ECRANS_LIEUX:
            raise Panne(f"écran :{n} hors de :141-:149 et de :94-:99")
        self.ecran = f":{n}"
        # espace utilisateur + réseau vide, tenu par un sleep ; tout y entre par nsenter
        self._lancer("ns", ["unshare", "-rn", "sleep", "infinity"])
        time.sleep(0.3)
        self.dans(["ip", "link", "set", "lo", "up"], check=True)
        if self.dans(["sh", "-c", "test \"$(ip -o link | wc -l)\" = 1 && test -z \"$(ip route)\""]).returncode:
            self.fermer()
            raise Panne("espace réseau non isolé : Dolphin n'est pas lancé")
        self._lancer("xvfb", self.entrer(["Xvfb", self.ecran, "-screen", "0", "1024x768x24", "-nolisten", "tcp"]))
        time.sleep(1.5)
        env = {k: v for k, v in os.environ.items() if k not in ("WAYLAND_DISPLAY", "XDG_SESSION_TYPE")}
        env |= dict(DISPLAY=self.ecran, QT_QPA_PLATFORM="xcb")
        # Phase 391 : rendu sur la carte graphique par VirtualGL (EGL, sans serveur X sur la carte), si présent.
        # PSO_DOLPHIN_GPU=0 garde le rendu logiciel (llvmpipe).
        gpu = []
        if os.environ.get("PSO_DOLPHIN_GPU", "1") != "0" and shutil.which("vglrun"):
            gpu = ["vglrun", "-d", "egl"]
        else:
            env |= dict(LIBGL_ALWAYS_SOFTWARE="1", LP_NUM_THREADS="2")
        self._lancer("dolphin", self.entrer(["taskset", "-c", coeurs, *gpu, "dolphin-emu", "-u", str(self.u), "-b",
                                             "-v", "OGL", "-e", str(iso)]), env)
        self.verrou.write_text(str(self.pids["dolphin"]))
        self._lancer("relais", self.entrer([sys.executable, "-I", str(ICI / "dolphin.py"), "relais", str(self.etat)]))
        sock = self.etat / "gdb.sock"
        fin = time.time() + 150
        while time.time() < fin:
            if "relais prêt" in (self.etat / "relais.log").read_text(errors="replace"):
                break
            self.verifier()
            time.sleep(0.5)
        else:
            raise Panne("relais GDB pas prêt : " + (self.etat / "relais.log").read_text(errors="replace")[-300:])
        self.mem = Memoire(sock)

    def entrer(self, cmd):
        return ["nsenter", "-t", str(self.pids["ns"]), "-U", "-n", "--preserve-credentials", *cmd]

    def dans(self, cmd, **k):
        return subprocess.run(self.entrer(cmd), capture_output=True, **k)

    def _lancer(self, nom, cmd, env=None):
        log = open(self.etat / f"{nom}.log", "wb")
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, env=env,
                             start_new_session=True)
        self.pids[nom] = p.pid
        (self.etat / f"{nom}.pid").write_text(str(p.pid))

    def verifier(self):
        if not vivant(self.pids.get("dolphin", 0)):
            raise Panne("Dolphin arrêté : " + (self.etat / "dolphin.log").read_text(errors="replace")[-400:])

    def __enter__(self):
        return self

    def __exit__(self, *_a):
        self.fermer()

    def fermer(self):
        if self.tube:
            try:
                self.tube.close()
            except OSError:
                pass
            self.tube = None
        for nom in ("relais", "dolphin", "xvfb", "ns"):
            arreter(self.pids.pop(nom, 0))
            (self.etat / f"{nom}.pid").unlink(missing_ok=True)
        if self.verrou.exists():
            self.verrou.unlink()

    # --- manette ---
    def _ecrire(self, ligne):
        if self.tube is None:
            fd = os.open(self.u / "Pipes/pad1", os.O_WRONLY)     # attend que Dolphin ouvre le tube
            self.tube = os.fdopen(fd, "w")
        self.tube.write(ligne + "\n")
        self.tube.flush()

    def bouton(self, nom, tenu=0.15, apres=0.5):
        assert nom in BOUTONS, nom
        self._ecrire("PRESS " + nom)
        time.sleep(tenu)
        self._ecrire("RELEASE " + nom)
        time.sleep(apres)

    def stick(self, x, y, duree, quel="MAIN"):
        """x, y de 0 à 1 (0,5 = centre ; y 0 = haut)."""
        self._ecrire(f"SET {quel} {x} {y}")
        time.sleep(duree)
        self._ecrire(f"SET {quel} 0.5 0.5")

    def photo(self, chemin):
        """Image de la fenêtre de rendu (640x480 en haut à gauche de l'écran virtuel)."""
        chemin = pathlib.Path(chemin)
        r = self.dans(["import", "-display", self.ecran, "-window", "root", "-crop", "640x480+0+24", "+repage", str(chemin)])
        if r.returncode:
            raise Panne("photo : " + r.stderr.decode(errors="replace"))
        return chemin


def main(a):
    if a[0] == "relais":
        return relais(a[1])
    if a[0] == "lire":
        m = Memoire(DOSSIER / a[1] / "etat" / "gdb.sock")
        adr, n = int(a[2], 0), int(a[3], 0)
        d = m.lire(adr, n)
        for o in range(0, len(d), 16):
            ligne = d[o:o + 16]
            print("%08x  %-47s  %s" % (adr + o, ligne.hex(" "), "".join(chr(x) if 32 <= x < 127 else "." for x in ligne)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
