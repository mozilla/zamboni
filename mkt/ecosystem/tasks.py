import urllib2
from datetime import datetime

from django.core.exceptions import ObjectDoesNotExist
from django.core.cache import cache

import bleach
import lxml
from lxml import html, etree

from models import tutorials, MdnCache
import commonware.log

log = commonware.log.getLogger('z.ecosystem.cron')


ALLOWED_TAGS = bleach.ALLOWED_TAGS + [
    'div', 'span', 'p', 'br', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
    'pre', 'code',
    'dl', 'dt', 'dd', 'small', 'sup', 'u',
    'img',
    'input',
    'table', 'tbody', 'thead', 'tr', 'th', 'td',
    'section', 'header', 'footer', 'nav', 'article', 'aside', 'figure',
    'dialog', 'hgroup', 'mark', 'time', 'meter', 'command', 'output',
    'progress', 'audio', 'video', 'details', 'datagrid', 'datalist', 'table',
    'address'
]
ALLOWED_ATTRIBUTES = bleach.ALLOWED_ATTRIBUTES
ALLOWED_ATTRIBUTES['div'] = ['class', 'id']
ALLOWED_ATTRIBUTES['p'] = ['class', 'id']
ALLOWED_ATTRIBUTES['pre'] = ['class', 'id']
ALLOWED_ATTRIBUTES['span'] = ['title', ]
ALLOWED_ATTRIBUTES['img'] = ['src', 'id', 'align', 'alt', 'class', 'is',
                             'title', 'style']
ALLOWED_ATTRIBUTES['a'] = ['id', 'class', 'href', 'title', ]
ALLOWED_ATTRIBUTES.update(dict((x, ['name', ]) for x in
                          ('h1', 'h2', 'h3', 'h4', 'h5', 'h6')))
ALLOWED_ATTRIBUTES.update(dict((x, ['id', ]) for x in (
    'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'code', 'dl', 'dt', 'dd',
    'section', 'header', 'footer', 'nav', 'article', 'aside', 'figure',
    'dialog', 'hgroup', 'mark', 'time', 'meter', 'command', 'output',
    'progress', 'audio', 'video', 'details', 'datagrid', 'datalist', 'table',
    'address'
)))


def refresh_mdn_cache():
    _update_mdn_items(tutorials)


def _update_mdn_items(items):

    batch_updated = datetime.now()

    for item in items:

        log.info('Fetching MDN page: %s' % item['mdn'])

        try:            
            content = _fetch_mdn_page(item)        
        except Exception as e:
            log.error('Failed fetching Mdn Item "%s" reason: %s' % (item['name'], e))
            continue
        
        try:
            model = MdnCache.objects.get(name=item['name'])
        except ObjectDoesNotExist:
            model = MdnCache.objects.create(name=item['name'])

        model.title = item['title']
        model.toc = content[0]
        model.content = content[1]
        model.permalink = item['mdn']        
        model.save()

    MdnCache.objects.filter(modified__lt=batch_updated).delete()


def _fetch_mdn_page(item):

    response = urllib2.urlopen(item['mdn'])
    
    data = bleach.clean(response.read(), attributes=ALLOWED_ATTRIBUTES, tags=ALLOWED_TAGS,
            strip_comments=False)
    root = lxml.html.fromstring(data)
    
    toc = root.cssselect('#article-nav div.page-toc ol')[0]
    content = root.cssselect('#pageText')[0]

    toc.set('id', 'mdn-toc')
    content.set('id', 'mdn-content')

    return (etree.tostring(toc, pretty_print=True),
        etree.tostring(content, pretty_print=True)) 

   