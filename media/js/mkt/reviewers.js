define('reviewers', ['buttons', 'capabilities', 'install', 'z'], function(buttons, capabilities, install, z) {
    'use strict';

    function init() {
        if (capabilities.mobile) {
            z.body.addClass('mobile');
        }
        if (capabilities.tablet) {
            z.body.addClass('tablet');
        }
        if (capabilities.desktop) {
            z.body.addClass('desktop');
        }

        // Touch-friendly drop-downs for auxillary nav.
        $('.menu-nav > ul > li > a').click(function(e) {
            var $this = $(this);
            if ($this.siblings('ul').length) {
                e.preventDefault();
                $this.closest('li').toggleClass('open');
            }
        });

        var $viewManifest = $('#view-manifest'),
            $manifest = $('#manifest-contents');
        if (!$viewManifest.length) {
            return;
        }

        // Prefetch manifest.
        var manifestContents;
        setTimeout(function() {
            $.getJSON($viewManifest.data('url'), function(data) {
                manifestContents = data;

                // Show manifest.
                $viewManifest.click(_pd(function() {
                    var $this = $viewManifest,
                        $manifest = $('#manifest-headers, #manifest-contents');
                    if ($manifest.length) {
                        $manifest.toggle();
                    } else {
                        if (!manifestContents.success) {
                            // If requests couldn't fetch the manifest, let Firefox render it.
                            $('<iframe>', {'id': 'manifest-contents',
                                           'src': 'view-source:' + $this.data('manifest')}).insertAfter($this);
                        } else {
                            var contents = '',
                                headers = '';

                            _.each(manifestContents.content.split('\n'), function(v, k) {
                                if (v) {
                                    contents += format('<li>{0}</li>', v);
                                }
                            });
                            $('<ol>', {'id': 'manifest-contents', 'html': contents}).insertAfter($this);

                            if (manifestContents.headers) {
                                _.each(manifestContents.headers, function(v, k) {
                                    headers += format('<li><b>{0}:</b> {1}</li>', k, v);
                                });
                                $('<ol>', {'id': 'manifest-headers', 'html': headers}).insertAfter($this);
                            }
                        }
                    }
                }));
            });
        }, 200);

        buttons.init();
        install.init();
    }

    return {init: init};
});

require('reviewers').init();
