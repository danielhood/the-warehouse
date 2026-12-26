"""
The tattoo artist's questions, and washing body art off.

The questions are an Evennia menu: type, then body location, then the image.
While it is open, what the player types answers the menu. "q" leaves it.
"""

import random

from evennia import Command, search_tag
from evennia.utils.evmenu import EvMenu, EvMenuGotoAbortMessage

from typeclasses.body_art import (
    COVER_UP_CHANCE, KINDS, PERMANENT, art_line, body_art,
)
from typeclasses.notes import safe

MAX_WHERE = 40
MAX_IMAGE = 200


def typed(raw_string, limit):
    """What the player typed, tidied up. Stays on the question if unusable."""
    text = " ".join(raw_string.split())
    if not text:
        raise EvMenuGotoAbortMessage("The artist waits. (|wq|n to leave.)")
    if len(text) > limit:
        raise EvMenuGotoAbortMessage(f"Keep it to {limit} characters.")
    return text


def node_kind(caller):
    options = [
        {"desc": name.capitalize(), "goto": ("node_where", {"kind": kind})}
        for kind, (name, _) in KINDS.items()
    ]
    if any(art["kind"] == PERMANENT for art in body_art(caller)):
        options.append({"desc": "Cover up a permanent tattoo", "goto": "node_cover"})
    text = "\"What'll it be?\" Type a number, or |wq|n to leave."
    return text, options


# A menu function is only given its details if it takes **kwargs.

def node_where(caller, raw_string, **kwargs):
    kind = kwargs["kind"]

    def answer(caller, raw_string):
        return "node_image", {"kind": kind, "where": typed(raw_string, MAX_WHERE)}

    text = (
        f"\"{KINDS[kind][0].capitalize()}, nice. Where do you want it?\"\n"
        "Type a body location, such as |wleft shoulder|n."
    )
    return text, {"key": "_default", "goto": answer}


def node_cover(caller):
    options = [
        {"desc": art_line(art), "goto": ("node_image", {
            "kind": PERMANENT, "where": art["where"], "cover": index})}
        for index, art in enumerate(body_art(caller))
        if art["kind"] == PERMANENT
    ]
    text = (
        "\"Cover-ups are tricky. No promises.\"\n"
        "Which one? Type a number, or |wq|n to leave."
    )
    return text, options


def node_image(caller, raw_string, **kwargs):
    kind, where, cover = kwargs["kind"], kwargs["where"], kwargs.get("cover")

    def answer(caller, raw_string):
        chosen = {
            "kind": kind, "where": where, "cover": cover,
            "image": typed(raw_string, MAX_IMAGE),
        }
        if kind == PERMANENT:
            return "node_confirm", chosen
        return "node_done", chosen

    text = (
        f"\"And what should it look like, on your {safe(where)}?\"\n"
        "Describe the image."
    )
    return text, {"key": "_default", "goto": answer}


def node_confirm(caller, raw_string, **chosen):
    if chosen["cover"] is None:
        warning = "A permanent tattoo can never be removed."
    else:
        warning = (
            f"A cover-up only works {COVER_UP_CHANCE:.0%} of the time. If it "
            "fails, you are left with an unrecognizable tattoo."
        )
    text = (
        f"\"{safe(chosen['image'])}, on your {safe(chosen['where'])}.\"\n"
        f"|r{warning}|n Go ahead?"
    )
    return text, (
        {"key": ("yes", "y"), "desc": "Do it", "goto": ("node_done", chosen)},
        {"key": ("no", "n"), "desc": "Not today", "goto": "node_cancel"},
    )


def node_cancel(caller):
    return "\"No rush. It's a big decision.\"", None


def node_done(caller, raw_string, **kwargs):
    kind, where, image = kwargs["kind"], kwargs["where"], kwargs["image"]
    cover = kwargs["cover"]
    arts = body_art(caller)
    new = {"kind": kind, "where": where, "image": image}

    if cover is None:
        arts.append(new)
        text = f"The artist gets to work. You now have:\n{art_line(new)}"
    else:
        if random.random() >= COVER_UP_CHANCE:
            new["image"] = None
            text = "The artist winces. The cover-up didn't take. You now have:\n"
        else:
            text = "The artist grins. The cover-up worked. You now have:\n"
        arts[cover] = new
        text += art_line(new)

    caller.db.body_art = arts
    caller.db.last_body_art = kind
    # Never put player-written text in a message to the whole room.
    caller.location.msg_contents(
        "{player} gets some work done at the tattoo table.",
        exclude=[caller],
        mapping={"player": caller},
    )
    return text, None


NODES = {
    node.__name__: node
    for node in (
        node_kind, node_where, node_cover, node_image,
        node_confirm, node_cancel, node_done,
    )
}


class CmdTattoo(Command):
    """
    get a tattoo or paint from the tattoo artist

    Usage:
      tattoo

    The artist asks what kind you want, where, and what it should look like.
    Type q to leave. A permanent tattoo can never be removed.
    """

    key = "tattoo"
    aliases = ["ink", "paint"]
    locks = "cmd:all()"
    help_category = "Style"

    def func(self):
        player = self.caller
        here = any(
            artist.location == player.location
            for artist in search_tag("tattoo_artist", category="world_id")
        )
        if not here:
            player.msg("There's no tattoo artist here.")
            return
        EvMenu(player, NODES, startnode="node_kind", cmd_on_exit=None)


class CmdWash(Command):
    """
    wash off body art that isn't permanent

    Usage:
      wash              (list what can be washed off)
      wash <number>
      wash all
    """

    key = "wash"
    locks = "cmd:all()"
    help_category = "Style"

    def func(self):
        player = self.caller
        arts = body_art(player)
        washable = [art for art in arts if KINDS[art["kind"]][1]]
        choice = self.args.strip().lower()

        if not washable:
            player.msg("You have nothing that will wash off.")
            return
        if choice == "all":
            gone = washable
        elif choice.isdecimal() and 1 <= int(choice) <= len(washable):
            gone = [washable[int(choice) - 1]]
        else:
            listed = "\n".join(
                f"  {number}. {art_line(art)}"
                for number, art in enumerate(washable, 1)
            )
            player.msg(f"{listed}\nType |wwash <number>|n or |wwash all|n.")
            return

        # By identity, so that of two identical ones only the chosen one goes.
        player.db.body_art = [
            art for art in arts if not any(art is other for other in gone)
        ]
        player.msg("You scrub it off.")
