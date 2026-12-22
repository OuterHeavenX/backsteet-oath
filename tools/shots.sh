#!/bin/bash
# Usage: SHOT_ROOM=... SHOT_STEPS="wait:1;shot:x" tools/shots.sh <outdir>     (SHOT_SIZE=1024x768: another window, e.g. 4:3;
# SHOT_FAST=1: waits pass as fast as the machine can count, for long rounds through many rooms)
OUT=${1:-/tmp/claude-0/shots}
mkdir -p "$OUT"
cd "$(dirname "$0")/../game"
SIZE=${SHOT_SIZE:-1280x720}
SHOTS_DIR="$OUT" timeout ${SHOT_TIMEOUT:-90} xvfb-run -a -s "-screen 0 ${SIZE}x24" godot ${SHOT_FAST:+--fixed-fps 60 --audio-driver Dummy} --resolution $SIZE res://tests/shots.tscn 2>&1 | grep -E "SCRIPT ERROR|ERROR:|shot " | grep -v "ALSA\|audio" | head -${SHOT_LINES:-30}
