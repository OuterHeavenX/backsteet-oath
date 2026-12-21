#!/usr/bin/env bash
# A private Python with Blender's renderer for tools/scenery (about 1.1 GB, all free software, nothing outside the target folder).
# usage: bash tools/scenery/setup.sh [folder]     default: tools/scenery/.venv
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
dir="${1:-$here/.venv}"
command -v uv >/dev/null || { echo "needs uv: https://docs.astral.sh/uv/"; exit 1; }
[ -x "$dir/bin/python" ] || uv venv --python 3.13 "$dir"
uv pip install --python "$dir/bin/python" "bpy==5.2.6" pillow numpy scipy imagequant OpenEXR numba oidn tbb
"$dir/bin/python" -c "import bpy; print('Blender', bpy.app.version_string, 'is ready')"
echo "PY=$dir/bin/python"
