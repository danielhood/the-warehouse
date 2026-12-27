"""
Milestone 2: the hallway and the party upstairs.

Edit the text here, then restart the server.
"""

from evennia import create_object, search_tag

from world.common import ensure

ROOM = "typeclasses.venue.VenueRoom"
EXIT = "typeclasses.exits.Exit"
FIXTURE = "typeclasses.notes.Fixture"

# tag: (name, music, description, background lines)
# music is how the DJ sounds from there: "loud" or "muffled".
ROOMS = {
    "hallway": (
        "Damp Hallway", "muffled",
        "A narrow hallway lit by a single incandescent bulb hanging from the "
        "ceiling. The floor is slightly damp and the air smells musty. At the "
        "far end a stairwell leads up, toward the music.",
        ["The bulb flickers, then steadies.",
         "Somewhere above, a crowd cheers."],
    ),
    "floor_edge": (
        "Edge of the Dance Floor", "loud",
        "You are at one side of a large room filled with interesting people "
        "dancing to electronic music. Lights and lasers pick out parts of the "
        "crowd, seemingly at random. Across the room you can see the DJ. The "
        "stairs you came up lead back down.",
        ["A laser sweeps across a face painted silver.",
         "A strobe catches someone dancing in a fur coat and goggles.",
         "Someone in head-to-toe fun fur bounces by, arms stacked with candy "
         "bracelets."],
    ),
    "floor_middle": (
        "Middle of the Dance Floor", "loud",
        "Bodies move on every side of you. The DJ is up ahead. From here you "
        "can see the lobby, and a side room with a bar.",
        ["Green lasers fan out just above your head.",
         "The crowd throws its hands up as the bass returns.",
         "Someone in a mirrored jacket spins past you.",
         "A dancer with a mohawk, phat pants and reflective suspenders stomps "
         "to the beat."],
    ),
    "dj_area": (
        "In Front of the DJ", "loud",
        "The speakers here rattle your ribs. The DJ works the decks behind a "
        "table of gear. Behind the DJ is a door to another room, and a bouncer "
        "stands squarely in front of it.",
        ["The DJ nudges a fader and grins at the front row.",
         "A white light swings over the decks.",
         "The bouncer looks in your direction with no expression on his face.",
         "The bouncer surveys the crowd, subtly nodding to the beat."],
    ),
    "lobby": (
        "Lobby", "loud",
        "The front lobby of the warehouse. The music is a little softer here. "
        "A set of heavy doors leads out to the street.",
        ["Cold air slips in around the street doors.",
         "The sound of a bus rumbling by can be heard from outside.",
         "Someone opens the door from the main room, looks around, and quickly "
         "darts back inside."],
    ),
    "back_room": (
        "Back Room", "muffled",
        "A small room behind the DJ: worn velvet couches, low red light and a "
        "cooler of water. The door takes the edge off the music.",
        [],
    ),
    "bar": (
        "Bar Room", "loud",
        "A side room with a long bar. It's an open bar tonight. A chalkboard "
        "lists the drinks. Type |wmenu|n to read it. Along one wall a vendor "
        "has set up a stall: racks of clothes, a table of accessories and a "
        "tall mirror. Next to it, a tattoo artist sits at a small table.",
        ["Glasses clink. Someone shouts an order over the music.",
         "The bartender quickly wipes down the counter of the bar.",
         "The bartender smoothly flips a bottle in the air while mixing a drink."],
    ),
}

# (from, to, name, other names). Every name can be typed to go that way.
EXITS = [
    ("basement", "hallway", "door", ["back door"]),
    ("hallway", "basement", "basement door", ["door", "basement", "back"]),
    ("hallway", "floor_edge", "stairs", ["up", "upstairs", "stairwell"]),
    ("floor_edge", "hallway", "stairs", ["down", "downstairs", "stairwell"]),
    ("floor_edge", "floor_middle", "middle",
     ["dj", "dance floor", "floor", "middle of the room", "middle of the floor"]),
    ("floor_middle", "floor_edge", "side", ["edge", "back", "side of the room"]),
    ("floor_middle", "dj_area", "dj", ["dj booth", "front"]),
    ("floor_middle", "lobby", "lobby", []),
    ("floor_middle", "bar", "bar", ["side room"]),
    ("dj_area", "floor_middle", "middle", ["back", "dance floor", "floor"]),
    ("back_room", "dj_area", "door", ["dj", "out", "back"]),
    ("lobby", "floor_middle", "dance floor", ["middle", "floor", "back"]),
    ("bar", "floor_middle", "dance floor", ["middle", "floor", "back"]),
]

# Exits that are there to be seen but not used: (room, name, other names, reply)
BLOCKED = [
    ("lobby", "street doors", ["street", "doors", "outside"],
     "You push a door open, feel the cold, and decide the night isn't over."),
]

