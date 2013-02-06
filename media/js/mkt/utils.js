// TODO: AMD-ize.

function _pd(func) {
    return function(e) {
        e.preventDefault();
        func.apply(this, arguments);
    };
}


function fieldFocused(e) {
    var tags = /input|keygen|meter|option|output|progress|select|textarea/i;
    return tags.test(e.target.nodeName);
}


function escape_(s) {
    if (s === undefined) {
        return;
    }
    return s.replace(/&/g, '&amp;').replace(/>/g, '&gt;').replace(/</g, '&lt;')
            .replace(/'/g, '&#39;').replace(/"/g, '&#34;');
}


_.extend(String.prototype, {
    trim: function(str) {
        // Trim leading and trailing whitespace (like lstrip + rstrip).
        return this.replace(/^\s*/, '').replace(/\s*$/, '');
    },
    strip: function(str) {
        // Strip all whitespace.
        return this.replace(/\s/g, '');
    }
});


function makeOrGetOverlay(id) {
    var el = document.getElementById(id);
    if (!el) {
        el = $('<div class="overlay" id="' + id +'">');
        z.body.append(el);
    }
    return $(el);
}


function getTemplate($el) {
    // If the element exists, return the template.
    if ($el.length) {
        return template($el.html());
    }
    // Otherwise, return undefined.
}


function successNotification(msg) {
    var success = $('.success h2');
    if (success.length) {
        success.text(msg);
    } else {
        $('#page').prepend($('<section class="full notification-box">' +
                             '<div class="success"><h2>' + msg +
                             '</h2></div></section>'));
    }
}
