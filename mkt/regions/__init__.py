from threading import local

from mkt.constants.regions import *
from mkt.regions.utils import parse_region


_local = local()


def get_region_object():
    return parse_region(getattr(_local, 'region', '')) or RESTOFWORLD


def get_region():
    return get_region_object().slug


def get_region_id():
    return get_region_object().id


def set_region(slug):
    """
    Sets the slug of the region for the current request lifecycle.
    """
    _local.region = slug
