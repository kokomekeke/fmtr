let socket = io.connect('http://127.0.0.1:5000');

(function( $ ){
    $.fn.serializeJSON=function() {
        var json = {};
        jQuery.map($(this).serializeArray(), function(n, i){
            json[n['name']] = n['value'];
        });
        return json;
    };
})( jQuery );

$(function() {
    $('.datetimepicker').datetimepicker({
        format: 'YYYY-MM-DD HH:mm:ss',
        sideBySide: true
    });

});

function formatHertz(hertz) {
    value = parseFloat(hertz);
    if (value < 1000) {
        return (Math.round(value * 1000) / 1000) + ' Hz';
    } else if (value < 1000000) {
        return (Math.round(value) / 1000) + ' kHz';
    } else {
        return (Math.round(value / 1000) / 1000) + ' MHz';
    }
}