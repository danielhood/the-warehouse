"""Extra functions that can be used in lock strings."""

from typeclasses.glow_quest import wearing_pass


def vip(accessing_obj, accessed_obj, *args, **kwargs):
    """vip(): passes for someone wearing a VIP pass."""
    return wearing_pass(accessing_obj)
