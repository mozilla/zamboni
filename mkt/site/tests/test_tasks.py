from nose.tools import eq_

from mkt.site.fixtures import fixture
from mkt.site.tasks import set_modified_on_object, update_from_data
from mkt.site.tests import TestCase
from mkt.webapps.models import Webapp


class TestTasks(TestCase):
    fixtures = fixture('webapp_337141')

    def setUp(self):
        super(TestTasks, self).setUp()
        self.app = Webapp.objects.get(pk=337141)

    def test_update_from_data(self):
        update_from_data({'icon_hash': 'abc'}, self.app._meta.app_label,
                         self.app._meta.model_name, self.app.pk)
        eq_(self.app.reload().icon_hash, 'abc')

    def test_update_from_data_multiple(self):
        data = {'icon_hash': 'abc',
                'promo_img_hash': 'def'}
        update_from_data(data, self.app._meta.app_label,
                         self.app._meta.model_name, self.app.pk)
        self.app.reload()
        eq_(self.app.icon_hash, 'abc')
        eq_(self.app.promo_img_hash, 'def')

    def test_set_modified_on_object(self):
        set_modified_on_object(self.app._meta.app_label,
                               self.app._meta.model_name, self.app.pk)
        self.assertCloseToNow(self.app.reload().modified)
