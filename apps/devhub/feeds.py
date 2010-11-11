from django.contrib.syndication.views import Feed
from django.utils.feedgenerator import Rss201rev2Feed as RSS

from amo.helpers import absolutify, url, strip_html


class ActivityFeedRSS(Feed):

    feed_type = RSS

    def __init__(self, items, all):
        self.items = items[:10]
        self.all = all

    def item_title(self, item):
        return strip_html(item.to_string())

    def link(self):
        """Link for the feed as a whole"""
        return absolutify(url('devhub.feed_all'))

    def item_link(self):
        return self.link()
