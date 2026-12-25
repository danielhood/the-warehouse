#!/bin/sh
# Starts a fresh copy of the game and checks that it serves the web client and
# built the upstairs rooms. Only for throwaway machines: uses default passwords.
set -eu

docker compose up -d --build

QUERY='import sqlite3, sys
db = sqlite3.connect("/data/game/server/evennia.db3")
q = "select 1 from objects_objectdb where db_key = ?"
sys.exit(0 if db.execute(q, ("Damp Hallway",)).fetchone() else 1)'

for _ in $(seq 60); do
    if curl -fsS -o /dev/null http://localhost:4001/webclient/ &&
        docker compose exec -T warehouse python -c "$QUERY"; then
        if docker compose logs | grep -q "Could not build the world"; then
            echo "The world files raised an error."
            exit 1
        fi
        echo "Smoke test passed."
        exit 0
    fi
    sleep 5
done
echo "The game did not come up within five minutes."
exit 1
