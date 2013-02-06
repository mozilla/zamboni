// Do this last - initialize the Marketplace!

(function() {
    var modules = [
        'csrf',
        'login',
        'notification',
        'outgoing_links',
        'overlay',
        'prefetch',
        'state',
        'tracking'
    ];

    define('developers', modules, function() {
        var capabilities = require('capabilities');
        var z = require('z');

        $('html').ajaxSuccess(function(event, xhr, ajaxSettings) {
            z.win.trigger('resize');  // Redraw what needs to be redrawn.
        });

        // If we're inside the Marketplace app, open external links in the Browser.
        z.doc.on('click', 'a.external, a[rel=external]', function() {
            if (capabilities.chromeless) {
                $(this).attr('target', '_blank');
            }
        });

        // Call `init` for each module.
        _.invoke(_.filter(_.pluck(arguments, 'init'), _.identity), 'call');
    });

    require('developers');
})();
