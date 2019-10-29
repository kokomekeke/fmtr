$(function() {

    $( window ).on('resize', function() {
        moveFormButton();
    
    });

    moveFormButton();

    /* ezres csoportositas - i#746 TODO: fake text field integrálása a WTFORMS field template-be */
    $('.000-cleavejs').each( function () {
        var cleave = new Cleave(this, {
            delimiter: " ",
            numeral: true,
            numeralThousandsGroupStyle: 'thousand'
        });

        /* load original value from ssr */
        cleave.setRawValue($(this).next().val());

        /* attach listener, and update the actual hidden input that we use */
        $(this).on('input', function() {
            $(this).next().val(cleave.getRawValue());
        })
    });
});

function moveFormButton() {
    if ($( window ).width() < 768 ){
        $('#form-buttons').prependTo('#form-buttons-bottom');
    }else{
        $('#form-buttons').prependTo('#form-buttons-top');
    }
}
