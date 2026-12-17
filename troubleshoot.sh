#!/bin/bash
set -euo pipefail
source "$(cd "$(dirname "$0")" && pwd -P)/bottle.sh"
check_file() {
    if [[ -f "$2" ]]; then echo "$1 present"; else echo "$1 absent"; fi
}
check_file 'CrossOver launcher' "$CX_BIN/cxstart"
check_file 'Bottle configuration' "$CONF"
check_file 'Steam executable' "$STEAM_EXE"
if [[ -f "$CONF" ]] && awk '
    /^[[:space:]]*\[/ { section = ($0 ~ /^[[:space:]]*\[EnvironmentVariables\][[:space:]]*$/) }
    section && /^[[:space:]]*"CX_GRAPHICS_BACKEND"[[:space:]]*=[[:space:]]*"(d3dmetal|dxmt|dxvk|wined3d)"[[:space:]]*$/ { found = 1 }
    END { exit !found }
' "$CONF"; then
    echo 'Recognized renderer setting'
else
    echo 'Default or unrecognized renderer setting'
fi
