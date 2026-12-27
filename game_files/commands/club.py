"""Getting around the party, dancing, drinks and song requests."""

import random

from evennia import Command, create_object, search_tag

from typeclasses.notes import safe
from typeclasses.party import summon_partner
from typeclasses.venue import DRINKS, Drink, find_drink

MAX_DRINKS = 3
MAX_SONG = 80
FILLER = ("to", "towards", "toward", "into", "the", "a")
DANCE_MOVES = [
    "You lose yourself in the beat.",
    "You try something ambitious with your arms. It mostly works.",
    "You bounce along with the crowd.",
]


def announce(player, text):
    """Tell the others in the room. Never put player-written text in here."""
    player.location.msg_contents(text, exclude=[player], mapping={"player": player})


def in_room_with(player, tag):
    """The tagged object, if it is in the room with the player."""
    for obj in search_tag(tag, category="world_id"):
        if obj.location == player.location:
            return obj
    return None


class CmdGo(Command):
    """
    go somewhere

    Usage:
      go <place>
      move to the <place>
    You can also just type the name of the exit.
    """

    key = "go"
    aliases = ["move", "walk", "head"]
    locks = "cmd:all()"
    help_category = "General"

    def func(self):
        player = self.caller
        words = self.args.lower().split()
        while words and words[0] in FILLER:
            words.pop(0)
        place = " ".join(words)

        if not place:
            player.msg("Go where?")
        elif place == "dance":
            player.execute_cmd("dance")
        else:
            for exit_ in player.location.exits:
                if place == exit_.key.lower() or place in exit_.aliases.all():
                    player.execute_cmd(exit_.key)
                    return
            player.msg("You can't get there from here.")


class CmdDance(Command):
    """
    dance

    Usage:
      dance
    """

    key = "dance"
    locks = "cmd:all()"
    help_category = "General"

    def func(self):
        player = self.caller
        if player.location.tags.has("floor_edge", category="world_id"):
            middle = search_tag("floor_middle", category="world_id")[0]
            player.msg("You push into the crowd.")
            player.move_to(middle, move_type="traverse")
        elif not player.location.tags.has("loud", category="music"):
            player.msg("You sway to the muffled bass.")
            announce(player, "{player} sways to the muffled bass.")
            return
        player.msg(random.choice(DANCE_MOVES))
        announce(player, "{player} dances.")
        if player.location.tags.has("floor_middle", category="world_id"):
            summon_partner(player)


class CmdMenu(Command):
    """
    see what the bar serves

    Usage:
      menu
    """

    key = "menu"
    locks = "cmd:all()"
    help_category = "Bar"

    def func(self):
        if not in_room_with(self.caller, "bartender"):
            self.caller.msg("There's no bar here.")
            return
        drinks = "\n".join(f"  {label}" for label, _ in DRINKS.values())
        self.caller.msg(f"|wOpen bar|n\n{drinks}\nType |worder <drink>|n.")


class CmdOrder(Command):
    """
    order a drink at the bar

    Usage:
      order <drink>
    """

    key = "order"
    locks = "cmd:all()"
    help_category = "Bar"

    def func(self):
        player = self.caller
        words = self.args.lower().split()
        if words[:1] in (["a"], ["an"]):
            words = words[1:]
        name = find_drink(" ".join(words))

        if not in_room_with(player, "bartender"):
            player.msg("There's no bar here.")
        elif not name:
            player.msg("The bartender shrugs. Type |wmenu|n to see what there is.")
        elif sum(isinstance(obj, Drink) for obj in player.contents) >= MAX_DRINKS:
            player.msg("The bartender eyes your full hands. \"Finish one first.\"")
        else:
            label, aliases = DRINKS[name]
            create_object(
                "typeclasses.venue.Drink",
                key=label,
                location=player,
                aliases=aliases,
                attributes=[("drink", name)],
            )
            player.msg(f"The bartender slides your {label} across the bar.")
            announce(player, "{player} gets a drink.")


class CmdDrink(Command):
    """
    drink something you are holding

    Usage:
      drink <drink>
    """

    key = "drink"
    locks = "cmd:all()"
    help_category = "Bar"

    def func(self):
        player = self.caller
        name = find_drink(self.args)
        held = [obj for obj in player.contents if isinstance(obj, Drink)]
        if self.args.strip():
            held = [obj for obj in held if obj.db.drink == name]
        if not held:
            player.msg("You aren't holding that drink.")
            return
        label = held[0].key
        held[0].delete()
        player.msg(f"You drink your {label}.")
        announce(player, "{player} finishes a drink.")


class CmdRequest(Command):
    """
    ask the DJ for a song

    Usage:
      request <song name>
    """

    key = "request"
    locks = "cmd:all()"
    help_category = "Bar"

    def func(self):
        player = self.caller
        song = " ".join(self.args.split())
        dj = in_room_with(player, "dj")

        if not dj:
            player.msg("You need to be in front of the DJ.")
        elif not player.db.song_requests:
            player.msg("The DJ can't hear you. They look thirsty, though.")
        elif not song:
            player.msg("Request what? Type |wrequest <song name>|n.")
        elif len(song) > MAX_SONG:
            player.msg(f"Keep the song name to {MAX_SONG} characters.")
        else:
            player.db.song_requests -= 1
            player.msg(f'You shout "{safe(song)}" and the DJ gives you a thumbs up.')
            announce(player, "{player} shouts a request to the DJ.")
            dj.add_request(player, song)
