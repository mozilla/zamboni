define('z', [], function() {
    var z = {
        win: $(window),
        doc: $(document),
        body: $(document.body),
        page: $('#container'),
        context: $('#page').data('context'),
        prefix: (function() {
            try {
                var s = window.getComputedStyle(document.body, '');
                return (Array.prototype.slice.call(s).join('').match(/moz|webkit|ms|khtml/)||(s.OLink===''&&['o']))[0];
            } catch (e) {
                return 'moz';
            }
        })(),
        prefixed: function(property) {
            if (!z.prefix) return property;
            return '-' + z.prefix + '-' + property;
        },
        nav: BrowserUtils(),
        canInstallApps: true,
        state: {}
    };

    var data_user = z.body.data('user');

    _.extend(z, {
        allowAnonInstalls: !!z.body.data('allow-anon-installs'),
        enableSearchSuggestions: !!z.body.data('enable-search-suggestions'),
        anonymous: data_user.anonymous,
        pre_auth: data_user.pre_auth,
        prefixUpper: z.prefix[0].toUpperCase() + z.prefix.substr(1)
    });

    return z;
});

z = require('z');
