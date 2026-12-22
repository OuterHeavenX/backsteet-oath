#!/bin/bash
# Usage: tools/film.sh <outdir> [VAR=value ...]     a film strip of the game: the campaign bot plays it and photographs what a player sees
# (every few seconds, every new room, every text box). VAR: AUTOPLAY_SAVE, AUTOPLAY_TO, AUTOPLAY_MINUTES, AUTOPLAY_FILM_EVERY (game/tests/autoplay.gd).
# Contact sheets: python3 tools/film_sheets.py <outdir>
OUT=$(realpath -m "${1:?outdir}"); shift; mkdir -p "$OUT/home"
cd "$(dirname "$0")/../game"
env HOME="$OUT/home" AUTOPLAY_FILM="$OUT" AUTOPLAY_REPORT="$OUT/report.json" "$@" timeout ${FILM_TIMEOUT:-3000} xvfb-run -a -s "-screen 0 1280x720x24" \
	godot --audio-driver Dummy --fixed-fps 60 --resolution 1280x720 res://tests/autoplay.tscn > "$OUT/film.log" 2>&1 < /dev/null
grep -aE "\[bot\]|SCRIPT ERROR|Parse Error" "$OUT/film.log" | cut -c1-200 | tail -${TAIL:-12}
