#!/bin/sh
# Run without Docker. Needs Python 3.12+ (Ubuntu 24.04) and python3-venv.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
python3 -c 'import sys; sys.exit(sys.version_info < (3, 12))' || {
    echo "Python 3.12 or newer is needed. On older Ubuntu, use Docker instead."; exit 1; }
[ -x "$HERE/.venv/bin/pip" ] || python3 -m venv "$HERE/.venv"
[ -x "$HERE/.venv/bin/evennia" ] || "$HERE/.venv/bin/pip" install evennia==6.1.0
export PATH="$HERE/.venv/bin:$PATH" DATA_DIR="$HERE/data" GAME_FILES="$HERE/game_files"
export EVENNIA_SUPERUSER_USERNAME="${ADMIN_NAME:-admin}"
export EVENNIA_SUPERUSER_PASSWORD="${ADMIN_PASSWORD:-warehouse}"
exec sh "$HERE/docker/start.sh"
