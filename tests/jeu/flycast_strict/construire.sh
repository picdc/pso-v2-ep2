#!/bin/bash
# Construit le Flycast strict (phase 484) : tests/jeu/flycast_strict/construire.sh [SOURCES] [COEURS]
#   SOURCES : clone de Flycast v2.6 déjà sur la machine, sous-modules compris (défaut : $PSO_FLYCAST_SOURCES). Rien n'est téléchargé,
#             et ce dossier n'est pas modifié : une copie sert à la construction.
#   COEURS  : pour taskset (défaut : 6-11).
# Sortie : ../scratch/flycast-strict/flycast (remplacé en une fois : une partie en cours garde l'ancien) et CONSTRUCTION.txt.
set -eu
ici=$(cd "$(dirname "$0")" && pwd)
src=${1:-${PSO_FLYCAST_SOURCES:-$HOME/laptop/misc/agents-playground/flycast}}
coeurs=${2:-6-11}
commit=392a429e8b040b3e5bf6696cb4f984274fc44123            # v2.6
out=$(cd "$ici/../../../.." && pwd)/scratch/flycast-strict
[ "$(git -C "$src" rev-parse HEAD)" = $commit ] || { echo "sources : commit $commit (v2.6) attendu dans $src" >&2; exit 1; }
mkdir -p "$out"
if [ ! -d "$out/src" ]; then
    cp -r --reflink=auto "$src" "$out/src.tmp"
    rm -rf "$out/src.tmp/build"
    mv "$out/src.tmp" "$out/src"
fi
git -C "$out/src" checkout -q $commit -- core CMakeLists.txt   # efface un ancien correctif ; les dépendances ne bougent pas
git -C "$out/src" apply "$ici/strict.patch"
cmake -S "$out/src" -B "$out/build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DENABLE_GDB_SERVER=ON \
      -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=ON -DCMAKE_CXX_FLAGS="-march=native -ffp-contract=off -fno-semantic-interposition" > "$out/cmake.log"
taskset -c "$coeurs" ninja -C "$out/build" -j "$(taskset -c "$coeurs" nproc)" > "$out/ninja.log"
cp "$out/build/flycast" "$out/flycast.tmp"
mv "$out/flycast.tmp" "$out/flycast"
{
    echo "Flycast v2.6 $commit"
    echo "strict.patch $(sha1sum < "$ici/strict.patch" | cut -d' ' -f1)"
    echo "options : Release, LTO, -march=native -ffp-contract=off, ENABLE_GDB_SERVER=ON, STRICT_MODE (core/build.h) ; $(c++ --version | head -n 1)"
    echo "flycast $(sha1sum < "$out/flycast" | cut -d' ' -f1)"
} | tee "$out/CONSTRUCTION.txt"
