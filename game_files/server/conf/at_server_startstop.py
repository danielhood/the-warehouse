"""Hooks Evennia calls when the server starts and stops."""

from evennia.utils import logger


def at_server_init():
    pass


def at_server_start():
    """Runs on every start and reload, so edits to the world files show up."""
    try:
        from world import basement, upstairs

        basement.build()
        upstairs.build()
    except Exception:
        logger.log_trace("Could not build the world")


def at_server_stop():
    pass


def at_server_reload_start():
    pass


def at_server_reload_stop():
    pass


def at_server_cold_start():
    pass


def at_server_cold_stop():
    pass
