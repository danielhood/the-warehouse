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

# "evennia start" only waits about ten seconds, which a slow machine can exceed
# before the game itself has been launched. Keep asking until the web client
# answers; asking again when the game is already up does no harm.
up() {
    python -c 'from urllib.request import urlopen
urlopen("http://localhost:4001/webclient/", timeout=10)' 2>/dev/null
}
for attempt in 1 2 3 4 5 6 7 8 9 10; do
    evennia start || true
    up && break
    echo "Game not answering yet (attempt $attempt); waiting."
    sleep "${START_WAIT:-30}" &
    wait $!
    up && break
done
up || echo "The game did not start; see the log below."
mkdir -p server/logs
touch server/logs/server.log server/logs/portal.log
tail -n 20 -F server/logs/server.log server/logs/portal.log &
TAIL=$!
wait "$TAIL"
