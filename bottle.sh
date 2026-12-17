# Common path and validation rules for the three commands.
set -eu
umask 077
BOTTLE="${BOTTLE:-Steam}"
case "$BOTTLE" in
    ''|.*|-*|*/*|*$'\n'*|*$'\r'*)
        echo 'Use one bottle name without path separators or a leading dash or dot.' >&2
        exit 2 ;;
esac
CX_BIN="${CX_BIN:-/Applications/CrossOver.app/Contents/SharedSupport/CrossOver/bin}"
BOTTLES="${BOTTLES:-$HOME/Library/Application Support/CrossOver/Bottles}"
BOTTLE_DIR="$BOTTLES/$BOTTLE"
CONF="$BOTTLE_DIR/cxbottle.conf"
STEAM_EXE="$BOTTLE_DIR/drive_c/Program Files (x86)/Steam/steam.exe"
