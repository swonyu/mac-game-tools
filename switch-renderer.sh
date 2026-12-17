#!/bin/bash
set -euo pipefail
source "$(cd "$(dirname "$0")" && pwd -P)/bottle.sh"
if [[ $# -lt 1 || $# -gt 2 || ( $# == 2 && ${2-} != --apply ) ]]; then
    echo 'Usage: switch-renderer.sh d3dmetal|dxmt|dxvk|wined3d [--apply]' >&2
    exit 2
fi
case "$1" in d3dmetal|dxmt|dxvk|wined3d) ;; *) echo 'Unsupported renderer.' >&2; exit 2 ;; esac
if [[ ${2-} != --apply ]]; then
    echo "Preview only. The renderer would be $1. Quit the bottle before applying a change."
    exit 0
fi
python3 "$(cd "$(dirname "$0")" && pwd -P)/data/renderer.py" "$CONF" "$1"
