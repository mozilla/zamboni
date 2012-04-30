from datetime import date

from nose.tools import eq_

import amo.tests
from mkt.ecosystem.tasks import _update_mdn_items, _fetch_mdn_page
from mkt.ecosystem.models import MdnCache

test_items = [
        { 
            'title': 'Test Mdn Page', 
            'name': 'test', 
            'mdn': 'https://developer.mozilla.org/en/HTML/HTML5' 
        }
    ]


class TestMdnCacheUpdate(amo.tests.TestCase):

    def setUp(self):
        pass


    def test_get_page_content(self):
        content = _fetch_mdn_page(test_items[0])
        eq_(2, len(content))


    def test_refresh_mdn_cache(self):
        eq_(0, MdnCache.objects.count())
        _update_mdn_items(test_items)
        eq_('test', MdnCache.objects.get(name=test_items[0]['name']).name)


    def test_refresh_mdn_cache_with_old_data(self):
        MdnCache.objects.create(name='old', modified=date.today())
        eq_(1, MdnCache.objects.count())
        _update_mdn_items(test_items)
        eq_('test', MdnCache.objects.get(name=test_items[0]['name']).name)
        eq_(1, MdnCache.objects.count())
