from django.conf import settings
from django.conf.urls import include, patterns, url
from tastypie.api import Api
from mkt.account.api import AccountResource
from mkt.search.api import SearchResource
from mkt.api.authentication import persona_login 
from mkt.api.resources import (AppResource, CategoryResource, PreviewResource,
                               RatingResource, StatusResource,
                               ValidationResource)

api = Api(api_name='apps')
api.register(ValidationResource())
api.register(AppResource())
api.register(CategoryResource())
api.register(SearchResource())
api.register(PreviewResource())
api.register(StatusResource())
api.register(RatingResource())
api.register(AccountResource())


def hoempaeg(request):
    from django import http
    r = http.HttpResponse('\n{"featured": {}, "categories": '
                          '{"Shiny": "shiny", "Jangly": "jangly"}}\n',
                          content_type='application/json')
    r['Access-Control-Allow-Origin'] = settings.SITE_URL
    r['Access-Control-Allow-Methods'] = 'GET'
    r['Access-Control-Allow-Credentials'] = 'true'
    return r


urlpatterns = patterns('',
    url(r'^', include(api.urls)),
    url(r'^apps/user/login$', persona_login, name='api.persona_login'),
    url(r'^apps/homepage$', hoempaeg, name='api.homepage'),
)
