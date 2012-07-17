// Hijack "Admin / Editor Log in" context menuitem.
$('#admin-login').click(function() {
    window.location = $(this).attr('data-url');
});

// Recaptcha
var RecaptchaOptions = { theme : 'custom' };

var RecaptchaUtils = {
    toggleType: function(event, type) {
        event.preventDefault();
        Recaptcha.switch_type(type);
        $('#recaptcha_image_container').toggle();
        $('#recaptcha_audio_container').toggle();
    }
}

$('.recaptcha_different').click(function(e) {
    e.preventDefault();
    Recaptcha.reload();
});

$('#recaptcha_audio_button').click(function(e) {
    RecaptchaUtils.toggleType(e, 'audio');});

$('#recaptcha_image_button').click(function(e) {
    RecaptchaUtils.toggleType(e, 'image');
});

$('#recaptcha-help').click(function(e) {
    e.preventDefault();
    Recaptcha.showhelp();
});
