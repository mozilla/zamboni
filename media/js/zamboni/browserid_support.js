function browserIDRedirect(to, options) {
    if (!options) options = {};
    return function(data, textStatus, jqXHR) {
        if (to) {
            if(typeof to == "object") {
                to['on'].removeClass('loading-submit').trigger(to['fire']);
            } else {
                window.location = to;
            }
        }
    };
}

function gotVerifiedEmail(assertion, redirectTo, domContext) {
    function displayErrBox(errmsg) {
        $('.loading-submit').removeClass('loading-submit');

        $('section.primary', domContext).eq(0).prepend(
            format('<div class="notification-box error">'
                   + '<ul><h2>{0}</h2></ul></div>', [errmsg]));
    }
    if (assertion) {
        var a = $.ajax({
            url: $('.browserid-login', domContext).attr('data-url'),
            type: 'POST',
            data: {
                'assertion': assertion
            },
            success: function() {
                window.location = redirectTo;
                },
            error: function(jqXHR, textStatus, errorThrown) {
                if (jqXHR.status == 400) {
                    displayErrBox(gettext('Admins and editors must ' +
                                          'provide a password to log in.'));
                } else {
                    var msg = jqXHR.responseText;
                    if (!msg) {
                        msg = gettext("BrowserID login failed. Maybe you don't have an account under that email address?") +
                                      " " + textStatus + " " + errorThrown;
                    }
                    displayErrBox(msg);
                }
            }
        });
        return a;
    } else {
        // user clicked 'cancel', don't do anything
        $('.loading-submit').removeClass('loading-submit');
        return null;
    };
}

function initBrowserID(win, ctx) {
    // Initialize BrowserID login.
    var toArg = win.location.href.split('?to=')[1],
        to = "/";

    if (toArg) {
        to = decodeURIComponent(toArg);
        // Don't redirect to external sites
        if (to.indexOf("://") > -1) to = "/";
    } else if(win.location.href.indexOf('://') == -1 && win.location.href.indexOf('users/login') == -1) {
        // No 'to' and not a log in page; redirect to the current page
        to = win.location.href;
    }

    if (navigator.id) {
        navigator.id.watch({
            onlogin: function(assertion) {
                // onlogin gets called frequently. Only take action if there's
                // a target defined on the page.
                if ($('.browserId-target').length) {
                    var $el = $('.browserId-target'),
                        event = $el.attr('data-event'),
                        redirectTo = event ? {'fire': event, 'on': $el} : to;
                    $el.removeClass('browserId-target');
                    gotVerifiedEmail(assertion, redirectTo);
                }
            },
            onlogout: function() {
                // even if no action, this must be included.
            }
        });
        $(ctx || win).delegate('.browserid-login', 'click', _pd(function(e) {
            var $el = $(this),
                // If there's a data-event on the login button, fire that event
                // instead of redirecting the browser.
                event = $el.attr('data-event'),
                redirectTo = event ? {'fire': event, 'on': $el} : to;
            $el.addClass('loading-submit browserId-target').attr('data-event', event);
            $('.primary .notification-box', ctx).remove();
            navigator.id.request();
        }));

        $(ctx || win).delegate('.logout', 'click', function(e) {
            navigator.id.logout();
        });
        console.debug('browserid_support loaded...');
        //activate browerid links.
        $('.browserid-login').css('visibility', 'visible');
        $('#browserid-login').css('visibility', 'visible');
    }
    else
    {
        console.error('bid not loaded');
    }

}

function waitForBid(){
    // BrowserID may not be completely loaded at pageReady, which can cause
    // issues with users trying to log in.
    if(navigator.id) {
        if (window.bidtid) {
            clearTimeout(window.bidtid);
        }
        initBrowserID(window);
    } else {
        console.debug('BID library not loaded. waiting...');
        window.bidtid = setTimeout(waitForBid, 500);
    }
}

$(document).ready(function () {waitForBid();});
