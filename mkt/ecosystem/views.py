from django import http
from django.core.exceptions import ObjectDoesNotExist

import jingo

from models import tutorials, MdnCache
from tasks import refresh_mdn_cache
import commonware.log

log = commonware.log.getLogger('z.ecosystem')


def landing(request):
    return jingo.render(request, 'ecosystem/landing.html')


def tutorial(request, page):

    if not page:
        page = 'apps'

    try:
        data = MdnCache.objects.get(name=page)
    except ObjectDoesNotExist:
        raise http.Http404()

    ctx = { 'tutorials': tutorials, 
        'page': page, 
        'content': data.content, 
        'toc': data.toc 
        }

    return jingo.render(request, 'ecosystem/tutorial.html', ctx)
