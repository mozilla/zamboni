import os

from django.conf import settings
from django.db import connection, models
from django.db.models.signals import post_syncdb
from tower import ugettext_lazy as _

import amo
import amo.models
from translations.fields import TranslatedField


class CannedResponse(amo.models.ModelBase):

    name = TranslatedField()
    response = TranslatedField()

    class Meta:
        db_table = 'cannedresponses'

    def __unicode__(self):
        return unicode(self.name)


def _create_view(migration_file):
    cursor = connection.cursor()
    ddl = os.path.join(settings.ROOT, 'migrations',
                       migration_file)
    with open(ddl, 'r') as f:
        cursor.execute(f.read())


class ViewQueue(models.Model):
    STATUS_CHOICES = amo.STATUS_CHOICES.items()
    # id is Addon ID.
    version_id = models.PositiveIntegerField()
    file_id = models.PositiveIntegerField()
    file_status = models.PositiveSmallIntegerField(choices=STATUS_CHOICES)
    addon_status = models.PositiveIntegerField(choices=STATUS_CHOICES)
    addon_name = models.CharField(max_length=255)
    addon_type_id = models.PositiveIntegerField()
    admin_review = models.BooleanField()
    is_site_specific = models.BooleanField()
    platform_id = models.PositiveIntegerField()
    applications = models.CharField(max_length=255)
    waiting_time_days = models.PositiveIntegerField()
    waiting_time_hours = models.PositiveIntegerField()

    class Meta:
        abstract = True
        managed = False


class ViewPendingQueue(ViewQueue):

    class Meta(ViewQueue.Meta):
        db_table = 'view_ed_pending_q'


def create_view_ed_pending_q(sender, **kw):
    _create_view('132-view_ed_pending_q.sql')


post_syncdb.connect(create_view_ed_pending_q)


class ViewFullReviewQueue(ViewQueue):

    class Meta(ViewQueue.Meta):
        db_table = 'view_ed_full_review_q'


def create_view_ed_full_review_q(sender, **kw):
    _create_view('133-view_ed_full_review_q.sql')


post_syncdb.connect(create_view_ed_full_review_q)
