"""Which commands are available to players. Evennia's defaults plus ours."""

from evennia import default_cmds

from commands.board import CmdPost, CmdRead, CmdTake, CmdWrite
from commands.club import CmdDance, CmdDrink, CmdGo, CmdMenu, CmdOrder, CmdRequest
from commands.interact import CmdInteract
from commands.style import CmdWear
from commands.tattoo import CmdTattoo, CmdWash


class CharacterCmdSet(default_cmds.CharacterCmdSet):
    key = "DefaultCharacter"

    def at_cmdset_creation(self):
        super().at_cmdset_creation()
        for command in (
            CmdInteract, CmdWrite, CmdPost, CmdRead, CmdTake,
            CmdGo, CmdDance, CmdMenu, CmdOrder, CmdDrink, CmdRequest,
            CmdWear, CmdTattoo, CmdWash,
        ):
            self.add(command())


class AccountCmdSet(default_cmds.AccountCmdSet):
    key = "DefaultAccount"


class UnloggedinCmdSet(default_cmds.UnloggedinCmdSet):
    key = "DefaultUnloggedin"


class SessionCmdSet(default_cmds.SessionCmdSet):
    key = "DefaultSession"
