from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied

from mkt.api.fields import SlugOrPrimaryKeyRelatedField, SplitField
from mkt.inapp.models import InAppProduct


class InAppProductSerializer(serializers.ModelSerializer):
    app = serializers.SlugRelatedField(slug_field='app_slug', read_only=True,
                                       source='webapp')
    name = serializers.CharField()

    class Meta:
        model = InAppProduct
        fields = ['app', 'price', 'name', 'logo_url']
