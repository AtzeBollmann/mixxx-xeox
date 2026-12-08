#!/bin/bash

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

MIXXX="${MIXXX_BIN:-$(command -v mixxx || true)}"
BRIDGE="${XEOX_BRIDGE:-$SCRIPT_DIR/xeox-midi.py}"
SETTINGS="${XEOX_SETTINGS_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/mixxx-xeox}"
LOG="$SETTINGS/xeox-midi.log"

bridge_pid=""
mixxx_pid=""

cleanup() {
    trap - EXIT INT TERM

    if [[ -n "$mixxx_pid" ]] && kill -0 "$mixxx_pid" 2>/dev/null; then
        kill -TERM "$mixxx_pid" 2>/dev/null
        wait "$mixxx_pid" 2>/dev/null
    fi

    if [[ -n "$bridge_pid" ]] && kill -0 "$bridge_pid" 2>/dev/null; then
        kill -TERM "$bridge_pid" 2>/dev/null
        wait "$bridge_pid" 2>/dev/null
    fi
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

if [[ -z "$MIXXX" || ! -x "$MIXXX" ]]; then
    echo "Fehler: Mixxx nicht gefunden. MIXXX_BIN setzen."
    exit 1
fi

if [[ ! -f "$BRIDGE" ]]; then
    echo "Fehler: MIDI-Bridge nicht gefunden: $BRIDGE"
    exit 1
fi

mkdir -p "$SETTINGS" || exit 1

exec 9>"$SETTINGS/.xeox.lock"
if ! flock -n 9; then
    echo "XEOX läuft bereits. Kein zweiter Start."
    exit 1
fi

echo "Starte XEOX MIDI-Bridge..."
python3 -u "$BRIDGE" 9>&- > "$LOG" 2>&1 &
bridge_pid=$!

ready=0
for i in {1..50}; do
    if grep -q "XEOX MIDI bereit" "$LOG"; then
        ready=1
        break
    fi

    if ! kill -0 "$bridge_pid" 2>/dev/null; then
        echo "Fehler beim Start der MIDI-Bridge:"
        cat "$LOG"
        exit 1
    fi

    sleep 0.1
done

if [[ "$ready" != 1 ]]; then
    echo "Fehler: MIDI-Bridge wurde nicht rechtzeitig bereit."
    cat "$LOG"
    exit 1
fi

echo "MIDI-Bridge bereit. Starte Mixxx..."

"$MIXXX" --settings-path "$SETTINGS" "$@" 9>&- &
mixxx_pid=$!

wait "$mixxx_pid"
status=$?
mixxx_pid=""

exit "$status"
