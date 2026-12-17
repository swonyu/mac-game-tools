#!/bin/bash
set -euo pipefail
source "$(cd "$(dirname "$0")" && pwd -P)/bottle.sh"
run=0
if [[ ${1-} == --launch ]]; then run=1; shift; fi
if (( $# > 1 )) || { (( $# )) && ! [[ $1 =~ ^[1-9][0-9]{0,9}$ ]]; }; then
    echo 'Usage: launch-game.sh [--launch] [numeric-app-id]' >&2
    exit 2
fi
cmd=("$CX_BIN/cxstart" --bottle "$BOTTLE" 'C:/Program Files (x86)/Steam/steam.exe')
if (( $# )); then cmd+=(-applaunch "$1"); fi
if (( !run )); then
    echo 'Preview only. This would start Steam in the selected bottle.'
    if (( $# )); then echo 'The selected app would launch after Steam starts.'; fi
    exit 0
fi
[[ -x "$CX_BIN/cxstart" && -f "$STEAM_EXE" ]] || { echo 'Check the CrossOver and Steam installations.' >&2; exit 1; }
exec "${cmd[@]}"
