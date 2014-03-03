from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied

from mkt.api.fields import SlugOrPrimaryKeyRelatedField, SplitField
from mkt.inapp.models import InAppProduct


# {
#   "app": "my-app",
#   "price_currencies": {
#     "us": {
#       "": "",
#     }
# }

class InAppProductSerializer(serializers.ModelSerializer):
    app = serializers.SlugRelatedField(slug_field='app_slug', read_only=True,
                                       source='webapp')
    # app = SplitField(
    #     SlugOrPrimaryKeyRelatedField(slug_field='app_slug',
    #                                  queryset=Webapp.objects.all(),
    #                                  source='webapp'),
    #     serializers.SlugRelatedField(slug_field='app_slug', read_only=True,
    #                                  source='webapp'))
    # price = models.ForeignKey('market.Price')
    # name = serializers.CharField()
    # logo_url = serializers.CharField(max_length=1024)

    class Meta:
        model = InAppProduct
        fields = ['app', 'price', 'name', 'logo_url']
