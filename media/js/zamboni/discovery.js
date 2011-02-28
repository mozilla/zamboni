// Minimum number of installed extensions, used for toggling user
// recommendations and "Starter Pack" promo pane.
var MIN_EXTENSIONS = 3;

// Parse GUIDS of installed extensions from JSON fragment.
var guids = getGuids();

// Where all the current recommendations data is kept.
var datastore = {};

// Unique token for user recommendations.
var token;


$(document).ready(function(){
    storePaneLink();

    // Show "Starter Pack" panel only if user has fewer than three extensions.
    if (guids.length >= MIN_EXTENSIONS) {
        $("#starter").closest(".panel").remove();
    }

    // Set up user recommendations if user has greater than three extensions.
    if (guids.length > MIN_EXTENSIONS) {
        $("body").removeClass("no-recs").addClass("recs");
        DiscoRecs.init();
    }

    // Set up the promo carousel.
    $("#main-feature").fadeIn("slow").addClass("js").jCarouselLite({
        btnNext: "#main-feature .nav-next a",
        btnPrev: "#main-feature .nav-prev a",
        visible: 1
    });

    initTrunc();
});


function storePaneLink() {
    // Store the pane URL (with the browser version and platform) so we can
    // link back from the add-on detail pages.
    if (z.hasLocalStorage) {
        localStorage.setItem("discopane-url", location);
    } else {
        $.cookie("discopane-url", location, {path: "/"});
    }
}


function initTrunc() {
    // Trim the add-on title and description text to fit.
    $(".addons h3, .rec-addons h3, p.desc").vtruncate();
    $(window).resize(debounce(function() {
        $(".addons h3 a, .rec-addons h3 a, p.desc").vtruncate();
    }, 200));
}


function getGuids() {
    // Store GUIDs of installed extensions.
    var guids = [];
    if (location.hash) {
        $.each(JSON.parse(location.hash.slice(1)), function(i, val) {
            if (val.type == "extension") {
                guids.push(i);
            }
        });
    }
    return guids;
}


DiscoRecs = {

    init: function() {
        DiscoRecs.clearLocal();

        var cacheObject = Localstore.get("discopane-recs");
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
        var findRecs = !datastore;
        var updateRecs = (
            datastore &&
            Localstore.get("discopane-guids") != guids.toString()
        );
        if (findRecs || updateRecs) {
            DiscoRecs.fetchData(findRecs ? "find" : "update");
        } else {
            DiscoRecs.populateData();
        }
    },

    writeLocal: function(local_recs, local_guids) {
        Localstore.set("discopane-recs", local_recs);
        Localstore.set("discopane-guids", local_guids);
    },

    clearLocal: function() {
        if (!location.hash || !guids.length) {
            // If the user has opted out of recommendations, clear out any
            // existing recommendations.
            Localstore.remove("discopane-recs");
            Localstore.remove("discopane-guids");
        }
    },

    fetchData: function(action) {
        var msg;
        if (action == "find") {
            msg = gettext("Finding recommendations&hellip;");
        } else if (action == "update") {
            msg = gettext("Updating recommendations&hellip;");
        }
        $("#recs .gallery").hide();
        $("#recs").append('<div class="msg loading"><p><span></span>' +
                          msg + "</p></div>");

        var data = {"guids": guids};
        if (token) {
            data["token"] = token;
        }
        datastore = {};
        $.ajax({
            url: document.body.getAttribute("data-recs-url"),
            type: "post",
            data: JSON.stringify(data),
            dataType: "text",
            success: function(raw_data) {
                $("#recs .loading").remove();
                datastore = JSON.parse(raw_data);
                DiscoRecs.populateData();
                DiscoRecs.writeLocal(raw_data, guids);
            },
            error: function(raw_data) {
                $("#recs .loading").remove();
                DiscoRecs.populateData();
                DiscoRecs.writeLocal({}, guids);
            }
        });
    },

    populateData: function() {
        if (datastore.addons !== undefined && datastore.addons.length) {
            var addon_item = template('<li class="panel">' +
                '<a href="{url}" target="_self">' +
                '<img src="{icon}" width="32" height="32">' +
                '<h3>{name}</h3>' +
                '<p class="desc">{summary}</p>' +
                '</a></li>');
            $.each(datastore.addons, function(i, addon) {
                var str = addon_item({
                    url: addon.learnmore,
                    icon: addon.icon,
                    name: addon.name,
                    summary: addon.summary != null ? addon.summary : ""
                });
                $("#recs .slider").append(str);
            });
            $("#recs .gallery").fadeIn("slow").addClass("js").jCarouselLite({
                btnNext: "#recs .nav-next a",
                btnPrev: "#recs .nav-prev a",
                scroll: 3,
                circular: false
            });
            $("#recs #nav-recs").fadeIn("slow").addClass("js");
            setPanelWidth("pane");
            initTrunc();
        } else {
            var addons_url = $("#more-addons a").attr("href");
            var msg = format(gettext(
                "Sorry, we couldn't find any recommendations for you.<br>" +
                'Please visit the <a href="{0}">add-ons site</a> to ' +
                "find an add-on that's right for you."), [addons_url]);
            $("#recs .gallery").hide();
            $("#recs").append('<div class="msg"><p>' + msg + "</p></div>");
        }
    }

};
