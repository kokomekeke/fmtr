const socket = io.connect('http://' + document.domain + ':' + location.port);

socket.on('is_working', function (data) {
    /* Handled by fmeter-clock-element */
    dispatchEvent(
        new CustomEvent("system_clock_updated",
            { compose: true,
              bubbles: true,
              detail: {
                system_clock: data.system_clock
              }
            }
        )
    );

    /* Handled by fmeter-home-view */
    dispatchEvent(
        new CustomEvent("is_working",
            { compose: true,
              bubbles: true,
              detail: {
                devices: data.devices,
                instruments: data.instruments
              }
            }
        )
    );

    /* Handled by fmeter-eq_statenavbar */
    dispatchEvent(
        new CustomEvent("equipments_updated",
            { compose: true,
                bubbles: true,
                detail: {
                    equipments: data.equipments
                }
            }
        )
    );

    dispatchEvent(
        new CustomEvent("logged_in_users_updated",
            { compose: true,
              bubbles: true,
              detail: {
                users: data.logged_in_users
              }
            }
        )
    );
});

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
        sideBySide: true,
        locale: 'hu'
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


$( document ).ready(function() {
    window.readonly_on_load = $("[readonly*='readonly']")
})

window.addEventListener('current_meas_state_changed', function (e) {
    let inputs_to_disable = $('#dashboard, #base_properties')
                            .find('input, textarea, button, select')
                            .not(readonly_on_load);

    if (e.detail.job_running){
        inputs_to_disable.attr('readonly', 'readonly');

        $('#saveMeasurementButton').prop('disabled', true);
    } else {
        inputs_to_disable.removeAttr('readonly', 'readonly');
        $('#saveMeasurementButton').prop('disabled', false);
    }

    try {
        $('#measureIndexView')[0].updateResults();
    } catch (err) {
        console.warn(err);
    }

    console.log('current_meas_state_changed');
});

