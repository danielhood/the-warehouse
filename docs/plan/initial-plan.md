# Initial plan

Written 23 December 2026, from the first planning session.

## What we're making

A small text-based multiplayer game that runs as a side feature of a LAN event
with friends. Players connect from a browser with a basic command line.

### Requirements

- Browser client with a simple command line. Nothing to install for players.
- Hosted locally on Ubuntu, optionally in Docker.
- NPCs, chat between players and interactions between players.
- Quick progress for players.
- Minimal security, since it only runs on a trusted LAN.
- Built on an existing open source framework.

### Design direction

- **A small world with many small side quests.** A main story line exists, and
  players choose whether to follow it.
- **No forced cooperation.** Everything can be progressed alone.
- **Drop in, drop out.** Players come and go during the event.
- **Changing the world is the focus.** Players manipulate parts of the world
  and interact with each other.

This replaced the first idea from the session: a three-hour, five-act story for
a fixed party. That idea is dropped.

## Framework: Evennia

| Option | Verdict |
| --- | --- |
| **Evennia** (Python) | Chosen. Includes a browser client, chat channels, accounts and saved worlds. Runs in Docker. |
| GoMud (Go) | Runner-up. Comes with a playable world and quests, but is still before version 1.0. |
| Ranvier (Node.js) | Ruled out. Main repo last updated in 2023. |

Evennia has no quest system, so we write our own.

## How it's put together

- `game_files/` holds only our code and text. On every start it is copied over
  a standard Evennia game folder, which is kept out of the repo.
- World files run on every start and update what already exists, so editing text
  and restarting is enough.
- One command covers acting on things (`talk`, `poke`, `touch` and so on). Any
  object can react by defining `at_interact(player, verb)`. New things to play
  with plug in here.
- Accounts and world state are in Evennia's default SQLite database, in the
  `warehouse-data` Docker volume.

## Milestone 1: the basement

- [x] Players arrive in the basement room of an old warehouse space.
- [x] Driving electronic music can be heard somewhere above.
- [x] An NPC in a hoodie and headphones leans against a wall. Interacting only
      makes them look up at the player, point to the floor above and smile.
- [x] Guest login, saved accounts and player chat.
- [ ] First run on a real server, using the README checklist.

The code was written without access to a running Evennia. The hooks were checked
against Evennia's source, and the game logic and start script were tested with
stand-ins.

There is no way out of the basement yet.

## The desk and cork board

The first thing players can change. In the basement corner are a desk, a pad of
paper, a pen and a jar of push pins, with a cork board above.

- [x] Write a short message or describe a picture.
- [x] Keep the sheet or pin it to the board.
- [x] Reading the board shows one sheet at random.
- [x] Sheets can be taken from the board.
- [ ] Try it on a live server with two browsers.

## Milestone 2: the party upstairs

- [x] Door at the back of the basement, damp hallway with one bulb, stairs up.
- [x] Dance floor edge and middle, DJ, lobby with street doors, bar room.
- [x] Bouncer blocks the room behind the DJ.
- [x] Open bar, and song requests in exchange for a DJ's delight.
- [ ] Try it on a live server with several browsers.

## Player looks

Vendors with tables in the bar let players customize how others see them.
Open to everyone early on, not locked behind an achievement.

- [x] Clothing vendor: players describe any outfit with `wear`.
- [x] Mirror to preview it.
- [x] Tattoo artist: tattoos, body paint and face paint, with a card for the
      main shop.
- [ ] Piercings at the main shop, The Bar and Bead (354 Alley Ave).
- [ ] More vendors for other parts of a player's look.
- [ ] Try it on a live server with two browsers.

## Dancing partners and first side quest

- [x] Dancing in the middle of the floor can bring over an NPC for 15 seconds.
- [x] Glow stick quest, earning a VIP pass to the room behind the DJ.
- [ ] Something to do in the back room.
- [ ] More side quests started on the dance floor.

## Next steps

1. **Run milestones 1 and 2** on the Ubuntu host. Fix what breaks.
2. ~~**First side quest**, finishable alone in a few minutes.~~ Glow sticks.
3. **Small quest system**, built for that quest, with a `quests` command.
4. **Grow the world**, then add the main story.
5. **Rehearse on the event network** with several machines, and back up the
   database.

## Open questions

- What happens in the back room behind the bouncer? (A VIP pass gets you in.)
- Can players go out to the street?
- What is the main story line?
- Do changes players make to the world last, or reset after a while?
- Should guests keep progress? Today they are deleted when they leave.
- How many people are expected at once? Guest names currently stop at 40.
- How long should a typical visit be?
