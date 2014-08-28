import mock
from nose.tools import eq_

import amo.tests
from mkt.files.models import FileUpload
from mkt.files.cron import cleanup_file_uploads


class TestCleanupFileUpload(amo.tests.TestCase):

    @mock.patch('mkt.files.cron.storage')
    def test_old_and_new(self, storage_mock):
        fu_new = FileUpload.objects.create(path='/tmp/bar', name='bar')
        fu_new.created = self.days_ago(5)
        fu_old = FileUpload.objects.create(path='/tmp/foo', name='foo')
        fu_old.update(created=self.days_ago(91))

        cleanup_file_uploads()

        eq_(FileUpload.objects.count(), 1)
        assert storage_mock.delete.called
        eq_(storage_mock.delete.call_args[0][0], fu_old.path)

    @mock.patch('mkt.files.cron.storage')
    def test_old_no_path(self, storage_mock):
        fu_old = FileUpload.objects.create(path='', name='foo')
        fu_old.update(created=self.days_ago(91))

        cleanup_file_uploads()

        eq_(FileUpload.objects.count(), 0)
        assert not storage_mock.delete.called
