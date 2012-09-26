import mock
from nose.tools import eq_

from powerhose.exc import TimeoutError

import amo.tests

from lib.geoip import GeoIP


class NOOP_Settings:

    GEOIP_DEFAULT_VAL = 'worldwide'


class GeoIPTest(amo.tests.TestCase):

    def setUp(self):
        # Use GEOIP_NOOP to always return the default value.
        # This *should* be properly tested against a call to a GeoIP server.
        self.geoip = GeoIP(NOOP_Settings)

    @mock.patch('powerhose.client.Client')
    def test_lookup(self, mock_socket):
        send_value = 'mozilla.com'
        mock_socket.return_value.execute.return_value = \
            '{"success":{"country_code":"us"}}'
        # 5 = prefixed "GET " and new line
        result = self.geoip.lookup(send_value)
        eq_(result, 'us')

    @mock.patch('powerhose.client.Client')
    def test_timeout(self, mock_socket):
        mock_socket.return_value.execute.side_effect = TimeoutError
        result = self.geoip.lookup('mozilla.com')
        eq_(result, 'worldwide')
