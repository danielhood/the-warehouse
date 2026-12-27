"""Non-player characters."""

from typeclasses.glow_quest import Cash, figure_talks, later, pay_figure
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
    """
    Looks up, points upstairs and smiles, unless the player is on the glow
    stick quest.
    """

    def at_object_receive(self, moved_obj, source_location, move_type="move", **kwargs):
        if isinstance(moved_obj, Cash):
            later(pay_figure, source_location, moved_obj)

    def at_interact(self, player, verb):
        if figure_talks(player):
            return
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