# (room, tag, typeclass, name, other names, description)
PEOPLE = [
    ("dj_area", "dj", "typeclasses.venue.DJ", "DJ", ["the dj"],
     "Headphones over one ear, completely in the mix. The DJ looks thirsty."),
    ("dj_area", "bouncer", "typeclasses.venue.Bouncer", "bouncer", ["guard"],
     "Large, calm and not moving."),
    ("bar", "bartender", "typeclasses.venue.Bartender", "bartender", ["barkeep"],
     "Quick hands, rolled-up sleeves."),
    ("bar", "chalkboard", FIXTURE, "chalkboard", ["drinks list"],
     "Beer, glass of wine, sourpuss shot, vodka shot, screwdriver, DJ's delight."),
    ("bar", "clothing_vendor", "typeclasses.vendors.ClothingVendor",
     "clothing vendor", ["vendor", "seller"],
     "Wearing at least three decades of fashion at once, and pulling it off."),
    ("bar", "clothing_racks", FIXTURE, "clothing rack",
     ["racks", "rack", "clothing racks", "clothes", "clothing"],
     "Rack after rack of one-off pieces: fur, sequins, mesh, vinyl and things "
     "that are harder to name. No two alike, and no price tags."),
    ("bar", "accessory_table", FIXTURE, "accessory table",
     ["table", "accessories"],
     "A table heaped with goggles, hats, candy bracelets, chains, gloves and "
     "glow sticks."),
    ("bar", "mirror", "typeclasses.vendors.Mirror", "mirror",
     ["tall mirror", "in mirror", "in the mirror", "into the mirror"],
     "A tall mirror in a chipped gold frame, leaning against the wall."),
    ("bar", "tattoo_artist", "typeclasses.vendors.TattooArtist",
     "tattoo artist", ["artist", "tattooist"],
     "Both arms inked to the knuckles, snapping on a fresh pair of gloves."),
    ("bar", "tattoo_table", FIXTURE, "tattoo table", [],
     "A small table with inks, henna cones, sheets of water transfers, pots "
     "of paint and a buzzing tattoo machine."),
]

# Who can turn up when someone dances in the middle of the floor:
# (tag, typeclass, name, other names, how they arrive, description)
PARTY = "typeclasses.party.PartyGoer"
DANCERS = [
    ("dancer_pigtails", PARTY, "girl with pink pigtails", ["girl", "pigtails"],
     "A girl with pink pigtails bounces out of the crowd",
     "All energy, and a fantastic dancer. She hasn't stood still all night."),
    ("dancer_braids", PARTY, "girl with silver braids", ["girl", "braids"],
     "A girl with silver braids spins out of the crowd",
     "Full of energy and dancing like she invented it."),
    ("dancer_tiedye", PARTY, "long haired guy in a tie-dye shirt",
     ["guy", "long haired guy", "tie-dye", "tie die"],
     "A long haired guy in a tie-dye shirt sways out of the crowd",
     "Long hair, a swirl of tie-dye and a very relaxed smile."),
    ("dancer_spiky", PARTY, "guy with spiky hair and sunglasses",
     ["guy", "spiky guy", "spiky hair"],
     "A guy with spiky hair and sunglasses pops out of the crowd",
     "Hair in sharp spikes, sunglasses on, indoors, at night."),
    ("dancer_cat", PARTY, "tall guy in a cat costume", ["guy", "cat", "tall guy"],
     "A tall guy in an amazing cat costume prowls out of the crowd",
     "Ears, whiskers, a long swishing tail: a truly amazing cat costume."),
    ("glow_guy", "typeclasses.party.GlowGuy", "guy in gold-rimmed sunglasses",
     ["guy", "gold-rimmed sunglasses", "sunglasses guy", "dark haired guy"],
     "A dark haired guy in gold-rimmed sunglasses slides out of the crowd",
     "Dark hair, a slick collared shirt and gold-rimmed sunglasses."),
]


def build():
    basement = list(search_tag("basement", category="world_id"))
    if not basement:
        return  # very first start; Evennia restarts once and this runs again
    rooms = {"basement": basement[0]}

    for tag, (key, music, desc, ambience) in ROOMS.items():
        room = ensure(None, tag, ROOM, key, [], desc)
        room.tags.add(music, category="music")
        room.db.ambience = ambience
        if not room.scripts.has("ambience"):
            room.scripts.add("typeclasses.ambience.RoomAmbience")
        rooms[tag] = room

    for start, end, key, aliases in EXITS:
        ensure(rooms[start], f"exit_{start}_{end}", EXIT, key, aliases, None,
               destination=rooms[end])

    for start, key, aliases, reply in BLOCKED:
        door = ensure(rooms[start], f"blocked_{start}", EXIT, key, aliases, None,
                      destination=rooms[start])
        door.locks.add("traverse:false()")
        door.db.err_traverse = reply

    for where, tag, typeclass, key, aliases, desc in PEOPLE:
        ensure(rooms[where], tag, typeclass, key, aliases, desc)

    # The way into the back room. It used to be a door that never opened.
    door = ensure(rooms["dj_area"], "blocked_dj_area", EXIT, "back room",
                  ["backstage"], None, destination=rooms["back_room"])
    door.destination = rooms["back_room"]
    door.locks.add("traverse:vip()")
    door.db.err_traverse = "The bouncer steps in front of you and shakes his head."

    for tag, typeclass, key, aliases, arrival, desc in DANCERS:
        found = list(search_tag(tag, category="world_id"))
        npc = found[0] if found else create_object(
            typeclass, key=key, tags=[(tag, "world_id"), ("dancer", "pool")])
        npc.key = key
        npc.aliases.add(aliases)
        npc.db.desc = desc
        npc.db.arrival = arrival
        npc.location = None  # nobody is on the floor after a restart

    dj = list(search_tag("dj", category="world_id"))[0]
    if not dj.scripts.has("setlist"):
        dj.scripts.add("typeclasses.venue.Setlist")
