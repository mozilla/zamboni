import os

from django.conf import settings
from django.core.management.base import BaseCommand

import amo
from mkt.versions.models import Version
from mkt.webapps.models import Addon


def theme_image_path(addon_id, filename):
    return os.path.join(settings.ADDONS_PATH, str(addon_id), filename)


class Command(BaseCommand):
    help = 'Find and list commands to delete non-Webapp files.'

    def handle(self, *args, **options):
        # Get all non-Webapps
        addons = Addon.with_deleted.exclude(type=amo.ADDON_WEBAPP)

        for addon in addons:

            # Icons.
            # Icons have a name like {id}-{size}.png. Multiple apps share the
            # same icon folder.
            print 'rm %s/%s-*' % (addon.get_icon_dir(), addon.pk)

            # Previews.
            for preview in addon.previews.all():
                print 'rm %s' % preview.thumbnail_path
                print 'rm %s' % preview.image_path

            # Files.
            for version in Version.with_deleted.filter(addon=addon):
                for file in version.files.all():
                    if file.status != amo.STATUS_DISABLED:
                        print 'rm %s' % file.file_path
                    else:
                        print 'rm %s' % file.guarded_file_path

            # Remove the addon files themselves.
            # If this is a persona theme this removes all files within the
            # directory. If it is an extension this removes the .xpi file(s).
            print 'rm -rf ' % os.path.join(settings.ADDONS_PATH, str(addon.id))
