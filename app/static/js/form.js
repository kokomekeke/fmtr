$(function() {

    $( window ).on('resize', function() {
        moveFormButton();
    
    });

    moveFormButton();
});

function moveFormButton() {
    if ($( window ).width() < 768 ){
        $('#form-buttons').prependTo('#form-buttons-bottom');
    }else{
        $('#form-buttons').prependTo('#form-buttons-top');
    }
}
