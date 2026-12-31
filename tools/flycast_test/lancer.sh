#!/bin/bash
# Phase 496 : le serveur newserv et Flycast (modem émulé), ensemble dans un espace réseau vide : rien ne sort, rien n'écoute sur la machine.
#   ./lancer.sh          reprend la console d'essai
#   ./lancer.sh --neuf   remet la console d'essai comme au premier jour
set -eu
ici=$(dirname "$(readlink -f "$0")")
s=${PSO_FLYCAST_TEST:-$HOME/pso-flycast-test}                 # réglages, carte mémoire et comptes : chez celui qui lance
ip=10.77.0.1

dire() { echo "pso-flycast-test : $*" >&2; }
command -v flycast > /dev/null || { dire "Flycast n'est pas installé (paquet flycast)"; exit 1; }
[ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ] || { dire "pas d'écran : lancer depuis un terminal du bureau"; exit 1; }
mkdir -p "$s"
exec 9> "$s/.verrou"
flock -n 9 || { dire "déjà lancé"; exit 1; }
unshare --user --map-root-user --net true || { dire "impossible d'isoler le réseau : rien n'est lancé"; exit 1; }

if [ "${1:-}" = --neuf ]; then rm -rf "$s/config" "$s/data" "$s/cache" "$s/serveur"; fi
if [ ! -d "$s/data" ]; then
    mkdir -p "$s/config/flycast" "$s/data/flycast" "$s/cache"
    cp "$ici/fichiers/emu.cfg" "$s/config/flycast/"
    cp "$ici/fichiers/console/dc_nvmem.bin" "$s/data/flycast/"
    cp "$ici/fichiers/console/vmu_save_A1.bin" "$s/data/flycast/MK-51193_vmu_save_A1.bin"
    cp "$ici/fichiers/console/vmu_save_A2.bin" "$s/data/flycast/"
    chmod -R u+w "$s/config" "$s/data"
fi
cp "$ici/fichiers/journal.lua" "$s/config/flycast/flycast.lua"
mkdir -p "$s/serveur/system/players" "$s/serveur/system/licenses" "$s/journaux"
for x in "$ici"/fichiers/newserv/system/*; do
    [ "$(basename "$x")" = config.json ] || ln -sfn "$x" "$s/serveur/system/$(basename "$x")"
done
cp "$ici/fichiers/newserv/system/config.json" "$s/serveur/system/config.json"

manette=
for j in /sys/class/input/js*; do
    if grep -qs "DualSense Wireless Controller$" "$j/device/name"; then
        manette=oui
        for e in "$j"/device/event*; do
            [ -r "/dev/input/$(basename "$e")" ] || dire "manette DualSense vue, mais $(id -un) n'a pas le droit de la lire (voir LISEZMOI)"
        done
    fi
done
[ -n "$manette" ] || dire "pas de manette DualSense : la brancher AVANT de lancer, sinon le clavier sert"

export PSO_JOURNAL=$s/journaux/journal-$(date +%Y%m%d-%H%M%S).txt
export XDG_CONFIG_HOME=$s/config XDG_DATA_HOME=$s/data XDG_CACHE_HOME=$s/cache SDL_JOYSTICK_HIDAPI=0
code=0
unshare --user --map-root-user --net sh -c '
    ip link set lo up && ip addr add '$ip'/24 dev lo && test -z "$(ip route show default)" || exit 9
    (cd "$1/serveur" && exec setpriv --pdeathsig TERM "$2/fichiers/newserv/newserv" > "$1/journaux/newserv.log" 2>&1 < /dev/null) &
    serveur=$!
    sleep 3
    kill -0 $serveur 2> /dev/null || { echo "le serveur ne démarre pas : voir $1/journaux/newserv.log" >&2; exit 8; }
    flycast "$2/disque/disc.gdi" > "$1/journaux/flycast.log" 2>&1
    r=$?
    kill $serveur
    exit $r' sh "$s" "$ici" 9>&- || code=$?
if [ -s "$PSO_JOURNAL" ] && [ -w "$ici/retours" ]; then
    d="$ici/retours/$(id -un)-$(basename "$PSO_JOURNAL")"
    cp "$PSO_JOURNAL" "$d" && chmod 664 "$d" && dire "journal copié : $d"
fi
exit $code
