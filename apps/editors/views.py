import functools

from django import http
from django.shortcuts import redirect
from django.core.paginator import Paginator
import jingo

from access import acl
import amo
from amo.decorators import login_required
from devhub.models import ActivityLog
from editors.models import ViewPendingQueue, ViewFullReviewQueue
from editors.helpers import ViewPendingQueueTable, ViewFullReviewQueueTable
from amo.utils import paginate
from amo.urlresolvers import reverse
from files.models import Approval
from zadmin.models import get_config


def editor_required(func):
    """Requires the user to be logged in as an editor or admin."""
    @functools.wraps(func)
    @login_required
    def wrapper(request, *args, **kw):
        if acl.action_allowed(request, 'Editors', '%'):
            return func(request, *args, **kw)
        else:
            return http.HttpResponseForbidden()
    return wrapper


@editor_required
def home(request):
    data = dict(reviews_total=Approval.total_reviews(),
                reviews_monthly=Approval.monthly_reviews(),
                motd=get_config('editors_review_motd'),
                eventlog=ActivityLog.objects.editor_events()[:6],
                )

    return jingo.render(request, 'editors/home.html', data)


def _queue(request, TableObj, tab):
    qs = TableObj.Meta.model.objects.all()
    review_num = request.GET.get('num', None)
    if review_num:
        try:
            review_num = int(review_num)
        except ValueError:
            pass
        else:
            try:
                row = qs[review_num - 1]
                return redirect('%s?num=%s' % (reverse('editors.review',
                                                       args=[row.version_id]),
                                               review_num))
            except IndexError:
                pass
    order_by = request.GET.get('sort', '-waiting_time_days')
    table = TableObj(qs, order_by=order_by)
    # TODO(Kumar) cache these counts?
    queue_counts = {
        'pending': ViewPendingQueue.objects.all().count(),
        'nominated': ViewFullReviewQueue.objects.all().count(),
        # TODO(Kumar) these are just placeholders
        'prelim': ViewPendingQueue.objects.all().count(),
        'moderated': ViewPendingQueue.objects.all().count()
    }
    page = paginate(request, table.rows, per_page=100,
                    count=queue_counts[tab])
    table.set_page(page)
    return jingo.render(request, 'editors/queue.html',
                        {'table': table, 'page': page, 'tab': tab,
                         'queue_counts': queue_counts})


@editor_required
def queue(request):
    return redirect(reverse('editors.queue_pending'))


@editor_required
def queue_nominated(request):
    return _queue(request, ViewFullReviewQueueTable, 'nominated')


@editor_required
def queue_pending(request):
    return _queue(request, ViewPendingQueueTable, 'pending')


@editor_required
def queue_prelim(request):
    raise NotImplementedError


@editor_required
def queue_moderated(request):
    raise NotImplementedError


@editor_required
def review(request, version_id):
    return http.HttpResponse('Not implemented yet')
