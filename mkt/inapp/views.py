from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import AllowAny, IsAuthenticated

from mkt.api.authorization import ByHttpMethod
from mkt.api.base import CORSMixin, MarketplaceView
from mkt.inapp.models import InAppProduct
from mkt.inapp.serializers import InAppProductSerializer

class InAppProductViewSet(CORSMixin, MarketplaceView, ModelViewSet):
    queryset = InAppProduct.objects.all()
    serializer_class = InAppProductSerializer
    cors_allowed_methods = ('get',)
    permission_classes = [ByHttpMethod({
        'options': AllowAny,  # Needed for CORS.
        'get': AllowAny,
    })]
