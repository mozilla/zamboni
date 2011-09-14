from django.shortcuts import get_object_or_404

import jingo

import addons.views
from addons.models import Addon, FrozenAddon
import amo
from bandwagon.models import Collection
from .models import Webapp


def app_detail(request, app_slug):
    # TODO: check status.
    webapp = get_object_or_404(Webapp, app_slug=app_slug)
    return addons.views.extension_detail(request, webapp)


def home(request):
    base = Webapp.objects.all()
    # This is lame for performance. Kill it with ES.
    frozen = FrozenAddon.objects.values_list('addon', flat=True)

    # TODO(dkettler): include collections once 684641 has landed
    # collections = Collection.objects.filter(listed=True,
    #                                         application=request.APP.id,
    #                                         type=amo.COLLECTION_FEATURED)
    featured = Addon.objects.featured(request.APP, request.LANG,
                                      amo.ADDON_WEBAPP)[:18]
    popular = base.exclude(id__in=frozen).order_by('-total_downloads')[:10]
    hotness = base.exclude(id__in=frozen).order_by('-hotness')[:18]
    return jingo.render(request, 'addons/impala/home.html',
                        {'popular': popular, 'featured': featured,
                         'hotness': hotness, 'personas': {},
                         'src': 'homepage', 'collections': {}})
