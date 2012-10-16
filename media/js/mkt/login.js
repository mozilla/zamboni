$(window).bind('login', function() {
    $('#login').addClass('show');
}).on('click', '.browserid', function(e) {
    $(this).addClass('loading-submit');
    navigator.id.request();
    e.preventDefault();
});
// Hijack the login form to send us to the right place
$("#login form").submit(function(e) {
    e.stopPropagation();
    var $this = $(this),
        action = $this.attr('action') + format("?to={0}", window.location.pathname);
    $this.attr('action', action);
});
// and the logout button to do call the right logout behavior
$(".logout").bind('click', function(e) {
    if (navigator.id) {
        navigator.id.logout();
    }
});

function gotVerifiedEmail(assertion) {
    if (assertion && document.cookie.indexOf('lIn') == -1) {
        console.debug('testing assertion');
        $.ajax({
            url: $('body').data('login-url'),
            type: 'POST',
            data: {'assertion': assertion},
            success: finishLogin,
            error: function(jqXHR, textStatus, error) {
                var err = {};
                if (jqXHR.status == 400) {
                    err.msg = "bad admin";
                    err.privs = true;
                } else {
                    err.msg = jqXHR.responseText;
                    if(!err.msg) {
                        err.msg = gettext("BrowserID login failed. Maybe you don't have an account under that email address?") + " " + textStatus + " " + error;
                    }
                }
                $.Deferred().reject(err);
            }
        })
    } else {
        $('.loading-submit').removeClass('loading-submit');
    }
}

function finishLogin() {
    to = z.getVars(window.location.search).to;
    console.debug('finishing login');
    // Persona will happily call login multiple times. Set a session cookie
    // to prevent endlessly looping.
    if (document.cookie.indexOf('lIn') == -1) {
        $.Deferred().resolve();
        document.cookie = 'lIn=1'
        if (to && to[0] == '/') {
            window.location = to;
        } else {
            window.location.reload();
        }
    }
}

function init_persona() {
    // Persona may not be completely initialized at page ready.
    // This can cause the .watch function to not be set.
    // If the attribute isn't present, indicate to the user that things aren't
    // quite ready.
    if(navigator.id) {
        if ($('body').data('pers-timeout')) {
            clearTimeout($('body').data('pers-timeout'));
        }
        $('.browserid').css('cursor', 'pointer');
        navigator.id.watch({
            loggedInUser: $('body').data('persona-user'),
            onlogin: function(assert) {
                console.debug('got assertion');
                gotVerifiedEmail(assert);
            },
            onlogout: function() {
                //clear the logged In session cookie.
                dd = new Date();
                dd.setTime(dd.getTime() - 1);
                document.cookie = 'lIn=1; expires=' + dd.toGMTString();
            }
        })
    } else {
        console.warn('NO NAVIGATOR ID! Waiting...');
        $('.browserid').css('cursor', 'wait');
        if (!$('body').data('pers-timeout')) {
            $('body').data('pers-timeout', setInterval(init_persona, 500));
        }
    }
}

$(document).ready(init_persona);
