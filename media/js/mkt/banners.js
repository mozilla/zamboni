define('banners', ['capabilities', 'z'], function(capabilities, z) {
    'use strict';

    function init() {
        var $incompatible = $('.incompatible-browser');

        if ($incompatible.length && (!capabilities.localStorage || !localStorage.seen_beta_pitch)) {
            $incompatible.addClass('active');
            z.body.addClass('incompatible');
        }

        // Clicking cancel should dismiss notification boxes.
        z.body.on('click', '.incompatible-browser .close', function() {
            if (capabilities.localStorage) {
                localStorage.seen_beta_pitch = '1';
            }
            $incompatible.removeClass('active');
            z.body.removeClass('incompatible');
        }).on('click', '.incompatible.button:not(.firefoxos)', _pd(function(e) {
            if (capabilities.localStorage) {
                delete localStorage.seen_beta_pitch;
            }
            $incompatible.addClass('active');
            z.body.addClass('incompatible');
        }));
    }

    return {init: init};
});
