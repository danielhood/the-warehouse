from evennia.settings_default import *

SERVERNAME = "The Warehouse"

# LAN party: walk up, type "connect guest", play.
GUEST_ENABLED = True
GUEST_LIST = [f"Guest{n}" for n in range(1, 41)]

# Relaxed for a trusted LAN. Do not put this server on the internet as it is.
AUTH_PASSWORD_VALIDATORS = []
CREATION_THROTTLE_LIMIT = None
LOGIN_THROTTLE_LIMIT = None

try:
    from server.conf.secret_settings import *
except ImportError:
    print("secret_settings.py file not found or failed to import.")
