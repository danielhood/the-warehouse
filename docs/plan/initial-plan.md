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

## Next steps

1. **Run milestone 1** on the Ubuntu host with two browsers. Fix what breaks.
2. **Decide what is on the floor above** and how players get there.
3. **Milestone 2: the floor above.** Suggested scope:
   - a way up from the basement
   - one or two rooms, with the source of the music
   - the first side quest, finishable alone in a few minutes
4. **Small quest system**, built for that first quest: tracks each player's
   progress and shows it with a `quests` command.
5. **Grow the world** one room or side quest at a time, then add the main story.
6. **Rehearse on the event network** with several machines, and back up the
   database.

## Open questions

- What is on the floor above, and who is up there?
- What is the main story line?
- Do changes players make to the world last, or reset after a while? With people
  coming and going, a reset keeps things fresh for new arrivals.
- Should guests keep progress? Today they are deleted when they leave, and only
  players with an account are saved.
- How many people are expected at once? Guest names currently stop at 40.
- How long should a typical visit be? This sets the size of the side quests.
