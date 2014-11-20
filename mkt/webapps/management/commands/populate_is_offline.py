from django.core.management.base import BaseCommand

from mkt.webapps.models import Webapp


class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        offline_webapps = [webapp.pk for webapp in Webapp.objects.all()
                           if webapp.guess_is_offline()]
        Webapp.objects.filter(pk__in=offline_webapps).update(is_offline=True)
