"""Vendors who change how players look, and the mirror to check the result."""

from typeclasses.notes import Fixture
from typeclasses.npcs import NPC


class ClothingVendor(NPC):
    def at_interact(self, player, verb):
        player.msg(
            "The clothing vendor spreads their arms at the racks. \"Whatever you "
            "want to wear, I've likely got it here somewhere. Describe it for me.\"\n"
            "Type |wwear <what you want to wear>|n."
        )


class Mirror(Fixture):
    """Looking at it shows you what other players see when they look at you."""

    def get_display_desc(self, looker, **kwargs):
        reflection = looker.get_display_desc(looker, **kwargs)
        return f"{self.db.desc}\n\nYour reflection looks back at you.\n{reflection}"
