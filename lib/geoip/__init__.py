import json
import logging
from statsd import statsd

from powerhose.client import Client
from powerhose.exc import TimeoutError

from mkt import regions


class GeoIP:
    """ Call to local GeoIP server to resolve an IP to Geo Info block """

    def __init__(self, settings):
        # I attempt to make this fairly fault proof. We don't want to
        # call the service directly, because bad data would cause the
        # C library to segfault and take out the server, so we isolate
        # that data to an external service. We also pack in as many
        # default values as possible to prevent unexpected results.
        self.noop = getattr(settings, 'GEOIP_NOOP', False)
        self.timeout = float(getattr(settings, 'GEOIP_DEFAULT_TIMEOUT', .2))
        self.client = Client(frontend=getattr(settings, 'GEOIP_SOCKET_FRONT',
            'ipc:///tmp/geo_front'), timeout=self.timeout,
            timeout_max_overflow=1, timeout_overflows=1)
        self.default_val = getattr(settings, 'GEOIP_DEFAULT_VAL',
                regions.US.slug).lower()
        # Changing this value is ONLY useful for testing.

    def lookup(self, address):
        """ Resolve an IP address to a block of geo information.

        If a given address is unresolvable, return the default
        as defined by the settings, or "worldwide".
        """
        if self.noop:
            return self.default_val
        with statsd.timer('z.geoip'):
            try:
                # Remember, we're using a timeout, so don't call makefile()!
                send = 'GET %s\n' % address
                rcv = self.client.execute(send)
                reply = json.loads(rcv)
                if 'error' in reply:
                    return self.default_val
                else:
                    return reply['success']['country_code'].lower()
            except TimeoutError:
                logging.warn('GeoIP server timeout. '
                             'Returning default')
                return self.default_val
            except IOError, e:
                logging.error('GeoIP server down or missing')
                return self.default_val
            except Exception, e:
                logging.error('Unknown exception: %s', str(e))
                return self.default_val
