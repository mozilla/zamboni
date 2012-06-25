// Hijack "Admin / Editor Log in" context menuitem.
$('#admin-login').click(function() {
    window.location = $(this).attr('data-url');
});


// Recaptcha
var RecaptchaOptions = { theme : 'custom' };

$('#recaptcha_different').click(function(e) {
    e.preventDefault();
    Recaptcha.reload();
});

$('#recaptcha_audio_button').click(function(e) {
    e.preventDefault();
    Recaptcha.switch_type('audio');
    $('#recaptcha_image_container').css('display', 'none');
    $('#recaptcha_audio_container').css('display', 'inline');
});

$('#recaptcha_image_button').click(function(e) {
    e.preventDefault();
    Recaptcha.switch_type('image');
    $('#recaptcha_image_container').css('display', 'inline');
    $('#recaptcha_audio_container').css('display', 'none');
});

$('#recaptcha-help').click(function(e) {
    e.preventDefault();
    Recaptcha.showhelp();
});
