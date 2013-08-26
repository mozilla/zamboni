import commonware.log
from rest_framework.permissions import BasePermission

from access import acl

log = commonware.log.getLogger('mkt.collections')


class PublisherAuthorization(BasePermission):
    """
    django-rest-framework permission that permits all GET requests to the view,
    action, or link while excluding users without Apps:Publisher from performing
    other operations.
    """
    def has_permission(self, request, view):
        if (request.method == 'GET' or
            acl.action_allowed(request, 'Apps', 'Publisher')):
            return True
        log.info('Publisher authorization failed')
        return False


class PublisherSupervisorAuthorization(BasePermission):
    """
    django-rest-framework permission that permits all GET requests to the view,
    action, or link while excluding users without Apps:Publisher or
    Apps:PublisherSupervisorfrom performing other operations.
    """
    def has_permission(self, request, view):
        if (request.method == 'GET' or
            acl.action_allowed(request, 'Apps', 'PublisherSupervisor') or
            acl.action_allowed(request, 'Apps', 'Publisher')):
            return True
        log.info('Publisher supervisor authorization failed')
        return False
