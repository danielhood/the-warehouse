"""Commands for changing how your character looks."""

from evennia import Command, search_tag

from typeclasses.glow_quest import VipPass, held

MAX_OUTFIT = 200


class CmdWear(Command):
    """
    get something to wear from the clothing vendor

    Usage:
      wear <what you want to wear>
      wear nothing                  (go back to how you arrived)
      wear vip pass                 (if you have one)

    What you type is what others see when they look at you. It replaces
    whatever you were wearing before.
    """

    key = "wear"
    locks = "cmd:all()"
    help_category = "Style"

    def func(self):
        player = self.caller
        outfit = " ".join(self.args.split())
        worn_pass = held(player, VipPass)
        if worn_pass and outfit.lower() in ("vip pass", "the vip pass", "pass", "vip"):
            worn_pass.db.worn = True
            player.msg("You hang the VIP pass around your neck.")
            return

        here = any(
            vendor.location == player.location
            for vendor in search_tag("clothing_vendor", category="world_id")
        )

        if not here:
            player.msg("There's no one here to get clothes from.")
            return
        if not outfit:
            player.msg("Wear what? For example: |wwear a silver jacket and goggles|n")
            return
        if len(outfit) > MAX_OUTFIT:
            player.msg(f"\"One piece at a time!\" Keep it to {MAX_OUTFIT} characters.")
            return

        if outfit.lower() == "nothing":
            player.attributes.remove("outfit")
            player.msg("You hand it all back and go with what you came in.")
        else:
            player.db.outfit = outfit
            player.msg(
                "\"Got just the thing.\" The vendor digs through the racks and you "
                "put it on. Type |wlook mirror|n to see how it looks."
            )
        # Never put player-written text in a message to the whole room.
        player.location.msg_contents(
            "{player} changes clothes at the vendor's stall.",
            exclude=[player],
            mapping={"player": player},
        )
