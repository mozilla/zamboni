import hashlib

from django import http
from django.shortcuts import get_object_or_404
from django.views.decorators.http import etag

import commonware.log
from rest_framework.views import APIView

from mkt.api.authentication import (RestAnonymousAuthentication,
                                    RestOAuthAuthentication,
                                    RestSharedSecretAuthentication)
from mkt.api.authorization import (AllowAppOwner, AllowReadOnlyIfPublic,
                                   AllowStaffReadOnlyIfReviewed, AnyOf)
from mkt.api.base import CORSMixin
from mkt.constants import MANIFEST_CONTENT_TYPE
from mkt.webapps.models import Webapp


log = commonware.log.getLogger('z.detail')


class ManifestView(CORSMixin, APIView):
    authentication_classes = [RestOAuthAuthentication,
                              RestSharedSecretAuthentication,
                              RestAnonymousAuthentication]
    cors_allowed_methods = ['get']
    permission_classes = [AnyOf(AllowAppOwner, AllowReadOnlyIfPublic,
                                AllowStaffReadOnlyIfReviewed)]

    def get(self, request, uuid):
        app = get_object_or_404(Webapp, guid=uuid)
        if not app.is_packaged:
            raise http.Http404

        self.check_object_permissions(request, app)

        manifest_content = app.get_cached_manifest()
        package_etag = hashlib.sha256()
        package_etag.update(manifest_content)

        # Update the hash with the content of the package itself.
        package_file = app.get_latest_file()
        if package_file:
            package_etag.update(package_file.hash)

        manifest_etag = package_etag.hexdigest()

        @etag(lambda r, a: manifest_etag)
        def _inner_view(request, app):
            response = http.HttpResponse(manifest_content,
                                         content_type=MANIFEST_CONTENT_TYPE)
            return response

        return _inner_view(request, app)
