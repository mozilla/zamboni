import os

from settings import *


def safedir(p):
    """A path that might be ignored by git but one that should always exist"""
    p = path(p)
    try:
        os.makedirs(p)
    except os.error, exc:
        # all dirs already exist (probably)
        pass
    return p


# See settings.py for documentation:
NETAPP_STORAGE = safedir('tmp/test/netapp')
ADDONS_PATH = safedir(NETAPP_STORAGE + '/addons')
GUARDED_ADDONS_PATH = safedir(NETAPP_STORAGE + '/guarded-addons')
UPLOADS_PATH = safedir(NETAPP_STORAGE + '/uploads')
MIRROR_STAGE_PATH = safedir(NETAPP_STORAGE + '/public-staging')
