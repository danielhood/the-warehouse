"""Background messages that make a room feel alive."""

import random

from typeclasses.scripts import Script


class RoomAmbience(Script):
    """Every so often, shows one of the room's ambience lines to its players."""

    def at_script_creation(self):
        self.key = "ambience"
        self.interval = 90
        self.start_delay = True
        self.persistent = True

    def at_repeat(self, **kwargs):
        room = self.obj
        lines = room.db.ambience if room else None
        if lines and any(obj.has_account for obj in room.contents):
            room.msg_contents(random.choice(list(lines)))
