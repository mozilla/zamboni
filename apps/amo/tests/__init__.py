
import os

from django.conf import settings
from nose.plugins import Plugin


# TODO(Kumar): liberate.  This should move to test-utils or django-nose.
class DjangoUnderTest(Plugin):
    __test__ = False # not a test itself

    def begin(self):
        settings.UNDER_TEST = True

    def options(self, parser, env=os.environ):
        super(DjangoUnderTest, self).options(parser, env=env)

    def configure(self, options, conf):
        super(DjangoUnderTest, self).configure(options, conf)
        # No command line switch necessary.
        self.enabled = True
