import functools
import hashlib

from django.utils.encoding import smart_str

import commonware.log

from translations.models import Translation

safe_key = lambda x: hashlib.md5(smart_str(x)).hexdigest()

log = commonware.log.getLogger('z.redis')


def add_redis(f):
    """
    Adds redis, if available, to a method call otherwise log's an error and
    returns None.
    """
    @functools.wraps(f)
    def wrapper(cls, *args, **kw):
        try:
            import redisutils
            redis = redisutils.connections['master']
        except AttributeError:
            log.warning('Redis not available for %s' % f)
            return
        return f(cls, redis, *args, **kw)
    return wrapper


class ReverseNameLookup(object):
    prefix = 'amo:addon:name'

    @classmethod
    @add_redis
    def add(cls, redis, name, addon_id, return_pipe=None):
        hash = safe_key(name)
        if return_pipe:
            pipe = return_pipe
        else:
            pipe = redis.pipeline(transaction=True)
        pipe.set('%s:%s' % (cls.prefix, hash), addon_id)
        pipe.sadd('%s:%d' % (cls.prefix, addon_id), hash)
        if return_pipe:
            return pipe
        pipe.execute()

    @classmethod
    @add_redis
    def get(cls, redis, key):
        return redis.get('%s:%s' % (cls.prefix, safe_key(key)))

    @classmethod
    @add_redis
    def update(cls, redis, addon):
        pipe = redis.pipeline(transaction=True)
        cls.delete(addon.id, return_pipe=pipe)
        translations = (Translation.objects.filter(id=addon.name_id)
                        .values('localized_string', flat=True))
        for translation in translations:
            if translation:
                cls.add(translation.localized_string, addon.id,
                        return_pipe=pipe)
        pipe.execute()

    @classmethod
    @add_redis
    def delete(cls, redis, addon_id, return_pipe=None):
        if return_pipe:
            pipe = return_pipe
        else:
            pipe = redis.pipeline(transaction=True)
        hashes = redis.smembers('%s:%d' % (cls.prefix, addon_id))
        for hash in hashes:
            pipe.delete('%s:%s' % (cls.prefix, hash))
        pipe.delete('%s:%d' % (cls.prefix, addon_id))
        if return_pipe:
            return pipe
        pipe.execute()
