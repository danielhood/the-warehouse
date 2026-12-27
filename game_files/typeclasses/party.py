"""
NPCs who turn up to dance in the middle of the floor, then leave again.

They wait out of the world (no location) until a player's dancing brings one
in. To add another, add them to DANCERS in world/upstairs.py. Side quest
characters get their own typeclass, like GlowGuy.
"""

import random

from evennia import search_tag
from evennia.utils import delay

from typeclasses.glow_quest import GlowSticks, later, sell_sticks
from typeclasses.npcs import NPC

PARTNER_CHANCE = 0.5
STAY_SECONDS = 15
PARTY_LINES = [
    "Amazing party!",
    "Haven't seen a light show like this in weeks!",
    "I think this dj is from out of town!",
    "Keep moving! This night is soo not over!",
]


def summon_partner(player):
    """Maybe bring someone over to dance with the player."""
    if random.random() >= PARTNER_CHANCE:
        return
    waiting = [npc for npc in search_tag("dancer", category="pool") if not npc.location]
    if not waiting:
        return
    npc = random.choice(waiting)
    npc.location = player.location
    player.msg(f"{npc.db.arrival} and starts dancing with you.")
    player.location.msg_contents(
        f"{npc.db.arrival} and starts dancing with {{player}}.",
        exclude=[player],
        mapping={"player": player},
    )
    delay(STAY_SECONDS, wander_off, npc)


def wander_off(npc):
    room = npc.location
    if room:
        npc.location = None
        room.msg_contents(f"The {npc.key} wanders back off into the crowd.")


class PartyGoer(NPC):
    def at_interact(self, player, verb):
        player.msg(f"The {self.key} shouts, \"{random.choice(PARTY_LINES)}\"")


class GlowGuy(NPC):
    """Starts the glow stick quest, and buys the sticks."""

    def at_interact(self, player, verb):
        if player.db.glow_quest in ("sold", "done"):
            player.msg(f"The {self.key} shouts, \"Best night ever. Thank you!\"")
            return
        player.msg(
            f"The {self.key} leans in. \"Hey, do you know where I can find "
            "something to brighten up my night?\""
        )
        if not player.db.glow_quest:
            player.db.glow_quest = "asked"

    def at_object_receive(self, moved_obj, source_location, move_type="move", **kwargs):
        if isinstance(moved_obj, GlowSticks):
            later(sell_sticks, f"The {self.key}", source_location, moved_obj)
