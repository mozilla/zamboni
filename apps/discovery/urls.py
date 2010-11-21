from django.conf.urls.defaults import patterns, url, include
from django.shortcuts import redirect

from . import views


# These will all start with /addon/<addon_id>/
detail_patterns = patterns('',
    url('^$', lambda r, addon_id: redirect('discovery.detail', addon_id,
                                           permanent=True)),
    url('^detail$', views.detail, name='discovery.detail'),
    url('^eula$', views.eula, name='discovery.eula'),
)


urlpatterns = patterns('',
    url('^addon/(?P<addon_id>\d+)/', include(detail_patterns)),
    url('^recs$', views.recommendations, name='discovery.recs'),
    url('^(?P<version>[^/]+)/(?P<platform>[^/]+)$', views.pane,
        name='discovery.pane'),
    url('^modules$', views.module_admin, name='discovery.module_admin'),
)
