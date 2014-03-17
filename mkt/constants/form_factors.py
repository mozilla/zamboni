from tower import ugettext_lazy as _lazy


class FORM_DESKTOP(object):
    id = 1
    name = _lazy(u'Desktop')
    slug = 'desktop'


class FORM_MOBILE(object):
    id = 2
    name = _lazy(u'Mobile')
    slug = 'mobile'


class FORM_TABLET(object):
    id = 3
    name = _lazy(u'Tablet')
    slug = 'tablet'


FORM_FACTORS = [FORM_DESKTOP, FORM_MOBILE, FORM_TABLET]
FORM_FACTOR_CHOICES = dict((f.id, f) for f in FORM_FACTORS)
