"""Commands for the pad of paper and the cork board."""

import random

from evennia import Command, create_object, search_tag
from evennia.commands.default.general import CmdGet

from typeclasses.body_art import BusinessCard
from typeclasses.glow_quest import take_sticks
from typeclasses.notes import MAX_HELD, MAX_LENGTH, Note

NOTE_WORDS = ("", "note", "message", "picture", "drawing", "sketch", "paper", "sheet")


def the_board(player):
    """The cork board, if the player is in the room with it."""
    for board in search_tag("cork_board", category="world_id"):
        if board.location == player.location:
            return board
    return None


def held_notes(player):
    return [obj for obj in player.contents if isinstance(obj, Note)]


def announce(player, text):
    """Tell the others in the room. Never put player-written text in here."""
    player.location.msg_contents(text, exclude=[player], mapping={"player": player})


class CmdWrite(Command):
    """
    write a note or draw a picture on the pad

    Usage:
      write <message>
      draw <description of your picture>
    """

    key = "write"
    aliases = ["draw"]
    locks = "cmd:all()"
    help_category = "Notes"

    def func(self):
        player = self.caller
        verb = self.cmdstring.lower()
        kind = "picture" if verb == "draw" else "note"
        text = self.args.strip()
        board = the_board(player)

        if not board:
            player.msg("There's no pad of paper here.")
        elif not text:
            what = "Draw" if kind == "picture" else "Write"
            player.msg(f"{what} what? For example: |w{verb} a cat in headphones|n")
        elif len(text) > MAX_LENGTH:
            player.msg(f"That won't fit on one sheet. Keep it to {MAX_LENGTH} characters.")
        elif len(held_notes(player)) >= MAX_HELD:
            player.msg("Your hands are full of paper. Post or drop some first.")
        else:
            note = create_object(
                "typeclasses.notes.Note",
                key=kind,
                location=player,
                home=board.location,
                aliases=["paper", "sheet"],
                attributes=[("kind", kind), ("text", text)],
            )
            player.ndb.last_note = note
            player.msg(
                f"You tear a sheet from the pad and {verb} on it. "
                f"You're holding the {kind}. Type |wpost|n to pin it up, or keep it."
            )
            announce(player, "{player} scribbles on the pad and tears off the sheet.")


class CmdPost(Command):
    """
    pin a note or picture you are holding to the cork board

    Usage:
      post            (the one you picked up or made last)
      post <name>
    """

    key = "post"
    aliases = ["pin"]
    locks = "cmd:all()"
    help_category = "Notes"

    def func(self):
        player = self.caller
        board = the_board(player)
        if not board:
            player.msg("There's no board here to pin it to.")
            return

        words = self.args.lower().split()
        for marker in ("on", "to"):  # "post note on board"
            if marker in words:
                words = words[: words.index(marker)]
        name = " ".join(words)

        held = held_notes(player)
        if not held:
            player.msg("You have nothing to pin up. Try |wwrite <message>|n first.")
            return
        if name in NOTE_WORDS:
            last = player.ndb.last_note
            note = last if last in held else held[-1]
        else:
            note = player.search(name, candidates=held)
            if not note:
                return

        note.home = board
        note.move_to(board, quiet=True)
        player.msg(f"You take a pin from the jar and pin your {note.key} to the board.")
        announce(player, "{player} pins something to the cork board.")


class CmdRead(Command):
    """
    read the cork board, or a note you are holding

    Usage:
      read board    (one sheet from the board, picked at random)
      read note     (the one you are holding)
      read card     (a business card you are holding)
    """

    key = "read"
    locks = "cmd:all()"
    help_category = "Notes"

    def func(self):
        player = self.caller
        words = self.args.lower().split()
        held = held_notes(player)

        if "card" in words:
            for obj in player.contents:
                if isinstance(obj, BusinessCard):
                    player.msg(obj.db.desc)
                    return

        if held and "board" not in words and words:
            last = player.ndb.last_note
            player.msg((last if last in held else held[-1]).contents_text())
            return

        board = the_board(player)
        if not board:
            player.msg("There's nothing here to read.")
            return
        notes = board.notes()
        if not notes:
            player.msg("The board is empty. Be the first: |wwrite <message>|n")
            return

        # Don't show the same sheet twice in a row if there is another.
        fresh = [note for note in notes if note != player.ndb.last_read] or notes
        note = random.choice(fresh)
        player.ndb.last_read = note
        player.msg(note.contents_text())
        announce(player, "{player} reads something on the cork board.")


class CmdTake(CmdGet):
    """
    pick something up, or take a sheet from the cork board

    Usage:
      take <object>
      take note          (the one you just read, or a random one)
      take note from board
      take glow sticks   (when someone has offered you a pair)
    """

    key = "get"
    aliases = ["grab", "take", "buy"]

    def func(self):
        player = self.caller
        board = the_board(player)
        words = self.args.lower().split()
        from_board = "board" in words and words != ["board"] and words != ["cork", "board"]
        name = " ".join(words)

        if player.db.glow_quest in ("asked", "borrowed") and (
            "sticks" in name or "glowsticks" in name
        ):
            if any(obj.tags.has("hooded_figure", category="world_id")
                   for obj in player.location.contents):
                take_sticks(player)
                return

        # A sheet lying in the room is picked up before one on the board.
        lying = any(isinstance(obj, Note) for obj in player.location.contents)
        if not board or not (from_board or (name in NOTE_WORDS[1:] and not lying)):
            super().func()
            return

        notes = board.notes()
        if not notes:
            player.msg("There's nothing on the board to take.")
        elif len(held_notes(player)) >= MAX_HELD:
            player.msg("Your hands are full of paper. Post or drop some first.")
        else:
            last = player.ndb.last_read
            note = last if last in notes else random.choice(notes)
            note.move_to(player, quiet=True)
            player.ndb.last_note = note
            player.msg(f"You unpin a {note.key} and keep it.\n{note.contents_text()}")
            announce(player, "{player} takes something off the cork board.")
