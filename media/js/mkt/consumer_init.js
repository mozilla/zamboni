// Do this last - initialize the Marketplace!

(function() {

    var modules = [
        'account',
        'banners',
        'buttons',
        'capabilities',
        'csrf',
        'detail',
        'feedback',
        'fragments',
        'home',
        'install',
        'lightbox',
        'login',
        'navigation',
        'notification',
        'outgoing_links',
        'overlay',
        'paginator',
        'prefetch',
        'previews',
        'ratings',
        'recaptcha',
        'search',
        'state',
        'suggestions',
        'tracking',
        'webactivities',
        'z'
    ];

    define('marketplace', modules, function() {
        var capabilities = require('capabilities');
        var notification = require('notification');
        var z = require('z');

        // Initialize analytics tracking.
        z.page.on('fragmentloaded', function(event, href, popped, state) {
            // Otherwise we'll track back button hits etc.
            if (!popped) {
                // GA track every fragment loaded page.
                _gaq.push(['_trackPageview', href]);
            }
        });

        // Check for mobile sizing.
        if (capabilities.mobile && z.body.hasClass('desktop')) {
            notification.notification({
                message: gettext('Click here to view the mobile Marketplace!')
            }).then(function() {
                $.cookie('mobile', 'true', {path: '/'});
                window.location.reload();
            }).fail(alert);
        }

        // This lets you refresh within the app by holding down command + R.
        if (capabilities.chromeless) {
            window.addEventListener('keydown', function(e) {
                if (e.keyCode == 82 && e.metaKey) {
                    window.location.reload();
                }
            });
        }

        function trigger() {
            z.win.trigger('saferesize');
        }
        window.addEventListener('resize', _.debounce(trigger, 200), false);

        // Initialize email links.
        z.page.on('fragmentloaded', function() {
            $('span.emaillink').each(function() {
                var $this = $(this);
                $this.find('.i').remove();
                var em = $this.text().split('').reverse().join('');
                $this.prev('a').attr('href', 'mailto:' + em);
            });
        });

        if (z.readonly) {
            $('form[method=post]')
                .before(gettext('This feature is temporarily disabled while we ' +
                                'perform website maintenance. Please check back ' +
                                'a little later.'))
                .find('button, input, select, textarea').attr('disabled', true)
                .addClass('disabled');
        }

        var gaiaCookie = $.cookie('gaia');

        // Set cookie if user is on B2G.
        // TODO: remove this once we allow purchases on desktop/android.
        if (!gaiaCookie && capabilities.gaia) {
            $.cookie('gaia', 'true', {path: '/'});

            // reload the fragment for updated content.
            z.page.trigger('refreshfragment');
        }

        // Sets a tablet cookie.
        var tabletCookie = $.cookie('tablet');
        if (!tabletCookie && capabilities.tablet) {
            $.cookie('tablet', 'true', {path: '/'});
            if (z.body.hasClass('sony') && !z.body.hasClass('desktop')) {
                // Reload to get the tablet design.
                window.location.reload();
                // TODO: Figure out a smarter way to do this for the real Marketplace.
            }
        }

        stick.basic();

        z.page.on('fragmentloaded', function() {
            z.apps = {};
            z.state.mozApps = {};
            if (capabilities.webApps) {
                // Get list of installed apps and mark as such.
                var r = window.navigator.mozApps.getInstalled();
                r.onsuccess = function() {
                    _.each(r.result, function(val) {
                        z.apps[val.manifestURL] = z.state.mozApps[val.manifestURL] = val;
                        z.win.trigger('app_install_success',
                                      [val, {'manifest_url': val.manifestURL}, false]);
                    });
                };
            }

            // Navigation toggle.
            var $header = $('#site-header'),
                $nav = $header.find('nav ul'),
                $outer = $('html, body');
            $header.on('click', '.menu-button', _pd(function() {
                $nav.addClass('active');
                $('.nav-overlay').addClass('show');
            })).on('click', '.region', _pd(function() {
                $outer.animate({scrollTop: $outer.height()}, 1000);
            }));

            z.win.bind('overlay_dismissed', function() {
               $nav.removeClass('active');
            });

            // Hijack external links if we're within the app.
            if (capabilities.chromeless) {
                $('a[rel=external]').attr('target', '_blank');
            }

            // Initialize selected class for currently active search filter (if any).
            function initSelectedFilter() {
                var sortoption = z.getVars();

                $('#filter-sort li a').removeClass('sel');
                switch (sortoption.sort) {
                    case 'None':
                        $('#filter-sort li.relevancy a').addClass('sel');
                        break;
                    case 'popularity':
                        $('#filter-sort li.popularity a').addClass('sel');
                        break;
                    case 'rating':
                        $('#filter-sort li.rating a').addClass('sel');
                        break;
                    default:
                        // If there's nothing selected, the first one is always the
                        // default.
                        $('#filter-sort li:first-child a').addClass('sel');
                }
            }

            if (capabilities.desktop) {
                initSelectedFilter();
            }

            // Header controls.
            $('header').on('click', '.header-button, .search-clear', function(e) {
                var $this = $(this),
                    $btns = $('.header-button');

                if ($this.hasClass('dismiss')) {
                    // Dismiss looks like back but actually just dismisses an overlay.
                    $('#filters').removeClass('show');
                } else if ($this.hasClass('filter')) {
                    // `getVars()` defaults to use location.search.
                    initSelectedFilter();
                    $('#filters').addClass('show');
                } else if ($this.hasClass('search')) {
                    z.body.addClass('show-search');
                    $btns.blur();
                    $('#search-q').focus();
                } else if ($this.hasClass('cancel')) {
                    z.body.removeClass('show-search');
                    $('#search-q').blur();
                    $btns.blur();
                } else if ($this.hasClass('search-clear')) {
                    $('#search-q').val('').focus();
                }

                z.page.on('fragmentloaded', function() {
                    z.body.removeClass('show-search');
                    $('#search-q').blur();
                });
                e.preventDefault();
            });

            // We would use :hover, but we want to hide the menu on fragment load!
            z.body.on('mouseover', '.account-links', function() {
                $('.account-links').addClass('active');
            }).on('mouseout', '.account-links', function() {
                $('.account-links').removeClass('active');
            }).on('click', '.account-links a', function() {
                $('.account-links').removeClass('active');
            }).on('fragmentloaded', function() {
                $('.account-links.active').removeClass('active');
            });
        });

        $('html').ajaxSuccess(function(event, xhr, ajaxSettings) {
            z.win.trigger('resize');  // Redraw what needs to be redrawn.
        });

        // If we're inside the Marketplace app, open external links in the Browser.
        z.doc.on('click', 'a.external, a[rel=external]', function() {
            if (capabilities.chromeless) {
                $(this).attr('target', '_blank');
            }
        });

        // Call `init` for each module:
        // (1) Pluck out all the `init` functions from the arguments.
        // (2) Remove falsy functions.
        // (3) Call every `init` function.
        _.invoke(_.filter(_.pluck(arguments, 'init'), _.identity), 'call');
    });

    require('marketplace');

    $('#splash-overlay').addClass('hide');

})();
