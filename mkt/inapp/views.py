from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from mkt.api.authorization import ByHttpMethod
from mkt.api.base import CORSMixin, MarketplaceView
from mkt.inapp.models import InAppProduct
from mkt.inapp.serializers import InAppProductSerializer
from mkt.webapps.models import Webapp

class InAppProductViewSet(CORSMixin, MarketplaceView, ModelViewSet):
    queryset = InAppProduct.objects.all()
    serializer_class = InAppProductSerializer
    cors_allowed_methods = ('get',)
    permission_classes = [ByHttpMethod({
        'options': AllowAny,  # Needed for CORS.
        'get': AllowAny,
    })]

    def get_queryset(self):
        qs = super(InAppProductViewSet, self).get_queryset()
        app_slug = self.kwargs[self.pk_url_kwarg]
        return qs.filter(webapp__app_slug=app_slug)
