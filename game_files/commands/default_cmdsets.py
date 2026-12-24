"""Which commands are available to players. Evennia's defaults plus ours."""

from evennia import default_cmds

from commands.interact import CmdInteract


class CharacterCmdSet(default_cmds.CharacterCmdSet):
    key = "DefaultCharacter"

    def at_cmdset_creation(self):
        super().at_cmdset_creation()
        self.add(CmdInteract())


class AccountCmdSet(default_cmds.AccountCmdSet):
    key = "DefaultAccount"


class UnloggedinCmdSet(default_cmds.UnloggedinCmdSet):
    key = "DefaultUnloggedin"


class SessionCmdSet(default_cmds.SessionCmdSet):
    key = "DefaultSession"
