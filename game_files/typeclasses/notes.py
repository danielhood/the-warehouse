"""Notes and pictures that players make, and the cork board that holds them."""

from typeclasses.objects import Object

MAX_LENGTH = 200
MAX_HELD = 5


def safe(text):
    """Stop player text from being read as Evennia colour or link codes."""
    return text.replace("|", "||")


class Note(Object):
    """
    A sheet from the pad. db.kind is "note" or "picture", db.text is what the
    player typed. Its home is where it ends up if a guest leaves holding it:
    the room until it has been pinned up, the board afterwards.
    """

    def contents_text(self):
        if self.db.kind == "picture":
            return f"A drawing on a sheet of paper: {safe(self.db.text)}"
        return f'A handwritten note: "{safe(self.db.text)}"'

    def get_display_desc(self, looker, **kwargs):
        return self.contents_text()


class Fixture(Object):
    """Part of the room: can be looked at but not picked up."""

    def at_object_creation(self):
        super().at_object_creation()
        self.locks.add("get:false()")
        self.db.get_err_msg = "Leave that where it is, so others can use it."


class CorkBoard(Fixture):
    def notes(self):
        return [obj for obj in self.contents if isinstance(obj, Note)]

    def get_display_desc(self, looker, **kwargs):
        count = len(self.notes())
        if not count:
            state = "Nothing is pinned to it."
        else:
            state = f"There {'is 1 sheet' if count == 1 else f'are {count} sheets'} pinned to it."
            state += " Type |wread board|n to read one, or |wtake note|n to take one."
        return f"{self.db.desc} {state}"

    def get_display_things(self, looker, **kwargs):
        return ""  # pinned notes are found by reading, not listed
