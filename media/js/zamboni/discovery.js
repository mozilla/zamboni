$(document).ready(function(){

    // Where all the current recommendations data is kept.
    var datastore = {};

    // How many add-ons they need to have before we start revealing more.
    var MIN_ADDONS = 3;

    // GUIDs of installed add-ons.
    var guids = [],
        token;
    if (location.hash) {
        guids = JSON.parse(location.hash.slice(1));
    } else {
        // If the user has opted out of recommendations, clear out any
        // existing recommendations.
        localStorage.removeItem("discopane-recs");
        localStorage.removeItem("discopane-guids");
    }

    function initRecs() {
        if (datastore !== undefined) {
            $.each(datastore.addons, function(i, addon) {
                var li = ['<li class="panel">'];
                li.push(
                    // TODO: Need to use SERVICES_URL here.
                    '<a href="' + addon.learnmore + '" target="_self">',
                    '<img src="' + addon.icon + '" width="32" height="32">',
                    "<h3>" + addon.name + "</h3>",
                    '<p class="desc">' + addon.summary + "</p>",
                    "</a></li>");
                $("#recs .slider").append(li.join(""));
            });
        } else {
            var addons_url = $("#more-addons a").attr("href");
            var msg = format(gettext(
                "Sorry, we couldn't find any recommendations for you.<br>" +
                'Please visit the <a href="{0}">add-ons site</a> to ' +
                "find an add-on that's right for you."), [addons_url]);
            $("#recs .gallery").hide();
            $("#recs").append('<div class="msg"><p>' + msg + "</p></div>");
        }
        $("#recs .gallery").fadeIn("slow").addClass("js").jCarouselLite({
            btnNext: ".nav-next a",
            btnPrev: ".nav-prev a",
            visible: 3,
            circular: false
        });
        var panelWidth = $("#main").width();
        $("#recs .gallery").css({width: panelWidth - 2});
        var galleryWidth = $("#recs .gallery-addons").width();
        $("#recs .gallery .panel").css({width: galleryWidth*0.3 - 22});
    }

    // Hide "What are Add-ons?" and show "Recommended for You" module.
    if (guids.length > MIN_ADDONS) {
        $("body").addClass("recs");

        var cacheObject = localStorage.getItem("discopane-recs");
        if (cacheObject) {
            // Load local data.
            cacheObject = JSON.parse(cacheObject);
            if (cacheObject) {
                datastore = cacheObject;
                token = cacheObject.token;
            }
        }

        // Get new recommendations if there are no saved recommendations or
        // if the user has new installed add-ons.
        var findRecs = !cacheObject;
        var updateRecs = (cacheObject &&
                          localStorage.getItem("discopane-guids") != guids.toString());
        if (findRecs || updateRecs) {
            var msg;
            if (findRecs) {
                msg = gettext("Finding recommendations&hellip;");
            } else if (updateRecs) {
                msg = gettext("Updating recommendations&hellip;");
            }
            $("#recs .gallery").hide();
            $("#recs").append('<div class="msg loading"><p>' + msg + "</p></div>");

            var data = {"guids": guids};
            if (token) {
                data["token"] = token;
            }

            $.ajax({
                url: $("body").attr("data-recs-url"),
                type: "post",
                data: JSON.stringify(data),
                dataType: "text",
                success: function(raw_data) {
                    $("#recs .loading").remove();
                    datastore = JSON.parse(raw_data);
                    initRecs();
                    localStorage.setItem("discopane-recs", raw_data);
                    localStorage.setItem("discopane-guids", guids);
                }
            });
        } else {
            initRecs();
        }
    }

});


/* Python(ish) string formatting:
 * >>> format('{0}', ['zzz'])
 * "zzz"
 * >>> format('{0}{1}', 1, 2)
 * "12"
 * >>> format('{x}', {x: 1})
 * "1"
 */
var format = (function() {
    var re = /\{([^}]+)\}/g;
    return function(s, args) {
        if (!args) return;
        if (!(args instanceof Array || args instanceof Object))
            args = Array.prototype.slice.call(arguments, 1);
        return s.replace(re, function(_, match){ return args[match]; });
    };
})();
