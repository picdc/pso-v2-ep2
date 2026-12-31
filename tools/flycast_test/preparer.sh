#!/bin/bash
# Phase 496 (docs/dc/642-session-flycast.md) : prépare le dossier d'essai Flycast pour un autre compte de la machine.
#   preparer.sh DESTINATION DOSSIER_DU_GDI CONSOLE_D_ESSAI BINAIRE_NEWSERV DEPOT_NEWSERV [GROUPE]
# La destination contient le jeu : hors du dépôt. La console doit être inventée (tests/jeu/identite.py), jamais la vraie.
set -eu
ici=$(dirname "$(readlink -f "$0")")
d=$1 gdi=$2 console=$3 binaire=$4 newserv=$5 groupe=${6:-}
case $(basename "$console") in base-essai*) ;; *) echo "console refusée : $console (attendu base-essai*)" >&2; exit 1 ;; esac
[ ! -e "$d" ] || { echo "$d existe déjà" >&2; exit 1; }
umask 027
mkdir -p "$d"
[ -z "$groupe" ] || { chgrp "$groupe" "$d"; chmod 2750 "$d"; }
mkdir -p "$d/fichiers/console" "$d/fichiers/newserv" "$d/disque" "$d/retours"
cp "$ici/lancer.sh" "$ici/LISEZMOI.txt" "$d/"
cp "$ici/emu.cfg" "$ici/journal.lua" "$d/fichiers/"
for f in dc_nvmem.bin vmu_save_A1.bin vmu_save_A2.bin; do cp "$console/$f" "$d/fichiers/console/"; done
cp "$binaire" "$d/fichiers/newserv/newserv"
git -C "$newserv" archive HEAD system | tar -x -C "$d/fichiers/newserv"
c=$d/fichiers/newserv/system
sed -E 's/("(Local|External)Address": )"[^"]*"/\1"10.77.0.1"/; s|// "RunInteractiveShell": false,|"RunInteractiveShell": false,|' "$c/config.example.json" > "$c/config.json"
[ "$(grep -c '"10.77.0.1"' "$c/config.json")" = 2 ] && grep -q '^  "RunInteractiveShell": false,' "$c/config.json" || { echo "config.json : réglages introuvables" >&2; exit 1; }
rm "$c/config.example.json"
grep -oE 'track[0-9]+\.[a-z]+' "$gdi/disc.gdi" | sort -u | while read -r t; do cp "$gdi/$t" "$d/disque/"; done
cp "$gdi/disc.gdi" "$d/disque/"
git -C "$newserv" rev-parse HEAD > "$d/fichiers/newserv/VERSION"
(cd "$d/disque" && sha1sum disc.gdi track*) > "$d/fichiers/SHA1SUMS"
[ -z "$groupe" ] || { chgrp -R "$groupe" "$d"; find "$d" -type d -exec chmod g+s {} +; }
chmod -R g+rX,o= "$d"
chmod 2770 "$d/retours"
du -sh "$d"
