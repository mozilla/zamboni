// Do this last - initialize the Marketplace Themes!

define('themes', ['capabilities', 'z'], function(capabilities, z) {
    'use strict';

    function init() {
        z.page.on('fragmentloaded', function() {
            var installButton = $('.button.theme-install');
            installButton.click(_pd(function(e) {
                var elm = $('.theme-large .theme-preview div')[0];
                if (elm) {
                    dispatchPersonaEvent('SelectPersona', elm);
                }
            }));

            // Reinitialize theme install button.
            if (capabilities.userAgent.indexOf('Firefox') < 0) {
                installButton.text(gettext('Not available for your platform')).unbind('click').addClass('disabled');
            }

            // Reinitialize theme previews.
            initPreviewTheme(true);
        });
    }

    return {init: init};
});

require('themes').init();
