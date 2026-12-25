#!/bin/sh
# Run on the game server by deploy/warehouse-update.
set -eu

ENV_FILE=${ENV_FILE:-/etc/the-warehouse.env}
BACKUPS=${BACKUPS:-$HOME/warehouse-backups}

[ -r "$ENV_FILE" ] || { echo "Missing $ENV_FILE (see docs/deploy.md)"; exit 1; }
grep -q '^ADMIN_PASSWORD=.' "$ENV_FILE" || { echo "Set ADMIN_PASSWORD in $ENV_FILE"; exit 1; }

# A fixed project name keeps using the same saved-world volume.
compose() { docker compose -p the-warehouse --env-file "$ENV_FILE" "$@"; }

compose build   # the old game keeps running if this fails

if [ -n "$(compose ps -aq warehouse)" ]; then
    compose stop warehouse
    mkdir -p "$BACKUPS"
    chmod 700 "$BACKUPS"
    if ! compose cp warehouse:/data/game/server/evennia.db3 \
        "$BACKUPS/evennia-$(date +%Y%m%d-%H%M%S).db3"; then
        echo "Backup failed; restarting the old game and stopping here."
        compose start warehouse
        exit 1
    fi
    # keep the newest ten
    ls -1t "$BACKUPS"/evennia-*.db3 | tail -n +11 | xargs -r rm --
fi

compose up -d --force-recreate

for _ in $(seq 60); do
    if curl -fsS -o /dev/null http://localhost:4001/webclient/; then
        echo "Deployed."
        exit 0
    fi
    sleep 5
done
compose logs --tail 100
echo "Deployed, but the web client is not answering."
exit 1
