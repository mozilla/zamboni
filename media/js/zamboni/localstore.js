z.hasLocalStorage = ("localStorage" in window) && window["localStorage"] !== null;

var Localstore = (function() {
    return {
        get: function(name, value) {
            return z.hasLocalStorage ? localStorage.getItem(name) : null;
        },
        set: function(name, value) {
            return z.hasLocalStorage ? localStorage.setItem(name, value) : null;
        },
        remove: function(name) {
            return z.hasLocalStorage ? localStorage.removeItem(name) : null;
        }
    };
})();
