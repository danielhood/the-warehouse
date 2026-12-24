"""Shared by the world files."""

from evennia import create_object, search_tag


def ensure(location, tag, typeclass, key, aliases, desc, destination=None):
    """
    Find the tagged object, or create it, then apply the text in the world file.
    Rooms have no location; exits also have a destination.
    """
    found = list(search_tag(tag, category="world_id"))
    if found:
        obj = found[0]
    else:
        extra = {}
        if location:
            extra["location"] = location
            if destination:
                extra["destination"] = destination
            else:
                extra["home"] = location
        obj = create_object(typeclass, key=key, tags=[(tag, "world_id")], **extra)
    obj.key = key
    obj.aliases.add(aliases)
    obj.db.desc = desc
    return obj
