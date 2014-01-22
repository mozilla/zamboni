from threading import local

from mkt.constants.regions import *
from mkt.regions.utils import parse_region


_local = local()


def get_region():
    return parse_region(getattr(_local, 'region', '')) or RESTOFWORLD


def set_region(slug):
    """
    Sets the slug of the region for the current request lifecycle.
    """
    _local.region = slug
