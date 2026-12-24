"""
Milestone 1: the warehouse basement, where every player arrives.

Edit the text here, then restart the server. build() runs on every start and
updates the existing room and NPC rather than making new ones, so changes made
in-game to these texts are overwritten by what is in this file.
"""

from evennia import create_object, search_tag
from evennia.objects.models import ObjectDB

ROOM_NAME = "Warehouse Basement"
ROOM_DESC = (
    "A basement room in an old warehouse space: bare concrete, brick walls, a "
    "low ceiling. Somewhere above, driving electronic music is playing. Down "
    "here it is mostly bass."
)
ROOM_AMBIENCE = [
    "The bass from upstairs hums through the concrete.",
    "Somewhere above, the beat drops out for a moment, then slams back in.",
    "Dust drifts from the ceiling in time with the kick drum.",
]

FIGURE_NAME = "figure in a hoodie"
FIGURE_ALIASES = ["figure", "hoodie", "person", "someone", "stranger", "hooded figure", "npc"]
FIGURE_DESC = (
    "Hood up, headphones on, leaning against the wall and nodding slightly to "
    "a beat."
)


def build():
    # Evennia always makes room #2 and starts new players there. We turn that
    # room into the basement. On the very first start it may not exist yet, but
    # Evennia restarts itself once after setup and this runs again.
    room = ObjectDB.objects.filter(id=2).first()
    if not room:
        return

    room.key = ROOM_NAME
    room.db.desc = ROOM_DESC
    room.db.ambience = ROOM_AMBIENCE
    if not room.scripts.has("ambience"):
        room.scripts.add("typeclasses.ambience.RoomAmbience")

    # The tag is how we find the same NPC again, even if it is renamed.
    found = list(search_tag("hooded_figure", category="world_id"))
    if found:
        figure = found[0]
    else:
        figure = create_object(
            "typeclasses.npcs.HoodedFigure",
            key=FIGURE_NAME,
            location=room,
            home=room,
            tags=[("hooded_figure", "world_id")],
        )
    figure.key = FIGURE_NAME
    figure.aliases.add(FIGURE_ALIASES)
    figure.db.desc = FIGURE_DESC
