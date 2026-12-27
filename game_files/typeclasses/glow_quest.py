"""
The glow stick side quest.

A player's progress is in db.glow_quest:
    None        not started
    "asked"     the guy in gold-rimmed sunglasses has asked for something
    "borrowed"  has the glow sticks from the figure in the hoodie
    "sold"      has been paid, and owes the figure $5
    "done"      has paid up and been given the VIP pass
"""

from evennia import create_object
from evennia.utils import delay

from typeclasses.objects import Object

STICKS = "pair of Ultra-Brite Glow Sticks"
STICKS_ALIASES = [
    "glow sticks", "glowsticks", "sticks", "ultra-brite glow sticks",
    "ultra-bright glow sticks", "ultra-brite", "ultra-bright",
]


class QuestItem(Object):
    """
    Stays with its player, so the quest can't get stuck or be skipped. It can
    only be given to the NPC whose world_id is db.wanted_by.
    """

    def at_pre_drop(self, dropper, **kwargs):
        dropper.msg("You'd better hang on to that.")
        return False

    def at_pre_give(self, giver, getter, **kwargs):
        wanted_by = self.db.wanted_by
        if wanted_by and getter.tags.has(wanted_by, category="world_id"):
            return True
        giver.msg("You'd better hang on to that.")
        return False

    def at_post_move(self, source_location, move_type="move", **kwargs):
        super().at_post_move(source_location, move_type=move_type, **kwargs)
        # A leaving guest's things are sent "home". Don't leave them there.
        if move_type == "teleport":
            self.delete()


class GlowSticks(QuestItem):
    pass


class Cash(QuestItem):
    pass


class VipPass(QuestItem):
    pass


def held(player, typeclass):
    """The first thing of this kind the player is carrying, or None."""
    return next((obj for obj in player.contents if isinstance(obj, typeclass)), None)


def wearing_pass(player):
    return any(isinstance(obj, VipPass) and obj.db.worn for obj in player.contents)


def give_item(player, typeclass, key, aliases, desc, wanted_by=None):
    return create_object(
        typeclass,
        key=key,
        location=player,
        aliases=aliases,
        attributes=[("desc", desc), ("wanted_by", wanted_by)],
    )


def take_sticks(player):
    """The figure in the hoodie hands over one pair, on credit."""
    if held(player, GlowSticks):
        player.msg("The figure shakes their head. One pair at a time.")
        return
    give_item(
        player, GlowSticks, STICKS, STICKS_ALIASES,
        "A pair of Ultra-Brite Glow Sticks, almost too bright to look at.",
        wanted_by="glow_guy",
    )
    player.db.glow_quest = "borrowed"
    player.msg("The figure slips you a pair of Ultra-Brite Glow Sticks. You owe them $5.")


def figure_talks(player):
    """The figure's part of the quest. False if they have nothing to say."""
    state = player.db.glow_quest
    if state == "asked":
        player.msg(
            "The figure in the hoodie looks up. \"Need to brighten up someone's "
            "night? I can sell you a pair of Ultra-Brite Glow Sticks for $5. No "
            "need to pay me now. Sell them and bring me back the cash.\"\n"
            "Type |wtake glow sticks|n."
        )
    elif state == "borrowed":
        player.msg("The figure in the hoodie says, \"Go sell those. Then we're square.\"")
    elif state == "sold":
        player.msg(
            "The figure in the hoodie holds out a hand for the $5.\n"
            "Type |wgive $5 to figure|n."
        )
    else:
        return False
    return True


def sell_sticks(buyer_name, player, sticks):
    sticks.delete()
    player.db.glow_quest = "sold"
    give_item(
        player, Cash, "ten dollar bill", ["cash", "money", "bill", "$10", "$5"],
        "Ten dollars. Five of it is owed to the figure in the hoodie.",
        wanted_by="hooded_figure",
    )
    player.msg(
        f"{buyer_name} says, \"OMG, these are fantastic! I'll give you $10 for "
        "these.\" You pocket the cash."
    )


def pay_figure(player, cash):
    cash.delete()
    player.db.glow_quest = "done"
    give_item(
        player, Cash, "five dollar bill", ["cash", "money", "bill", "$5"],
        "Five dollars, your cut of the deal.",
    )
    give_item(
        player, VipPass, "VIP pass", ["pass", "vip"],
        "A laminated VIP pass on a black lanyard. Type |wwear vip pass|n to put it on.",
    )
    player.msg(
        "The figure in the hoodie takes $5 and hands you your change. \"Thanks, "
        "man. For helping me out, take this VIP pass.\""
    )


def later(function, *args):
    """Run once "give" has finished, so its messages come first."""
    delay(0, function, *args)
