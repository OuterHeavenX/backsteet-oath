#!/bin/bash
# Renders rooms at full quality, one after the other (5 to 10 minutes each), and keeps going when one fails.
#   PY=<python with bpy> bash tools/scenery/render_all.sh oq_kettle oq_brickrow ...      (no names: every file in rooms/)
#   SPP=8 for more samples per texel; with the denoiser 6 cannot be told from 8 in the game.
#   A room with other complete pictures: name them too, bw_midway bw_midway@night bw_midway@open
# Afterwards: godot --headless --import in game/, then the unit tests.
cd "$(dirname "$0")" || exit 1
PY=${PY:-.venv/bin/python}
[ $# -eq 0 ] && set -- $(ls rooms/*.py | sed 's#rooms/##; s#\.py##' | grep -v __init__)
mkdir -p out/final
for r in "$@"; do
  t0=$SECONDS
  if "$PY" make.py room "$r" --final --spp "${SPP:-6}" > "out/final/$r.log" 2>&1; then
    echo "$r: $(grep -o 'written, .*' "out/final/$r.log") in $((SECONDS - t0)) s"
  else
    echo "$r: FAILED, see tools/scenery/out/final/$r.log"; tail -3 "out/final/$r.log"
  fi
done
