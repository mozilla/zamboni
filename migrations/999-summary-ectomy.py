#!/usr/bin/env python
from mkt.webapps.models import Webapp
from translations.models import Translation


#TODO: Consider moving this to a script, like `process_addons`.
def run():

    apps = Webapp.objects.all()
    for app in apps:

        # No prior summary so do nothing.
        if app.summary is None:
            continue

        # Handle no prior description.
        if app.description is None:
            # These should be translation ids and copy easily.
            app.description_id = app.summary_id
            app.summary_id = None
            app.save()
            continue

        # The other cases require looking at the localized strings in the
        # translation table in all locales.
        for summary in Translation.objects.filter(id=app.summary_id):
            try:
                descr = Translation.objects.get(id=app.description_id,
                                                locale=summary.locale)
            except Translation.DoesNotExist:
                # We have a summary in this locale but not a description.
                Translation.objects.create(
                    id=app.description_id, locale=summary.locale,
                    localized_string=summary.localized_string)
                summary.delete()
                continue

            # If summary is just a truncated description, just delete summary.
            if descr.localized_string.startswith(summary.localized_string):
                summary.delete()
                continue

            # Otherwise, concat summary and description together.
            descr.localized_string = u'%s\n%s' % (
                summary.localized_string, descr.localized_string)
            descr.save()
            summary.delete()

        app.summary_id = None
        app.save()
