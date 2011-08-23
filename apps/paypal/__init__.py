import contextlib
import socket
import time
import urllib
import urllib2
import urlparse

from django.conf import settings
from django.utils.http import urlencode

import commonware.log
from statsd import statsd

from amo.helpers import absolutify
from amo.urlresolvers import reverse


class PaypalError(Exception):
    id = None


class AuthError(Exception):
    pass


errors = {'520003': AuthError}
paypal_log = commonware.log.getLogger('z.paypal')

def get_paykey(data):
    """
    Gets a paykey from Paypal. Need to pass in the following in data:
    return_url and cancel_url: where user goes back to (required)
    email: who the money is going to (required)
    amount: the amount of money (required)
    ip: ip address of end user (required)
    uuid: contribution_uuid (required)
    memo: any nice message
    """

    paypal_data = {
        'actionType': 'PAY',
        'requestEnvelope.errorLanguage': 'US',
        'currencyCode': 'USD',
        'cancelUrl': data['cancel_url'],
        'returnUrl': data['return_url'],
        'receiverList.receiver(0).email': data['email'],
        'receiverList.receiver(0).amount': data['amount'],
        'receiverList.receiver(0).invoiceID': 'mozilla-%s' % data['uuid'],
        'receiverList.receiver(0).primary': 'TRUE',
        'receiverList.receiver(0).paymentType': 'DIGITALGOODS',
        'trackingId': data['uuid'],
        'ipnNotificationUrl': absolutify(reverse('amo.paypal'))}

    if data.get('memo'):
        paypal_data['memo'] = data['memo']

    with statsd.timer('paypal.paykey.retrieval'):
        response = _call_paypal(settings.PAYPAL_PAY_URL, paypal_data,
                                data['ip'])
    paypal_log.info('Paypal got key: %s (%.2fs)' % 
                    (response['payKey'], time.time()))
    return response['payKey']


def check_refund_permission(token, ip):
    """
    Asks PayPal whether the PayPal ID for this account has granted
    refund permission to us.
    """
    try:
        with statsd.timer('paypal.checkPermissions.refund'):
            r = _call_paypal(settings.PAYPAL_PERMISSIONS_URL + 'GetPermissions',
                            {'token': token}, ip)
    except PaypalError:
        return False
    # in the future we may ask for other permissions so let's just
    # make sure REFUND is one of them.
    return 'REFUND' in [v for (k, v) in r.iteritems()
                        if k.startswith('scope')]


def refund_permission_url(addon_id, ip):
    """
    Send permissions request to PayPal for refund privileges on
    this addon's paypal account. Returns URL on PayPal site to visit.
    """
    with statsd.timer('paypal.requestPermissions.refund'):
        callback_url = absolutify(reverse(
                        'devhub.addons.acquire_refund_permission'
                        , args=[addon_id]))
        r = _call_paypal(settings.PAYPAL_PERMISSIONS_URL + 'RequestPermissions',
                        {'scope': 'REFUND',
                         'requestEnvelope.errorLanguage': 'en-US',
                         'callback': callback_url},
                        ip)
    return (settings.PAYPAL_CGI_URL
            + '?cmd=_grant-permission&request_token='
            + r['token'])


def get_permissions_token(request_token, verification_code, ip):
    """
    Send request for permissions token, after user has granted the
    requested permissions via the PayPal page we redirected them to.
    """
    with statsd.timer('paypal.getPermissionsToken'):
        r = _call_paypal(
            settings.PAYPAL_PERMISSIONS_URL + 'GetAccessToken',
            {'token': request_token,
             'verifier': verification_code,
             'requestEnvelope.errorLanguage': 'en_US'},
            ip)
    return r['token']
    

def _call_paypal(url, paypal_data, ip):
    request = urllib2.Request(url)
    for key, value in [
            ('security-userid', settings.PAYPAL_EMBEDDED_AUTH['USER']),
            ('security-password', settings.PAYPAL_EMBEDDED_AUTH['PASSWORD']),
            ('security-signature', settings.PAYPAL_EMBEDDED_AUTH['SIGNATURE']),
            ('application-id', settings.PAYPAL_APP_ID),
            ('device-ipaddress', ip),
            ('request-data-format', 'NV'),
            ('response-data-format', 'NV')]:
        request.add_header('X-PAYPAL-%s' % key.upper(), value)


    opener = urllib2.build_opener()
    try:
        with socket_timeout(10):
            feeddata = opener.open(request, urlencode(paypal_data)).read()
    except Exception, error:
        paypal_log.error('HTTP Error: %s' % error)
        raise

    response = dict(urlparse.parse_qsl(feeddata))

    if 'error(0).errorId' in response:
        error = errors.get(response['error(0).errorId'], PaypalError)
        paypal_log.error('Paypal Error: %s' % response['error(0).message'])
        raise error(response['error(0).message'])

    return response



def check_paypal_id(name):
    """
    Use the button API to check if name is a valid Paypal id.

    Returns bool(valid), str(msg).  msg will be None if there wasn't an error.
    """
    d = dict(version=settings.PAYPAL_API_VERSION,
             buttoncode='cleartext',
             buttontype='donate',
             method='BMCreateButton',
             l_buttonvar0='business=%s' % name)
    # TODO(andym): remove this once this is all live and settled down.
    if hasattr(settings, 'PAYPAL_CGI_AUTH'):
        d['user'] = settings.PAYPAL_CGI_AUTH['USER']
        d['pwd'] = settings.PAYPAL_CGI_AUTH['PASSWORD']
        d['signature'] = settings.PAYPAL_CGI_AUTH['SIGNATURE']
    else:
        # In production if PAYPAL_CGI_AUTH doesn't get defined yet,
        # fall back to the existing values.
        d.update(dict(user=settings.PAYPAL_USER,
                      pwd=settings.PAYPAL_PASSWORD,
                      signature=settings.PAYPAL_SIGNATURE))
    with socket_timeout(10):
        r = urllib.urlopen(settings.PAYPAL_API_URL, urlencode(d))
    response = dict(urlparse.parse_qsl(r.read()))
    valid = response['ACK'] == 'Success'
    msg = None if valid else response['L_LONGMESSAGE0']
    return valid, msg


@contextlib.contextmanager
def socket_timeout(timeout):
    """Context manager to temporarily set the default socket timeout."""
    old = socket.getdefaulttimeout()
    try:
        yield
    finally:
        socket.setdefaulttimeout(old)
