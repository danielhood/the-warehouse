"""Vendors who change how players look, and the mirror to check the result."""

from evennia import create_object

from typeclasses.body_art import CARD_DESC, KINDS
from typeclasses.notes import Fixture
from typeclasses.npcs import NPC


class ClothingVendor(NPC):
    def at_interact(self, player, verb):
        player.msg(
            "The clothing vendor spreads their arms at the racks. \"Whatever you "
            "want to wear, I've likely got it here somewhere. Describe it for me.\"\n"
            "Type |wwear <what you want to wear>|n."
        )


class TattooArtist(NPC):
    def at_interact(self, player, verb):
        last = player.db.last_body_art
        if not last:
            player.msg(
                "The tattoo artist looks up. \"Tattoos in henna, water transfer "
                "or permanent. Body paint, face paint. What are you after?\"\n"
                "Type |wtattoo|n to choose."
            )
            return

        player.msg(
            f"The tattoo artist says, \"Hope you like the {KINDS[last][0]} you got. "
            "By the way, we also do piercings, but you'll have to come by our "
            "main shop, The Bar and Bead.\""
        )
        if not player.db.has_bead_card:
            create_object(
                "typeclasses.body_art.BusinessCard",
                key="business card",
                location=player,
                aliases=["card"],
                attributes=[("desc", CARD_DESC)],
            )
            player.db.has_bead_card = True
            player.msg("The artist hands you a business card. Type |wread card|n.")
        player.msg("(Type |wtattoo|n if you want more work done.)")


class Mirror(Fixture):
    """Looking at it shows you what other players see when they look at you."""

    def get_display_desc(self, looker, **kwargs):
        reflection = looker.get_display_desc(looker, **kwargs)
        return f"{self.db.desc}\n\nYour reflection looks back at you.\n{reflection}"
