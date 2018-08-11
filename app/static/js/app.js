let socket = io.connect('http://' + document.domain + ':' + location.port);


$( document ).ready(function() {
    $(function(){
    $.getJSON($SCRIPT_ROOT + '/get_version', function (data) {
        $("#version").html("Verzió: "+data["version"]+"<br>"+"Frissítve : "+ data["time"]+"\n")
    });
});

});


function renderGPIBStatusTemplate(id, stateCode){
    let lookup = {
        0: {
            text: 'nem elérhető',
            icon: 'transfer',
            color: 'text-danger'
        },
        1: {
            text: 'elérhető',
            icon: 'transfer',
            color: 'text-success'
        },
        3: {
            text: 'VISA',
            icon: 'glyphicon glyphicon-play-circle',
            color: 'text-info'
        }
    }
    let current = lookup[stateCode];
    return `<label>
                ETH GPIB ${id}: <span class="glyphicon glyphicon-${current.icon} ${current.color}">
                                        ${current.text}
                                    </span>
            </label>`;    
}

$(function() {
    var init = function() {
        $.getJSON($SCRIPT_ROOT + '/get_is_working', function (data) {
              let measures = data.measure_dict
              console.log(measures)
              var len = Object.keys(measures).length;
              var measurementList = [];
              for (i = 0; i < len; i++) {

                        ($("#table-row")).append("<td id=" + Object.keys(measures)[i].toString().replace(/ /g,"_") + ">" +Object.keys(measures)[i]+"</td>");

              }
              for (i = 0; i < len; i++) {

                        ($("#table-row_2")).append("<td id="+Object.keys(measures)[i].toString().replace(/ /g,"_")+"_status" +">"+"</td>");
                        measurementList.push(Object.keys(measures)[i]);

              }
              console.debug('Observe measurement statuses:', measurementList);

              /* RENDSZERIDŐ FRISSITÉSE SZERVEROLDALRÓL */
              $("#date").html("Rendszeridő : "+data.sys_time);

    });
  }
  init();
  setInterval(function () {
////          console.log("lol")
//          $.getJSON($SCRIPT_ROOT + '/station_controller_state', function (data) {
//            console.debug('Station Controller State', data);
//            $("#stationControllerStateInidicatorLabel").text(data.message);
//            $("#stationControllerStateInidicatorLabel").attr('class', 'status-' + data.state);
//            $("#stationControllerStateInidicator").attr('class', 'status-' + data.state);
//          });
//
//
          $.getJSON($SCRIPT_ROOT + '/get_is_working', function (data) {
            
              /* RENDSZERIDŐ FRISSITÉSE SZERVEROLDALRÓL */
              $("#date").html("Rendszeridő : "+data.sys_time);
              $("#eth_gpib_status_1").html(renderGPIBStatusTemplate(1, data.eth_gpib_status_1));
              $("#eth_gpib_status_2").html(renderGPIBStatusTemplate(2, data.eth_gpib_status_2));

////              console.log(data)
              $.each(data.measure_dict, function (key, value) {
                  if (value == true ) {


                      ($(("#"+key+"_status").toString().replace(/ /g,"_"))).html("<img class=\"rotate\" width=15px height=15px src='data:image/svg+xml;charset=US-ASCII,%3C%3Fxml version%3D\"1.0\" encoding%3D\"utf-8\"%3F%3E%0D%0A%3C!-- Generator%3A Adobe Illustrator 16.0.0%2C SVG Export Plug-In . SVG Version%3A 6.00 Build 0)  --%3E%0D%0A%3C!DOCTYPE svg PUBLIC \"-//W3C//DTD SVG 1.1//EN\" \"http%3A//www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd\"%3E%0D%0A%3Csvg version%3D\"1.1\" id%3D\"Layer_1\" xmlns%3D\"http%3A//www.w3.org/2000/svg\" xmlns%3Axlink%3D\"http%3A//www.w3.org/1999/xlink\" x%3D\"0px\" y%3D\"0px\"%0D%0A%09 width%3D\"32px\" height%3D\"32px\" viewBox%3D\"0 0 32 32\" enable-background%3D\"new 0 0 32 32\" xml%3Aspace%3D\"preserve\"%3E%0D%0A%3Cg id%3D\"settings\"%3E%0D%0A%09%3Cpath fill%3D\"%23333333\" d%3D\"M30.391%2C12.68l-3.064-0.614c-0.154-0.443-0.336-0.873-0.537-1.289l1.736-2.604%0D%0A%09%09c0.529-0.793%2C0.424-1.85-0.25-2.523l-1.924-1.924c-0.387-0.387-0.898-0.586-1.416-0.586c-0.383%2C0-0.77%2C0.11-1.107%2C0.336%0D%0A%09%09l-2.604%2C1.735c-0.418-0.202-0.848-0.382-1.291-0.536L19.32%2C1.61c-0.186-0.936-1.008-1.608-1.961-1.608h-2.72%0D%0A%09%09c-0.953%2C0-1.774%2C0.673-1.961%2C1.608l-0.614%2C3.065c-0.443%2C0.154-0.873%2C0.335-1.289%2C0.536L8.172%2C3.476%0D%0A%09%09C7.833%2C3.25%2C7.447%2C3.14%2C7.063%2C3.14c-0.517%2C0-1.028%2C0.199-1.415%2C0.586L3.725%2C5.65c-0.674%2C0.674-0.779%2C1.73-0.25%2C2.523l1.735%2C2.604%0D%0A%09%09c-0.202%2C0.417-0.382%2C0.847-0.536%2C1.29L1.608%2C12.68C0.673%2C12.867%2C0%2C13.688%2C0%2C14.641v2.72c0%2C0.953%2C0.673%2C1.775%2C1.608%2C1.961%0D%0A%09%09l3.065%2C0.615c0.154%2C0.443%2C0.335%2C0.873%2C0.536%2C1.289L3.475%2C23.83c-0.529%2C0.793-0.424%2C1.85%2C0.25%2C2.523l1.924%2C1.924%0D%0A%09%09c0.387%2C0.387%2C0.898%2C0.586%2C1.415%2C0.586c0.384%2C0%2C0.771-0.111%2C1.108-0.336l2.604-1.736c0.417%2C0.203%2C0.847%2C0.383%2C1.29%2C0.537%0D%0A%09%09l0.613%2C3.064c0.187%2C0.936%2C1.008%2C1.609%2C1.961%2C1.609h2.72c0.953%2C0%2C1.775-0.674%2C1.961-1.609l0.615-3.064%0D%0A%09%09c0.443-0.154%2C0.873-0.336%2C1.289-0.537l2.604%2C1.736c0.338%2C0.225%2C0.725%2C0.336%2C1.107%2C0.336c0.518%2C0%2C1.029-0.199%2C1.416-0.586%0D%0A%09%09l1.924-1.924c0.674-0.674%2C0.779-1.73%2C0.25-2.523l-1.736-2.604c0.203-0.418%2C0.383-0.848%2C0.537-1.291l3.064-0.613%0D%0A%09%09C31.326%2C19.137%2C32%2C18.314%2C32%2C17.361v-2.72C32%2C13.688%2C31.326%2C12.867%2C30.391%2C12.68z M26.934%2C17.975%0D%0A%09%09c-0.695%2C0.139-1.264%2C0.635-1.496%2C1.305c-0.129%2C0.369-0.279%2C0.727-0.447%2C1.074c-0.311%2C0.639-0.258%2C1.393%2C0.135%2C1.982l1.736%2C2.604%0D%0A%09%09l-1.924%2C1.924l-2.604-1.736c-0.334-0.223-0.721-0.336-1.109-0.336c-0.297%2C0-0.596%2C0.066-0.871%2C0.199%0D%0A%09%09c-0.348%2C0.168-0.705%2C0.32-1.076%2C0.449c-0.668%2C0.232-1.164%2C0.801-1.303%2C1.496l-0.615%2C3.066h-2.72l-0.613-3.066%0D%0A%09%09c-0.139-0.695-0.635-1.264-1.304-1.496c-0.369-0.129-0.728-0.279-1.075-0.447c-0.276-0.135-0.574-0.201-0.872-0.201%0D%0A%09%09c-0.389%2C0-0.775%2C0.113-1.109%2C0.336l-2.604%2C1.736l-1.924-1.924l1.735-2.604c0.393-0.59%2C0.444-1.344%2C0.137-1.98%0D%0A%09%09c-0.168-0.348-0.319-0.705-0.448-1.076c-0.232-0.668-0.802-1.164-1.496-1.303l-3.065-0.615L2%2C14.641l3.066-0.613%0D%0A%09%09c0.694-0.139%2C1.264-0.635%2C1.496-1.304c0.129-0.369%2C0.278-0.728%2C0.447-1.075c0.31-0.638%2C0.258-1.392-0.136-1.981L5.139%2C7.064%0D%0A%09%09L7.062%2C5.14l2.604%2C1.735C10%2C7.098%2C10.387%2C7.211%2C10.775%2C7.211c0.297%2C0%2C0.595-0.066%2C0.871-0.199c0.347-0.168%2C0.705-0.319%2C1.075-0.448%0D%0A%09%09c0.669-0.232%2C1.165-0.802%2C1.304-1.496l0.614-3.065l2.72-0.001l0.613%2C3.066c0.139%2C0.694%2C0.635%2C1.264%2C1.305%2C1.496%0D%0A%09%09c0.369%2C0.129%2C0.727%2C0.278%2C1.074%2C0.447c0.277%2C0.134%2C0.574%2C0.2%2C0.873%2C0.2c0.389%2C0%2C0.775-0.113%2C1.109-0.336l2.604-1.735l1.924%2C1.924%0D%0A%09%09l-1.736%2C2.604c-0.393%2C0.59-0.443%2C1.343-0.137%2C1.98c0.168%2C0.347%2C0.32%2C0.705%2C0.449%2C1.075c0.232%2C0.669%2C0.801%2C1.165%2C1.496%2C1.304%0D%0A%09%09l3.064%2C0.614L30%2C17.361L26.934%2C17.975z\"/%3E%0D%0A%09%3Cpath fill%3D\"%23333333\" d%3D\"M16%2C9.001c-3.865%2C0-7%2C3.135-7%2C7c0%2C3.866%2C3.135%2C7%2C7%2C7s7-3.135%2C7-7C23%2C12.136%2C19.865%2C9.001%2C16%2C9.001z%0D%0A%09%09 M16%2C22.127c-3.382%2C0-6.125-2.744-6.125-6.125c0-3.382%2C2.743-6.125%2C6.125-6.125c3.381%2C0%2C6.125%2C2.743%2C6.125%2C6.125%0D%0A%09%09C22.125%2C19.383%2C19.381%2C22.127%2C16%2C22.127z\"/%3E%0D%0A%09%3Cpath fill%3D\"%23333333\" d%3D\"M16%2C12.001c-2.21%2C0-4%2C1.79-4%2C4c0%2C2.209%2C1.79%2C4%2C4%2C4c2.209%2C0%2C4-1.791%2C4-4C20%2C13.792%2C18.209%2C12.001%2C16%2C12.001z%0D%0A%09%09 M16%2C19.002c-1.656%2C0-3-1.344-3-3c0-1.656%2C1.344-3%2C3-3s3%2C1.344%2C3%2C3C19%2C17.658%2C17.656%2C19.002%2C16%2C19.002z\"/%3E%0D%0A%3C/g%3E%0D%0A%3C/svg%3E%0D%0A '>");

                  }
                  else{
                  ($(("#"+key+"_status").toString().replace(/ /g,"_"))).html("- - -");

                  }
              })

              });

//          })

      }, 1500)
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
                            .not(readonly_on_load)


    if (e.detail.job_running){
        inputs_to_disable.attr('readonly', 'readonly')
        //$('#base_properties').css('color', 'red');
        $('#base_properties').css('background', 'grey');
        $('#dashboard').css('background', 'grey');
        $('#saveMeasurementButton').prop('disabled', true);


    } else {
        inputs_to_disable.removeAttr('readonly', 'readonly')
        $('#base_properties').css('background', 'grey');
        $('#dashboard').css('background', 'grey');
        $('#saveMeasurementButton').prop('disabled', false);


    }



    console.log('current_meas_state_changed');
});


