"""
This view is a port of the views.py file (using Piston) to DRF.
It is a work in progress that is supposed to replace the views.py completely.
"""
import urllib
from datetime import date, timedelta

from django.conf import settings
from django.utils import encoding

from caching.base import cached_with
from rest_framework.response import Response
from rest_framework.views import APIView
from tower import ugettext_lazy

import amo
from addons.models import Addon
from amo.decorators import allow_cross_site_request
from amo.models import manual_order
import api
from search.views import name_query

from .renderers import JSONRenderer, XMLTemplateRenderer
from .utils import addon_to_dict, extract_filters
from .views import addon_filter


ERROR = 'error'
OUT_OF_DATE = ugettext_lazy(
    u'The API version, {0:.1f}, you are using is not valid.  '
    u'Please upgrade to the current version {1:.1f} API.')

# Hard limit of 30.  The buffer is to try for locale-specific add-ons.
MAX_LIMIT, BUFFER = 30, 10

# "New" is arbitrarily defined as 10 days old.
NEW_DAYS = 10


class AddonDetailView(APIView):

    renderer_classes = (XMLTemplateRenderer, JSONRenderer)

    @allow_cross_site_request
    def get(self, request, addon_id, api_version, format=None):
        # `settings.URL_FORMAT_OVERRIDE` referers to
        # https://github.com/tomchristie/django-rest-framework/blob/master/rest_framework/negotiation.py#L39
        self.format = format or request.QUERY_PARAMS.get(
            getattr(settings, 'URL_FORMAT_OVERRIDE'), 'xml')
        version = float(api_version)
        # Check valid version.
        if version < api.MIN_VERSION or version > api.MAX_VERSION:
            msg = OUT_OF_DATE.format(version, api.CURRENT_VERSION)
            return Response({'msg': msg}, template_name='api/message.xml',
                            status=403)
        # Retrieve addon.
        try:
            addon = (Addon.objects.id_or_slug(addon_id)
                                  .exclude(type=amo.ADDON_WEBAPP).get())
        except Addon.DoesNotExist:
            return Response({'msg': 'Add-on not found!'},
                            template_name='api/message.xml', status=404)
        if addon.is_disabled:
            return Response({'error_level': ERROR, 'msg': 'Add-on disabled.'},
                            template_name='api/message.xml', status=404)
        # Context.
        if self.format == 'json':
            context = addon_to_dict(addon)
        else:
            context = {
                'api_version': version,
                'addon': addon,
                'amo': amo,
                'version': version
            }
        # `template_name` is only used here for XML format. Refactor this if
        # needed some other way.
        return Response(context, template_name='api/addon_detail.xml')


class LanguageView(APIView):

    renderer_classes = (XMLTemplateRenderer,)

    def get(self, request, api_version):
        api_version = float(api_version)
        addons = Addon.objects.filter(status=amo.STATUS_PUBLIC,
                                      type=amo.ADDON_LPAPP,
                                      appsupport__app=self.request.APP.id,
                                      disabled_by_user=False).order_by('pk')
        return Response({'addons': addons, 'show_localepicker': True,
                         'api_version': api_version},
                        template_name='api/list.xml')


