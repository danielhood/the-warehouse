"""
Players, and how they look to each other.

Each part of a player's look is bought from a vendor and saved on the
character. To add one for a new vendor, add it to LOOKS.
"""

from evennia.objects.objects import DefaultCharacter

from typeclasses.notes import safe
from typeclasses.objects import ObjectParent

# (attribute, label shown in front of it), in the order they are listed
LOOKS = [
    ("outfit", "Wearing"),
]


class Character(ObjectParent, DefaultCharacter):
    default_description = "Still dressed in whatever they arrived in."

    def get_look_lines(self):
        """What the player has chosen, one line per part."""
        return [
            f"{label}: {safe(self.attributes.get(attr))}"
            for attr, label in LOOKS
            if self.attributes.get(attr)
        ]

    def get_display_desc(self, looker, **kwargs):
        lines = self.get_look_lines()
        if not lines:
            return super().get_display_desc(looker, **kwargs)
        if self.db.desc:  # keep a description of their own too
            lines.insert(0, self.db.desc)
        return "\n".join(lines)
