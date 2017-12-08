$(function() {

    $( window ).on('resize', function() {
        moveFormButton();
    
    });

    moveFormButton();
});

function moveFormButton() {
    if ($( window ).width() < 768 ){
        $('#form-buttons').prependTo('#form-buttons-bottom');
        $('#alerts').insertAfter('#alerts-preceding-bottom');
    }else{
        $('#form-buttons').prependTo('#form-buttons-top');
        $('#alerts').insertAfter('#alerts-preceding-top');
    }
}