class SearchView(APIView):

    renderer_classes = (XMLTemplateRenderer,)

    def get(self, request, api_version, query, addon_type='ALL', limit=10,
            platform='ALL', version=None, compat_mode='strict'):
        """
        Query the search backend and serve up the XML.
        """
        api_version = float(api_version)
        limit = min(MAX_LIMIT, int(limit))
        app_id = self.request.APP.id

        filters = {
            'app': app_id,
            'status': amo.STATUS_PUBLIC,
            'is_disabled': False,
            'has_version': True,
        }

        # Opts may get overridden by query string filters.
        opts = {
            'addon_type': addon_type,
            'platform': platform,
            'version': version,
        }

        if api_version < 1.5:
            # By default we show public addons only for api_version < 1.5.
            filters['status__in'] = [amo.STATUS_PUBLIC]

            # Fix doubly encoded query strings.
            try:
                query = urllib.unquote(query.encode('ascii'))
            except UnicodeEncodeError:
                # This fails if the string is already UTF-8.
                pass

        query, qs_filters = extract_filters(query, filters['app'], opts)

        qs = Addon.search().query(or_=name_query(query))
        filters.update(qs_filters)
        if 'type' not in filters:
            # Filter by ALL types, which is really all types except for apps.
            filters['type__in'] = list(amo.ADDON_SEARCH_TYPES)
        qs = qs.filter(**filters)

        if qs_filters.get('platform__in', []):
            # More than one platform, pluck it out.
            platforms = qs_filters.get('platform__in')[:]
            platforms.remove(1)  # ALL is already queried in compat SQL.
            if platforms:
                platform = amo.PLATFORMS[platforms[0]].api_name

        total = qs.count()

        results = []
        for addon in qs:
            compat_version = addon.compatible_version(app_id, version,
                                                      platform, compat_mode)
            if compat_version:
                addon.compat_version = compat_version
                results.append(addon)
                if len(results) == limit:
                    break
            else:
                # We're excluding this addon because there are no
                # compatible versions. Decrement the total.
                total -= 1

        return Response({
            'api_version': api_version,
            'results': results,
            'total': total,
            # For caching
            'version': version,
            'compat_mode': compat_mode,
        }, template_name='api/search.xml')


class ListView(APIView):

    renderer_classes = (XMLTemplateRenderer, JSONRenderer)

    def get(self, request, api_version, list_type='recommended',
            addon_type='ALL', limit=10, platform='ALL', version=None,
            compat_mode='strict', format=None):
        """
        Find a list of new or featured add-ons.  Filtering is done in Python
        for cache-friendliness and to avoid heavy queries.
        """
        # `settings.URL_FORMAT_OVERRIDE` referers to
        # https://github.com/tomchristie/django-rest-framework/blob/master/rest_framework/negotiation.py#L39
        self.format = format or request.QUERY_PARAMS.get(
            getattr(settings, 'URL_FORMAT_OVERRIDE'), 'xml')
        api_version = float(api_version)

        limit = min(MAX_LIMIT, int(limit))
        APP, platform = self.request.APP, platform.lower()
        qs = Addon.objects.listed(APP).exclude(type=amo.ADDON_WEBAPP)
        shuffle = True

        if list_type in ('by_adu', 'featured'):
            qs = qs.exclude(type=amo.ADDON_PERSONA)

        if list_type == 'newest':
            new = date.today() - timedelta(days=NEW_DAYS)
            addons = (qs.filter(created__gte=new)
                      .order_by('-created'))[:limit + BUFFER]
        elif list_type == 'by_adu':
            addons = qs.order_by('-average_daily_users')[:limit + BUFFER]
            shuffle = False  # By_adu is an ordered list.
        elif list_type == 'hotness':
            # Filter to type=1 so we hit visible_idx. Only extensions have a
            # hotness index right now so this is not incorrect.
            addons = (qs.filter(type=amo.ADDON_EXTENSION)
                      .order_by('-hotness'))[:limit + BUFFER]
            shuffle = False
        else:
            ids = Addon.featured_random(APP, self.request.LANG)
            addons = manual_order(qs, ids[:limit + BUFFER], 'addons.id')
            shuffle = False

        args = (addon_type, limit, APP, platform, version, compat_mode,
                shuffle)
        context = {
            'api_version': api_version,
            'amo': amo,
            'addons': addon_filter(addons, *args),
            'request': request,
        }
        # We need to render the response in order to pickle it later
        # during the caching process.
        if self.format == 'xml':
            resp = Response(context, template_name='api/list.xml')
        else:
            resp = Response([addon_to_dict(a) for a in addons])
        resp.accepted_renderer = request.accepted_renderer
        resp.accepted_media_type = resp.accepted_renderer.media_type
        resp.renderer_context = context
        f = lambda: resp.render()
        return cached_with(addons, f, map(encoding.smart_str, args))
