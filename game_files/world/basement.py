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
    "here it is mostly bass. A small desk sits in one corner, with a cork board "
    "on the wall above it."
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

# Things in the room: (tag, typeclass, name, other names, description)
FIXTURES = [
    ("desk", "typeclasses.notes.Fixture", "small desk", ["desk", "table"],
     "A small, scratched desk. On it are a pad of paper, a pen and a jar of push pins."),
    ("pad", "typeclasses.notes.Fixture", "pad of paper", ["pad"],
     "A pad of plain paper. Type |wwrite <message>|n or |wdraw <picture>|n to use it."),
    ("pen", "typeclasses.notes.Fixture", "pen", ["biro"],
     "A cheap black pen that still works."),
    ("pins", "typeclasses.notes.Fixture", "jar of push pins", ["jar", "pins", "push pins"],
     "A glass jar full of coloured push pins."),
    ("cork_board", "typeclasses.notes.CorkBoard", "cork board", ["board", "corkboard"],
     "A cork board, pocked with old pin holes."),
]


def ensure(room, tag, typeclass, key, aliases, desc):
    """Find the tagged object, or create it, then apply the text in this file."""
    found = list(search_tag(tag, category="world_id"))
    if found:
        obj = found[0]
    else:
        obj = create_object(
            typeclass,
            key=key,
            location=room,
            home=room,
            tags=[(tag, "world_id")],
        )
    obj.key = key
    obj.aliases.add(aliases)
    obj.db.desc = desc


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

    # The tag is how we find the same object again, even if it is renamed.
    ensure(room, "hooded_figure", "typeclasses.npcs.HoodedFigure",
           FIGURE_NAME, FIGURE_ALIASES, FIGURE_DESC)
    for fixture in FIXTURES:
        ensure(room, *fixture)
