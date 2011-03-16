import inspect
import functools
import types

from django.db import connection
from django import forms
from nose.exc import SkipTest


def formset(*args, **kw):
    """
    Build up a formset-happy POST.

    *args is a sequence of forms going into the formset.
    prefix and initial_count can be set in **kw.
    """
    prefix = kw.pop('prefix', 'form')
    total_count = kw.pop('total_count', len(args))
    initial_count = kw.pop('initial_count', len(args))
    data = {prefix + '-TOTAL_FORMS': total_count,
            prefix + '-INITIAL_FORMS': initial_count}
    for idx, d in enumerate(args):
        data.update(('%s-%s-%s' % (prefix, idx, k), v)
                    for k, v in d.items())
    data.update(kw)
    return data


def initial(form):
    """Gather initial data from the form into a dict."""
    data = {}
    for name, field in form.fields.items():
        if form.is_bound:
            data[name] = form[name].data
        else:
            data[name] = form.initial.get(name, field.initial)
        # The browser sends nothing for an unchecked checkbox.
        if isinstance(field, forms.BooleanField):
            val = field.to_python(data[name])
            if not val:
                del data[name]
    return data


_using_mysql = 'mysql' in connection.settings_dict['ENGINE']


def _func_requires_mysql(func):
    @functools.wraps(func)
    def wrapper(*args, **kw):
        if not _using_mysql:
            raise SkipTest('Requires MySQL')
        return func(*args, **kw)
    return wrapper


def requires_mysql(ob):
    """class or function decorator to skip when not running tests in mysql."""
    if inspect.isclass(ob):
        cls = ob
        if not _using_mysql:
            cls.fixtures = [] # don't load fixtures
            to_swap = {}
            for k, v in cls.__dict__.items():
                if not k.startswith(('test', 'setUp',
                                     'tearDown', 'setUpClass')):
                    continue
                to_swap[k] = v
            for k in to_swap:
                @functools.wraps(to_swap[k])
                def skipper(*args,**kw):
                    raise SkipTest('Requires MySQL')
                setattr(cls, k, skipper)
        return cls
    else:
        return _func_requires_mysql(ob)
