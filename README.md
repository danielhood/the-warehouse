# The Warehouse

A small multiplayer text adventure (MUD) for a LAN event, played in the
browser. Players drop in and out, explore an old warehouse, pick up side
quests, change things in the world and run into each other.

Built on [Evennia](https://www.evennia.com) 6.1 (Python). Runs on Ubuntu, with
or without Docker.

**Status:** milestone 1, the basement, is written but not yet tested on a live
Evennia server. See the [initial plan](docs/plan/initial-plan.md) for the
design and next steps.

## Start it with Docker

    git clone https://github.com/danielhood/the-warehouse
    cd the-warehouse
    echo "ADMIN_PASSWORD=pick-something" > .env
    docker compose up -d --build

The admin name and password are only read the first time the game starts.
Without a `.env` file they are `admin` / `warehouse`, which anyone can read
here, so set your own.

## Start it without Docker

Needs Python 3.12 or newer (Ubuntu 24.04 has it).

    sudo apt install python3-venv
    ADMIN_PASSWORD=pick-something ./run-native.sh

## Deploy automatically

See [docs/deploy.md](docs/deploy.md).

## Play

Open `http://<server-ip>:4001/webclient` and type `connect guest`.

Guests are deleted when they leave. `create <name> <password>` makes a player
who is saved.

If other machines can't connect: `sudo ufw allow 4001:4002/tcp`

Login security is relaxed for a trusted LAN. Don't put this server on the
internet as it is.

## Check milestone 1

1. `look` shows the basement, the music and a figure in a hoodie.
2. `talk figure`, `poke person` or `wave` makes them look up, point and smile.
3. A second browser in the room sees that happen to the first player.
4. `say hello` reaches the other player.
5. Wait 90 seconds for a background message about the music.

## The desk and cork board

| Command | What it does |
| --- | --- |
| `write <message>` / `draw <picture>` | Make a sheet, which you then hold |
| `post` | Pin it to the cork board |
| `read board` | Read one sheet from the board, at random |
| `take note` | Keep the one you just read |
| `read note` | Read one you are holding |

Sheets hold 200 characters and players can carry five. If a guest leaves while
holding sheets, ones that were pinned before go back on the board and new ones
are left in the room.

## The party upstairs

The basement door leads to a damp hallway, and its stairs lead up to the dance
floor.

    hallway - edge of floor - middle of floor - DJ - back room (VIP pass)
                                   |
                            lobby and bar room

| Command | What it does |
| --- | --- |
| `door`, `up`, `middle`, `dj`, `bar`, `lobby` | Move (`go <place>` also works) |
| `dance` | Dance |
| `menu`, `order <drink>`, `drink <drink>` | Use the open bar |
| `give delight to dj` | Earn a song request |
| `request <song name>` | Everyone hears the DJ play it for five minutes |

Requests made while a song is playing wait in line.

## Clothes

A vendor in the bar room has whatever you want to wear.

| Command | What it does |
| --- | --- |
| `talk vendor` | Hear how it works |
| `wear <description>` | Wear it; others see it when they look at you |
| `wear nothing` | Take it off |
| `look mirror` | See how you look |

## Tattoos and paint

A tattoo artist in the bar room does permanent, henna and water transfer
tattoos, body paint and face paint. Have as many as you like.

| Command | What it does |
| --- | --- |
| `talk artist` | Hear what's on offer |
| `tattoo` | Pick a type, a body location and the image (`q` leaves) |
| `wash` | Remove anything that isn't permanent |
| `read card` | Read the shop's business card |

A permanent tattoo can't be removed. It can be covered with another, which
works 60% of the time and otherwise leaves an unrecognizable tattoo.

## Dancing partners and the glow stick quest

`dance` in the middle of the floor has a 50% chance of bringing someone over.
`talk` to them within 15 seconds, before they wander off. After three others,
the next one your dancing brings is always the one with the side quest.

One of them starts a side quest. Spoilers:

1. The guy in gold-rimmed sunglasses asks for something bright. `talk` to him.
2. The figure in the basement now offers glow sticks: `take glow sticks`.
3. Dance until he is back, then `give glow sticks to sunglasses guy`.
4. `give $5 to figure`, then `wear vip pass`.
5. The bouncer lets you into the back room.

## Change things

| What | Where |
| --- | --- |
| Room and NPC text | `game_files/world/basement.py`, `upstairs.py` |
| Vendors, mirror, how players look | `game_files/typeclasses/vendors.py`, `characters.py`, `game_files/commands/style.py` |
| Tattoos, paint, the shop's card | `game_files/typeclasses/body_art.py`, `game_files/commands/tattoo.py` |
| Dance partners | `DANCERS` in `game_files/world/upstairs.py`, `game_files/typeclasses/party.py` |
| Glow stick quest | `game_files/typeclasses/glow_quest.py` |
| DJ, drinks, song length | `game_files/typeclasses/venue.py` |
| How NPCs react | `game_files/typeclasses/npcs.py` |
| Verbs players can use | `game_files/commands/interact.py` |
| Desk and board | `game_files/commands/board.py`, `game_files/typeclasses/notes.py` |
| Login screen | `game_files/server/conf/connection_screens.py` |

After editing: `docker compose restart` (or stop and rerun `run-native.sh`).

Logs: `docker compose logs -f`. Wipe everything, including players:
`docker compose down -v`.
