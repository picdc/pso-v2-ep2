#!/usr/bin/env bash
# M1: Ghidra export of PsoV3.dol (PSO Ep1&2 GameCube, Europe, GPOP8P). See docs/05-export-ghidra-gc.md.
#
#   tools/ghidra_gc/run.sh
#
# Steps:
#   1. checks: Ghidra 12.1.2, sha1 of the DOL;
#   2. language PowerPC:BE:32:Gekko_Broadway: Ghidra's PowerPC .sinc files (copied from the
#      installation) + lang/gekko.sinc (paired singles), compiled with Ghidra's sleigh into a local
#      extension under $WORK/config (XDG_CONFIG_HOME of this run only; the installation and the
#      user's Ghidra settings are not touched);
#   3. prepare_names.py: names and function starts from analysis/*.tsv -> $WORK/work/;
#   4. import (BinaryLoader, then LoadDol.java: sections, bss, r2/r13), seeds and names
#      (ApplyNames.java pre), auto-analysis, ApplyNames.java post, ExportFunctions.java
#      -> analysis/gc-functions.tsv;
#   5. ExportDecomp.java -> build/decomp/*.c (outside the repository, not versioned).
#
# Env: GHIDRA (default: the 12.1.2 release of pso-v2-decomp/tools/external), WORK (default
#      ../scratch/p141/ghidra-gc), MAXMEM (Java heap, default 16G), THREADS (decompiler processes,
#      default 6), SKIP_DECOMP=1 (stop after step 4).
set -euo pipefail
cd "$(dirname "$0")/../.."
ROOT=$PWD
DOL=$ROOT/disc/extract/files/PsoV3.dol
DOL_SHA1=cc97d526d286339fc5c44620198c89a567c4675b
GHIDRA=${GHIDRA:-$(realpath "$ROOT/../pso-v2-decomp/tools/external/ghidra-12.1.2-official/ghidra_12.1.2_PUBLIC")}
WORK=${WORK:-$(realpath -m "$ROOT/../scratch/p141/ghidra-gc")}
MAXMEM=${MAXMEM:-16G}
THREADS=${THREADS:-6}
LANG_ID=PowerPC:BE:32:Gekko_Broadway
TOOLS=$ROOT/tools/ghidra_gc

# 1. checks
version=$(sed -n 's/^application.version=//p' "$GHIDRA/Ghidra/application.properties" 2>/dev/null || true)
[ "$version" = "12.1.2" ] || { echo "error: Ghidra ${version:-?} in $GHIDRA, 12.1.2 expected" >&2; exit 1; }
echo "$DOL_SHA1  $DOL" | sha1sum -c --quiet - || { echo "error: $DOL is not the reference DOL" >&2; exit 1; }
mkdir -p "$WORK/logs" "$WORK/work" "$ROOT/build"
t_start=$(date +%s)

# 2. language extension (rebuilt each run: a few seconds)
export XDG_CONFIG_HOME=$WORK/config
EXT=$XDG_CONFIG_HOME/ghidra/ghidra_${version}_PUBLIC/Extensions/GekkoPPC
PPC=$GHIDRA/Ghidra/Processors/PowerPC/data/languages
rm -rf "$EXT" && mkdir -p "$EXT/data/languages"
cp "$PPC"/*.sinc "$PPC/ppc_32.pspec" "$PPC/ppc_32.cspec" "$EXT/data/languages/"
cp "$TOOLS"/lang/gekko.sinc "$TOOLS"/lang/ppc_32_gekko_be.slaspec "$TOOLS"/lang/gekko.ldefs "$EXT/data/languages/"
: > "$EXT/Module.manifest"
printf 'name=GekkoPPC\ndescription=PowerPC Gekko/Broadway paired singles (pso-v2-ep2, local)\nauthor=pso-v2-ep2\ncreatedOn=\nversion=%s\n' \
  "$version" > "$EXT/extension.properties"
"$GHIDRA/support/sleigh" "$EXT/data/languages/ppc_32_gekko_be.slaspec" > "$WORK/logs/00-sleigh.log" 2>&1 \
  || { tail -20 "$WORK/logs/00-sleigh.log"; exit 1; }

# 3. names and seeds
python3 -I "$TOOLS/prepare_names.py" "$DOL" "$ROOT/analysis" "$WORK/work" | tee "$WORK/logs/01-names.log"

# 4. import, analysis, names, function list
H="$GHIDRA/support/analyzeHeadless"
export GHIDRA_HEADLESS_MAXMEM=$MAXMEM
rm -rf "$WORK/project" && mkdir -p "$WORK/project"
t0=$(date +%s)
"$H" "$WORK/project" psov3 -import "$DOL" \
  -processor "$LANG_ID" -loader BinaryLoader -loader-baseAddr 0 \
  -scriptPath "$TOOLS" \
  -preScript LoadDol.java \
  -preScript ApplyNames.java pre "$WORK/work/names.tsv" "$WORK/work/seeds.txt" \
  -postScript ApplyNames.java post "$WORK/work/names.tsv" \
  -postScript ExportFunctions.java "$WORK/work/names.tsv" "$ROOT/analysis/gc-functions.tsv" \
  > "$WORK/logs/02-import-analyze.log" 2>&1 || { tail -30 "$WORK/logs/02-import-analyze.log"; exit 1; }
t1=$(date +%s)
grep -hoE "(LoadDol|ApplyNames|ExportFunctions)[(:].*\(GhidraScript\)" "$WORK/logs/02-import-analyze.log" \
  | sed 's/ (GhidraScript)$//' | grep -vE "^LoadDol: [. a-z]" || true
echo "import + analysis: $((t1 - t0)) s"
[ -n "${SKIP_DECOMP:-}" ] && exit 0

# 5. decompiled C (not versioned)
"$H" "$WORK/project" psov3 -process PsoV3.dol -noanalysis -readOnly -scriptPath "$TOOLS" \
  -postScript ExportDecomp.java "$ROOT/build/decomp" "$THREADS" 60 \
  > "$WORK/logs/03-export-decomp.log" 2>&1 || { tail -30 "$WORK/logs/03-export-decomp.log"; exit 1; }
t2=$(date +%s)
grep -hoE "ExportDecomp( failed)?: .*\(GhidraScript\)" "$WORK/logs/03-export-decomp.log" \
  | sed 's/ (GhidraScript)$//' | grep -vE "^ExportDecomp: [0-9]+ / " || true
echo "decompilation: $((t2 - t1)) s; total: $((t2 - t_start)) s"
