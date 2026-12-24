"""Non-player characters."""

from typeclasses.objects import Object


class NPC(Object):
    """Base for every NPC. Listed under "Characters" and can't be picked up."""

    _content_types = ("character",)

    def at_object_creation(self):
        super().at_object_creation()
        self.locks.add("get:false()")

    def at_interact(self, player, verb):
        player.msg("There is no response.")


class HoodedFigure(NPC):
    """Reacts the same way to everything: looks up, points upstairs, smiles."""

    def at_interact(self, player, verb):
        player.msg(
            "The figure in the hoodie looks up at you, points to the floor above, and smiles."
        )
        if self.location:
            self.location.msg_contents(
                "The figure in the hoodie looks up at {player}, "
                "points to the floor above, and smiles.",
                exclude=[player],
                mapping={"player": player},
            )
