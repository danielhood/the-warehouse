"""The party: rooms, the DJ and song requests, the bar."""

import time

from evennia import search_tag
from evennia.utils import delay

from typeclasses.glow_quest import wearing_pass
from typeclasses.notes import safe
from typeclasses.npcs import NPC
from typeclasses.objects import Object
from typeclasses.rooms import Room
from typeclasses.scripts import Script

SONG_SECONDS = 300

# name you order: (what you get, other names)
DRINKS = {
    "beer": ("beer", []),
    "glass of wine": ("glass of wine", ["wine", "glass"]),
    "sourpuss shot": ("sourpuss shot", ["sourpuss", "sourpus", "sourpus shot"]),
    "vodka shot": ("vodka shot", ["vodka"]),
    "screwdriver": ("screwdriver", []),
    "dj's delight": ("DJ's delight", ["delight", "djs delight", "dj delight"]),
}


def find_drink(text):
    """The menu entry for what a player typed, or None."""
    text = text.lower().replace("\u2019", "'").strip()
    for name, (label, aliases) in DRINKS.items():
        if text == name or text in aliases:
            return name
    return None


def hear_music(loud, muffled):
    """Tell every player who can hear the DJ. Text may include player input."""
    for quality, text in (("loud", loud), ("muffled", muffled)):
        for room in search_tag(quality, category="music"):
            for obj in room.contents:
                if obj.has_account:
                    obj.msg(text)


class VenueRoom(Room):
    """A room of the party. Its "music" tag says how the DJ sounds there."""


class Drink(Object):
    """A drink from the bar. Can be carried, given away or drunk."""

    def at_post_move(self, source_location, move_type="move", **kwargs):
        super().at_post_move(source_location, move_type=move_type, **kwargs)
        # A leaving guest's things are sent "home". Don't leave glasses there.
        if move_type == "teleport":
            self.delete()

    def get_display_desc(self, looker, **kwargs):
        desc = super().get_display_desc(looker, **kwargs)
        if self.db.drink == "dj's delight" and self.location == looker:
            return "It has a faint blue glow."
        return desc


class Bartender(NPC):
    def at_interact(self, player, verb):
        player.msg("The bartender leans in. \"What'll it be?\" (Try |wmenu|n.)")


class Bouncer(NPC):
    def at_interact(self, player, verb):
        if wearing_pass(player):
            player.msg("The bouncer glances at your VIP pass and nods at the door.")
        else:
            player.msg("The bouncer shakes his head without looking at you.")


class DJ(NPC):
    def at_interact(self, player, verb):
        player.msg("The DJ smiles and nods while continuing to mix. They look thirsty.")

    def at_pre_object_receive(self, arriving_object, source_location, **kwargs):
        if isinstance(arriving_object, Drink) and arriving_object.db.drink == "dj's delight":
            return True
        if source_location and source_location.has_account:
            source_location.msg("The DJ smiles, shakes their head and keeps mixing.")
        return False

    def at_object_receive(self, moved_obj, source_location, move_type="move", **kwargs):
        if not isinstance(moved_obj, Drink):
            return
        player = source_location
        player.db.song_requests = (player.db.song_requests or 0) + 1
        # "give" still needs the glass after this hook, to name it in its
        # messages. Drink it once the command is done.
        delay(0, self.down_drink, moved_obj, player)

    def down_drink(self, drink, player):
        drink.delete()
        player.msg(
            "The DJ downs the DJ's delight, lifts one headphone and shouts, "
            "\"What do you want to hear?\" Type |wrequest <song name>|n."
        )

    def add_request(self, player, song):
        queue = list(self.db.queue or [])
        queue.append((song, player.key))
        self.db.queue = queue
        if self.db.now_playing:
            player.msg(f"The DJ nods. Your song is number {len(queue)} in line.")
        else:
            self.play_next()

    def play_next(self):
        queue = list(self.db.queue or [])
        if not queue:
            return
        song, name = queue.pop(0)
        self.db.queue = queue
        self.db.now_playing = (song, name)
        self.db.ends_at = time.time() + SONG_SECONDS
        what = f'"{safe(song)}" (requested by {safe(name)})'
        hear_music(
            f"The DJ mixes in a new track: {what}.",
            f"Through the ceiling you hear the DJ start {what}.",
        )

    def check_song(self):
        if self.db.now_playing and time.time() >= self.db.ends_at:
            song, name = self.db.now_playing
            self.db.now_playing = None
            what = f'"{safe(song)}"'
            hear_music(f"{what} comes to an end.", f"Upstairs, {what} comes to an end.")
            self.play_next()


class Setlist(Script):
    """Checks every few seconds whether the requested song has finished."""

    def at_script_creation(self):
        self.key = "setlist"
        self.interval = 5
        self.persistent = True

    def at_repeat(self, **kwargs):
        self.obj.check_song()
