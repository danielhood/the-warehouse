#!/bin/sh
# Creates the game on first run, copies in our files, then runs the server.
# Used by both Docker and run-native.sh.
set -e
: "${DATA_DIR:?}" "${GAME_FILES:?}"

mkdir -p "$DATA_DIR"
cd "$DATA_DIR"
[ -d game ] || evennia --init game
cp -r "$GAME_FILES"/. game/
cd game

rm -f server/*.pid            # left behind if the server was killed
evennia migrate

TAIL=
stop() {
    trap - TERM INT
    evennia stop || true
    [ -z "$TAIL" ] || kill "$TAIL" 2>/dev/null || true
    exit 0
}
trap stop TERM INT

evennia start || echo "evennia start reported a problem; see the log below"
mkdir -p server/logs
touch server/logs/server.log server/logs/portal.log
tail -n 20 -F server/logs/server.log server/logs/portal.log &
TAIL=$!
wait "$TAIL"
