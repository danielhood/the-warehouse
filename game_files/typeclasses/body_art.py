"""
Tattoos and paint on players, and the card from the tattoo artist's shop.

A player's body art is a list in db.body_art. Each entry is a dict:
    kind    a key of KINDS
    where   the body location, as the player typed it
    image   what the player asked for, or None if a cover-up went wrong
"""

from typeclasses.notes import safe
from typeclasses.objects import Object

PERMANENT = "permanent"
# kind: (name, can it be washed off)
KINDS = {
    PERMANENT: ("permanent tattoo", False),
    "henna": ("henna tattoo", True),
    "transfer": ("water transfer tattoo", True),
    "body_paint": ("body paint", True),
    "face_paint": ("face paint", True),
}
COVER_UP_CHANCE = 0.6

CARD_DESC = (
    "The Bar and Bead - All your piercing and body image needs! "
    "354 Alley Ave, phone: (313) 555-HOLE"
)


def body_art(player):
    """A plain copy of the player's body art. Save changes with db.body_art."""
    return [dict(art) for art in player.db.body_art or []]


def art_line(art):
    """One body image as others see it. Safe to send to players."""
    where = safe(art["where"])
    if art["image"] is None:
        return f"Unrecognizable tattoo ({where})"
    name = KINDS[art["kind"]][0].capitalize()
    return f"{name} ({where}): {safe(art['image'])}"


class BusinessCard(Object):
    """The Bar and Bead's card."""

    def at_post_move(self, source_location, move_type="move", **kwargs):
        super().at_post_move(source_location, move_type=move_type, **kwargs)
        # A leaving guest's things are sent "home". Don't leave cards there.
        if move_type == "teleport":
            self.delete()