window.addEventListener('current_meas_state_changed', function (e) {
    let inputs_to_alert_over = $('#dashboard, #base_properties')
                            .find('input, textarea, button, select')
                            .not(readonly_on_load)


    if (e.detail.alert_state_over){
        inputs_to_alert_over.attr('readonly', 'readonly')

        $('#base_properties').css('background', 'red');
        $('#dashboard').css('background', 'red');
    } /*else {
        inputs_to_alert_over.removeAttr('readonly', 'readonly')

        $('#base_properties').css('background', 'grey');
        $('#dashboard').css('background', 'grey');
    }
    */

    console.log('current_meas_state_changed');
});

window.addEventListener('current_meas_state_changed', function (e) {
    let inputs_to_alert_under = $('#dashboard, #base_properties')
                            .find('input, textarea, button, select')
                            .not(readonly_on_load)


    if (e.detail.alert_state_under){
        inputs_to_alert_under.attr('readonly', 'readonly')

        $('#base_properties').css('background', 'yellow');
        $('#dashboard').css('background', 'yellow');
    } /*else {
        inputs_to_alert_under.removeAttr('readonly', 'readonly')

        $('#base_properties').css('background', 'grey');
        $('#dashboard').css('background', 'grey');
    }
    */

    console.log('current_meas_state_changed');
});

window.addEventListener('current_meas_state_changed', function (e) {
    let inputs_to_alert_normal = $('#dashboard, #base_properties')
                            .find('input, textarea, button, select')
                            .not(readonly_on_load)


    if (e.detail.alert_state_normal){
        inputs_to_alert_normal.attr('readonly', 'readonly')

        $('#base_properties').css('background', 'grey');
        $('#dashboard').css('background', 'grey');
    } /*else {
        inputs_to_alert_normal.removeAttr('readonly', 'readonly')

        $('#base_properties').css('background', 'grey');
        $('#dashboard').css('background', 'grey');
    }
    */

    console.log('current_meas_state_changed');
});
