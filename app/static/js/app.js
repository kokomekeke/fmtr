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

    if($('input[name="export"]').length){
        let button = $('input[name="export"]').closest('form').find('button.export');

        $('input[name="export"]').on('change', function(){
            let selectedNum = $('input[name="export"]:checked').length;

            if(selectedNum > 0){
                button.html(button.data('label-selected'));
            }else{
                button.html(button.data('label-all'));
            }
        })
    }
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

function pad(value, length, char) {
    char = char || '0';
    value = value + '';
    return value.length >= length ? value : new Array(length - value.length + 1).join(char) + value;
}

function formatDate(date) {
    let
        Y = date.getFullYear(),
        m = pad(date.getMonth() + 1, 2),
        d = pad(date.getDate(), 2),
        H = pad(date.getHours(), 2),
        i = pad(date.getMinutes(), 2),
        s = pad(date.getSeconds(), 2)
    ;

    return Y + '-' + m + '-' + d + ' ' + H + ':' + i + ':' + s;
}

function capitalize(string) {
    return string.charAt(0).toUpperCase() + string.slice(1);
}