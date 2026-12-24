"""
One command for doing things to people and objects.

Anything in the world can react: give its typeclass an
at_interact(player, verb) method. The verb is the word the player typed, so an
object can answer "poke" and "talk" differently.
"""

from evennia import Command

FILLER = ("to", "with", "at", "the", "a")


class CmdInteract(Command):
    """
    interact with someone or something nearby

    Usage:
      talk <target>
      poke <target>

    Also works with: interact, greet, tap, nudge, wave, touch, approach.
    If there is only one thing to interact with, you can leave out the target.
    """

    key = "interact"
    aliases = ["talk", "greet", "poke", "tap", "nudge", "wave", "touch", "approach"]
    locks = "cmd:all()"
    help_category = "General"

    def func(self):
        player = self.caller
        verb = self.cmdstring.lower()

        words = self.args.split()
        while words and words[0].lower() in FILLER:
            words.pop(0)

        if words:
            target = player.search(" ".join(words))
            if not target:
                return  # search() has already told the player why
        else:
            nearby = [
                obj
                for obj in (player.location.contents if player.location else [])
                if hasattr(obj, "at_interact")
            ]
            if len(nearby) != 1:
                player.msg(f"Who or what do you want to {verb}?")
                return
            target = nearby[0]

        if hasattr(target, "at_interact"):
            target.at_interact(player, verb)
        elif getattr(target, "has_account", False):
            player.msg("That's another player. Use |wsay|n to talk to the room.")
        else:
            player.msg("Nothing happens.")
