var current_line_index = 0;
var max_curve_num = 3;
var interpolation_choose = 0;


const general_chartable = {
    default_options: {
        type: 'line',
        data: {
            datasets: [{
                label: 'dBuV/m',
                title: 'Hz',
                fill: false,
                lineTension: 0,
                pointRadius: 0,
                pointBorderWidth: 0,
                borderWidth: 1,
                pointBorderColor: 'transparent',
                pointBackgroundColor: 'transparent',
                borderColor: 'rgba(0, 76, 153, 0.9)',
                data: [70, 80],
            }]
        },
        options: {
            /* Elrontja a modositas elotti markerek pos.
               TODO: Egyszer majd ezt visszarakni...        */
            /* devicePixelRatio: 4, */
            tooltips: {
                intersect: false,
                enabled: true,
                mode: 'nearest',
                callbacks: {

                    title: function (tooltipItems, data) {
                        return tooltipItems[0].xLabel.toFixed(3) + ' Hz';
                    },
                    label: function (tooltipItem, data) {
                        return tooltipItem.yLabel + ' dBuV/m';
                    }
                }
            },
            title: {
                display: true,
                text: ''
            },
            legend: {display: false},
            animation: {
                duration: 0
            },
            plugins: {
                datalabels: {
                    formatter: function (data) {
                        return (null);
                    }
                }
            },
            scales: {
                yAxes: [{
                    scaleLabel: {
                        display: true,
                        labelString: 'dBuV/m'
                    },
                }],
                xAxes: [{
                    type: 'linear',
                    ticks: {
                        autoSkip: true,
                        maxTicksLimit: 20,
                        callback: function (value, index, values) {
                            return formatHertz(value);
                        }
                    }
                }]
            }
        }
    },

    charts: {},

    getCanvasContext(selector) {
        return document.getElementById(selector).getContext('2d');
    },

    createChart(context, options) {
        var instance = null;
        var self = this;
        options.plugins = options.plugins ? options.plugins : [];

        //setting the background to white
        options.plugins.push({
            beforeDraw: function (chartInstance) {
                var ctx = chartInstance.chart.ctx;
                ctx.fillStyle = "white";
                ctx.fillRect(
                    0,
                    0,
                    chartInstance.chart.width,
                    chartInstance.chart.height
                );
            }
        });

        // create a new chart
        instance = new Chart(context, options);

        // initialize marker
        instance.marker = {
            // pointer
            pointer: {
                x: 0,
                y: 0
            },

            // data
            data: {
                index: 0,

                selected: false,

                text: null,
                title: null,
                label: null,


                box: {
                    selected: false,
                    x: 0,
                    y: 0,
                    offsetX: 0,
                    offsetY: 0,
                    width: 0,
                    height: 0
                }
            },

            dragAndDrop: {
                active: false,
                lastSelectedBoxIndex: null,
                startPosition: {
                    x: 0,
                    y: 0
                }
            },

            // points
            points: [],

            // convert X to percent
            convertXToPercent: function (value) {
                return ((100.0 * value) / instance.canvas.width);
            }, // convertXToPercent

            // convert Y to percent
            convertYToPercent: function (value) {
                return ((100.0 * value) / instance.canvas.height);
            }, // convertYToPercent

            // convert percent to X
            convertPercentToX: function (value) {
                return ((value * instance.canvas.width) / 100.0);
            }, // convertPercentToX

            // convert percent to Y
            convertPercentToY: function (value) {
                return ((value * instance.canvas.height) / 100.0);
            }, // convertPercentToY

            // return true if pointer is in box
            pointerIsInBox: function (box) {
                var boxX = instance.marker.convertPercentToX(box.x);
                var boxY = instance.marker.convertPercentToY(box.y);
                var pointerX = instance.marker.convertPercentToX(instance.marker.pointer.x);
                var pointerY = instance.marker.convertPercentToY(instance.marker.pointer.y);

                return ((pointerX > boxX) && (pointerX < (boxX + box.width)) && (pointerY > boxY) && (pointerY < (boxY + box.height)));
            }, // pointerIsInBox

            // mouse down event handler TODO modify
            //TODO trying to useing the modified index
            onMouseDownHandler: function (event) {
                var modyfied_index = (instance.marker.data.index * max_curve_num) + current_line_index;


                if (instance.marker.dragAndDrop.lastSelectedBoxIndex == null) {

                    if (instance.marker.points[modyfied_index] == null) {
                        //TODO put set button int

                        function alertMarker(t) {

                            //for position request tooltip
                            //position_x=instance.marker.pointer.x;
                            //position_y=instance.marker.pointer.y;
                            //var position = element.tooltipPosition();

                            //console.log('MARKER X and Y pos BOX confirm:'+JSON.stringify(position_x)+','+JSON.stringify(position_y));
                            //var position_tooltip=instance.options.tooltips.callbacks.label(tooltipItems[0], data)


                            //console.log('ALERT box tooltip global pos:'+JSON.stringify(global_label_pos));
                            console.log('ALERT box tooltip Xval:' + JSON.stringify(instance.marker.data.box.x));
                            console.log('ALERT box tooltip Yval:' + JSON.stringify(instance.marker.data.box.y));

                            //console.log('ALERT box pointer:'+JSON.stringify(instance.marker.pointer));
                            console.log('MARKER X position in px:' + JSON.stringify(instance.marker.convertPercentToX(instance.marker.data.box.x)));
                            console.log('MARKER Y position: in px' + JSON.stringify(instance.marker.convertPercentToY(instance.marker.data.box.y)));

                            //console.log('MARKER Y position:'+JSON.stringify(position_y));


                            position_x = (instance.marker.convertPercentToX(instance.marker.data.box.x));
                            position_y = (instance.marker.convertPercentToY(instance.marker.data.box.y));


                            // position_x=((instance.marker.data.box.x));
                            //position_y=((instance.marker.data.box.y));
                            $('#boxMX').remove();
                            //var canvas = document.getElementById('narda_chart');
                            //var width = canvas.width;
                            //var height = canvas.height;
                            var doc_width = document.body.clientWidth;
                            var doc_height = document.body.clientHeight;
                            //var y_offs=document.getElementById("narda_chart").offsetTop;
                            //var x_offs=document.getElementById("narda_chart").offsetLeft;
                            var col_height = $(".col-sm-6").height();
                            var form_height = $(".form").height();

                            var y_offs = Number(document.getElementById("form").offsetTop) + Number(col_height);
                            var x_offs = document.getElementById("form").offsetLeft;

                            //console.log('////current WIDTHHHHHHHHHHHHHH'+Number(width));
                            //console.log('////current HEIGHT'+Number(height));
                            //console.log('////current body WIDTHHHHHHHHHHHHHH'+Number(doc_width));
                            //console.log('////current body HEIGHT'+Number(doc_height));
                            //console.log('////current body X offs'+Number(x_offs));
                            //console.log('////current body Y offs'+Number(y_offs));

                            //y_offs=instance.marker.convertPercentToY(y_offs);
                            //x_offs=instance.marker.convertPercentToX(x_offs);

                            position_x = Number(position_x) + Number();
                            $("<style type='text/css'>#boxMX{display:none;background: #333;padding: 10px;border: 2px solid #ddd;float: left;font-size: 1.2em;position: absolute;top: 1%; left: 1%;z-index: 99999;box-shadow: 0px 0px 20px #999; -moz-box-shadow: 0px 0px 20px #999; -webkit-box-shadow: 0px 0px 20px #999; border-radius:6px 6px 6px 6px; -moz-border-radius: 6px; -webkit-border-radius: 6px; font:13px Arial, Helvetica, sans-serif; padding:6px 6px 4px;width:100px; color: white;}</style>").appendTo("form");
                            //TODO request the chart position suit the pos y and x
                            $("form").append($("<div id='boxMX'><p class='msgMX'></p></div>"));
                            $('.msgMX').text(t);
                            var popMargTop = ($('#boxMX').height() + 24) / 2,
                                popMargLeft = ($('#boxMX').width() + 24) / 2;
                            $('#boxMX').css({'margin-top': -popMargTop, 'margin-left': -popMargLeft}).fadeIn(200);
                            //TODO positioning as box on chart
                            position_y = Number(position_y) + Number(y_offs);
                            position_x = Number(position_x) + Number(x_offs);
                            $("#boxMX").css({
                                display: true,
                                top: position_y + "px",
                                left: position_x + "px"
                            });
                            $("#boxMX").append($("<button id='accept' class='msgMX' >Igen</button>"));
                            $("#accept").css('color', 'green');
                            $("#accept").css({width: '80px', height: '20'});
                            $("#boxMX").append($("<button id='deny' class='msgMX'>Mégse</button>"));
                            $("#deny").css('color', 'red');
                            $("#deny").css({width: '80px', height: '20'});
                            $("#accept").click(function () {
                                instance.marker.points[modyfied_index] = instance.marker.data;
                                instance.chart.render(instance.chart);
                                $(this).remove();
                            });
                            $("#deny").click(function () {
                                $(this).remove()
                            });
                            $("#boxMX").click(function () {
                                $("#boxMX").remove()
                            });
                            $("#boxMX").click(function () {
                                $(this).remove()
                            });
                            //$("body").click(function() { $("#boxMX").remove()});
                        };

                        /*
                        ctx.drawImage(
                          img,
                          canvas.width / 2 - img.width / 2,
                          canvas.height / 2 - img.height / 2
                        );
                        */

                        alertMarker('Markert érvényesíti?');
                        /*
                        var marker_set_confirm=window.confirm("Markert fölveszi?");
                      // set marker point
                        if (marker_set_confirm==true) {
                            instance.marker.points[modyfied_index] = instance.marker.data;
                        }
                        */

                        //console.log('SET marker marker setting contignue, wo validate');

                    } else {
                        function alertMarker_delete(t) {

                            //position_x=(instance.marker.convertPercentToX(instance.marker.data.box.x)+150);
                            //position_y=(instance.marker.convertPercentToY(instance.marker.data.box.y))+200;
                            position_x = ((instance.marker.data.box.x) * 0.65) + 15;
                            position_y = ((instance.marker.data.box.y) * 0.8) + 30;
                            position_x = (instance.marker.convertPercentToX(instance.marker.data.box.x));
                            position_y = (instance.marker.convertPercentToY(instance.marker.data.box.y));


                            // position_x=((instance.marker.data.box.x));
                            //position_y=((instance.marker.data.box.y));
                            $('#boxMX').remove();
                            //var canvas = document.getElementById('narda_chart');
                            //var width = canvas.width;
                            //var height = canvas.height;
                            var doc_width = document.body.clientWidth;
                            var doc_height = document.body.clientHeight;
                            //var y_offs=document.getElementById("narda_chart").offsetTop;
                            //var x_offs=document.getElementById("narda_chart").offsetLeft;
                            var col_height = $(".col-sm-6").height();
                            var form_height = $(".form").height();

                            var y_offs = Number(document.getElementById("form").offsetTop) + Number(col_height);
                            var x_offs = document.getElementById("form").offsetLeft;


                            position_x = Number(position_x) + Number()
                            $("<style type='text/css'>#boxMX{display:none;background: #333;padding: 10px;border: 2px solid #ddd;float: left;font-size: 1.2em;position: absolute;top: 1%; left: 1%;z-index: 99999;box-shadow: 0px 0px 20px #999; -moz-box-shadow: 0px 0px 20px #999; -webkit-box-shadow: 0px 0px 20px #999; border-radius:6px 6px 6px 6px; -moz-border-radius: 6px; -webkit-border-radius: 6px; font:13px Arial, Helvetica, sans-serif; padding:6px 6px 4px;width:100px; color: white;}</style>").appendTo("body");
                            //TODO request the chart position suit the pos y and x
                            $("body").append($("<div id='boxMX'><p class='msgMX'></p></div>"));
                            $('.msgMX').text(t);
                            var popMargTop = ($('#boxMX').height() + 24) / 2,
                                popMargLeft = ($('#boxMX').width() + 24) / 2;
                            $('#boxMX').css({'margin-top': -popMargTop, 'margin-left': -popMargLeft}).fadeIn(200);
                            //TODO positioning as box on chart
                            position_y = Number(position_y) + Number(y_offs);
                            position_x = Number(position_x) + Number(x_offs);
                            $("#boxMX").css({
                                display: true,
                                top: position_y + "px",
                                left: position_x + "px"
                            });

                            $("#boxMX").append($("<button id='accept' class='msgMX'>Igen</button>"));
                            $("#accept").css('color', 'green');
                            $("#accept").css({width: '80px', height: '20'});
                            $("#boxMX").append($("<button id='deny' class='msgMX'>Mégse</button>"));
                            $("#deny").css('color', 'red');
                            $("#deny").css({width: '80px', height: '20'});
                            $("#accept").click(function () {
                                delete instance.marker.points[modyfied_index];
                                instance.chart.render(instance.chart);
                                $(this).remove();
                            });
                            $("#deny").click(function () {
                                $(this).remove()
                            });
                            $("#boxMX").click(function () {
                                $("#boxMX").remove()
                            });
                            $("#boxMX").click(function () {
                                $(this).remove()
                            });
                            //$("body").click(function() { $("#boxMX").remove()});
                        };
                        // clear marker point
                        //console.log('DELETE marker');

                        alertMarker_delete('Markert törli?');

                    }
                } else {
                    // start "drag and drop"
                    instance.marker.dragAndDrop.active = true;
                    // set "drag and drop" start position

                    instance.marker.dragAndDrop.startPosition.x = event.layerX;
                    instance.marker.dragAndDrop.startPosition.y = event.layerY;
                }

                //console.log('Add new marker', instance.marker.points);
                if (instance.measureResultId) {
                    $.ajax({
                        type: "POST",
                        url: '/markers/' + instance.measureResultId,
                        data: JSON.stringify(instance.marker.points),
                        success: function (response) {
                            //console.log('Markers saved for measure-result:', instance.measureResultId, response);
                        },
                        error: function (response) {
                            //console.log('Error when saving markers', response)
                        },
                        dataType: 'json',
                        contentType: 'application/json'
                    });


                }

                // render markers
                //console.log('RENDER BOX');
                instance.chart.render(instance.chart);

            }, // onMouseDownHandler


            // mouse up event handler TODO modify probably not need for TIME domain measures

            onMouseUpHandler: function (event) {

                if (instance.marker.dragAndDrop.lastSelectedBoxIndex != null) {
                    var point = instance.marker.points[instance.marker.dragAndDrop.lastSelectedBoxIndex];

                    // finalize "drag and drop"
                    point.box.x = instance.marker.convertXToPercent(instance.marker.convertPercentToX(point.box.x) + point.box.offsetX);
                    point.box.offsetX = 0;
                    point.box.y = instance.marker.convertYToPercent(instance.marker.convertPercentToY(point.box.y) + point.box.offsetY);
                    point.box.offsetY = 0;

                    // stop "drag and drop"
                    instance.marker.dragAndDrop.active = false;
                }

                // render markers
                instance.chart.render(instance.chart);
            }, // onMouseUpHandler

            // mouse move event handler TODO modify probably not need for TIME domain measures

            onMouseMoveHandler: function (event) {
                // set pointer position
                instance.marker.pointer = {
                    x: instance.marker.convertXToPercent(event.layerX),
                    y: instance.marker.convertYToPercent(event.layerY),
                };

                if (instance.marker.dragAndDrop.active == true) {
                    var point = instance.marker.points[instance.marker.dragAndDrop.lastSelectedBoxIndex];

                    // perform "drag and drop"
                    point.box.offsetX = instance.marker.convertPercentToX(instance.marker.pointer.x) - instance.marker.dragAndDrop.startPosition.x;
                    point.box.offsetY = instance.marker.convertPercentToY(instance.marker.pointer.y) - instance.marker.dragAndDrop.startPosition.y;
                } else {
                    // update point and box selection

                    instance.marker.dragAndDrop.lastSelectedBoxIndex = null;
                    instance.chart.getDatasetMeta(current_line_index).data.forEach(function (element, index) {
                        if (instance.marker.points[(index * (max_curve_num + 1)) + current_line_index] != null) {
                            var point = instance.marker.points[(index * (max_curve_num + 1)) + current_line_index];

                            // update point selection
                            point.selected = (instance.marker.data.index == (index * (max_curve_num + 1)) + current_line_index);

                            // update box selection
                            point.box.selected = instance.marker.pointerIsInBox(point.box);

                            // set last selected box index
                            if (point.box.selected == true) {
                                instance.marker.dragAndDrop.lastSelectedBoxIndex = (index * (max_curve_num + 1)) + current_line_index;
                            }
                        }
                    });
                }

                // render markers
                instance.chart.render(instance.chart);
            }, // onMouseMoveHandler

            // initialize
            initialize: function () {
                // register plugin afterDatasetsDraw handler
                Chart.plugins.register({
                    afterDatasetsDraw: function (chart, easing) {
                        // render markers
                        instance.marker.render(chart);
                    }
                });

                // create marker toolbar
                var toolbar = "<div class=\"panel-heading text-right\";>" +
                    "<div id=\"marker\" style=\"display: inline; margin: 0px 10px 0px 0px;\">Marker szöveg<input id=\"text\" type=\"text\" style=\"width: 140px; margin-left: 10px;\" value></div>" +
                    "<a href=\"#\" class=\"btn btn-primary btn-xs chart-exporter\" target=\"_blank\">Letöltés képként</a>" +
                    "</div>";
                $("#" + instance.canvas.id).parent().prepend(toolbar);

                // add "download as picture" button handler
                $(".chart-exporter").click(function (event) {
                    var image = instance.toBase64Image('image/jpeg', 1.0);
                    $(this).attr({
                        download: (this.activeResult != null) ? this.activeResult.title : 'download'
                    });
                    event.originalEvent.currentTarget.href = image;
                });

                // add mouse down event handler
                instance.canvas.addEventListener("mousedown", instance.marker.onMouseDownHandler, false);
                // add mouse up event handler
                instance.canvas.addEventListener("mouseup", instance.marker.onMouseUpHandler, false);
                // add mouse move event handler
                instance.canvas.addEventListener("mousemove", instance.marker.onMouseMoveHandler, false);

                // add tooltips after title handler
                instance.options.tooltips.callbacks.afterTitle = function (tooltipItems, data) {
                    var text = $("#marker #text").val();


                    var title = instance.options.tooltips.callbacks.title(tooltipItems, data);
                    var label = instance.options.tooltips.callbacks.label(tooltipItems[0], data);
                    //TODO fft interpolation, más módszerrel kell eldönteni !!!, all line not only data
                    if (interpolation_choose == 1) {
                        //TODO lookup fft interpolation and lookup table
                        var frequency_lookup_fft = {
                            0: 0.50,
                            1: 0.48,
                            2: 0.47,
                            3: 0.45,
                            4: 0.43,
                            5: 0.41,
                            6: 0.40,
                            7: 0.38,
                            8: 0.36,
                            9: 0.35,
                            10: 0.33,
                            11: 0.31,
                            12: 0.29,
                            13: 0.28,
                            14: 0.26,
                            15: 0.24,
                            16: 0.23,
                            17: 0.21,
                            18: 0.19,
                            19: 0.18,
                            20: 0.16,
                            21: 0.14,
                            22: 0.13,
                            23: 0.11,
                            24: 0.1,
                            25: 0.08,
                            26: 0.06,
                            27: 0.05,
                            28: 0.03,
                            29: 0.02,
                            30: 0.0
                        };

                        var level_lookup_fft = {
                            0: 1.42,
                            1: 1.33,
                            2: 1.23,
                            3: 1.14,
                            4: 1.05,
                            5: 0.97,
                            6: 0.89,
                            7: 0.81,
                            8: 0.74,
                            9: 0.67,
                            10: 0.61,
                            11: 0.55,
                            12: 0.49,
                            13: 0.43,
                            14: 0.38,
                            15: 0.33,
                            16: 0.29,
                            17: 0.25,
                            18: 0.21,
                            19: 0.18,
                            20: 0.14,
                            21: 0.12,
                            22: 0.09,
                            23: 0.07,
                            24: 0.05,
                            25: 0.04,
                            26: 0.02,
                            27: 0.01,
                            28: 0.01,
                            29: 0.00,
                            30: 0.00
                        };
                        //TODO perform fft interpolation, we have to calculate the "title" and "label"

                        title = instance.options.tooltips.callbacks.title(tooltipItems, data);
                        label = tooltipItems[0].index;
                        label = data.datasets[0].data[tooltipItems[0].index - 1].x; //.labels[tooltipItems[0].index];
                        var i = 0;
                        var min_diff = 6;
                        var title_pointed = title;
                        //TODO obtain the adjacent points, and values which are important for interp calculation
                        var title_first_max = data.datasets[0].data[tooltipItems[0].index].x;
                        var title_second_left = data.datasets[0].data[tooltipItems[0].index - 1].x;
                        var title_second_right = data.datasets[0].data[tooltipItems[0].index + 1].x;
                        var label_first_max = data.datasets[0].data[tooltipItems[0].index].y;
                        var label_second_left = data.datasets[0].data[tooltipItems[0].index - 1].y;
                        var label_second_right = data.datasets[0].data[tooltipItems[0].index + 1].y;
                        //define the two point where the interpolation should be use, the two point are the pointed and the second highest relative to the pointed point
                        //label represent the voltage
                        //title represent the the frequency
                        var min_diff = 6;
                        var label_second_max;
                        var title_second_max;
                        //obtain the second max level
                        if (label_second_left < label_second_right) {
                            label_second_max = label_second_right;
                            title_second_max = title_second_right;
                        }
                        else {
                            label_second_max = label_second_left;
                            title_second_max = title_second_left;
                        }
                        var i = 0;
                        var interpolation_i = 0;
                        var delta_look_up = 0;
                        var amp_interp_diff;
                        var amp_diff;
                        amp_diff = label_first_max - label_second_max;
                        var frequency_correction = 0;
                        var level_correction = 0;

                        //TODO perform the interpolation
                        while (delta_look_up <= 6) {
                            amp_interp_diff = amp_diff - delta_look_up;
                            if ((Math.abs(amp_interp_diff) <= min_diff)) {
                                min_diff = Math.abs(amp_interp_diff);
                                interpolation_i = i;
                            }
                            delta_look_up = delta_look_up + 0.2;
                            i++;
                        }
                        frequency_correction = frequency_lookup_fft[interpolation_i];
                        level_correction = level_lookup_fft[interpolation_i];

                        if (title_first_max <= title_second_max) {
                            title = title_first_max + frequency_correction;
                        }
                        else {
                            title = (title_first_max - frequency_correction) + ' ' + (data.datasets[0].title); //TODO beégetés kivétele
                        }
                        label = (label_first_max + level_correction) + '  ' + data.datasets[0].label;
                    }


                    // measure width of marker box
                    //TODO make a function from box
                    //TODO the validation box should be extended with validation buttons
                    //TODO OR use css validation box append to js ctx

                    var ctx = instance.chart.ctx;

                    var width = 0;
                    var value = 0;

                    ctx.save();


                    ctx.font = "14px Arial";
                    //this put the marker box into the ui
                    value = instance.chart.ctx.measureText(text).width;
                    if (value > width) {
                        width = value;
                    }

                    ctx.font = "12px Arial";

                    value = instance.chart.ctx.measureText(title).width;
                    if (value > width) {
                        width = value;
                    }
                    value = instance.chart.ctx.measureText(label).width;
                    if (value > width) {
                        width = value;
                    }
                    width = width + 8;

                    ctx.restore();

                    // measure height of marker box
                    var height = 2 * (12 + 2) + 6;
                    if (text.length != 0) {
                        height = height + (14 + 2);
                    }

                    // set data
                    //console.log('drawing marker box///////////////'+JSON.stringify(tooltipItems[0]));

                    instance.marker.data = {

                        index: tooltipItems[0].index,
                        //TODO putting here the set and cancel button
                        text: text,
                        title: title,
                        label: label,

                        box: {
                            x: instance.marker.convertXToPercent(tooltipItems[0].x + 10),
                            y: instance.marker.convertYToPercent(tooltipItems[0].y - 10),
                            offsetX: 0,
                            offsetY: 0,
                            width: width,
                            height: height
                        }
                    };


                };
            }, // initialize

            // render markers all available data curves simultaneously
            render: function () {
                //var data_index=element.tooltipItems[0].datasetIndex;
                var render_index;
                for (render_index = 0; render_index < 1; render_index++) {
                    instance.chart.getDatasetMeta(current_line_index).data.forEach(function (element, index) {
                        if (instance.marker.points[(index * (max_curve_num)) + current_line_index] != null) {
                            var ctx = instance.chart.ctx;
                            var position = element.tooltipPosition();


                            var point = instance.marker.points[(index * (max_curve_num)) + current_line_index];

                            var x = 0;
                            var y = 0;
                            var lineX = 0;
                            var lineY = 0;
                            var marker_x = instance.marker.convertPercentToX(position.xLabel);

                            var marker_y = element.tooltipPosition().y;

                            ctx.save();


                            // draw marker box
                            //TODO the box display should be another function due to simultaneous displaying
                            x = instance.marker.convertPercentToX(point.box.x) + point.box.offsetX;
                            y = instance.marker.convertPercentToY(point.box.y) + point.box.offsetY;

                            //console.log('MARKER X and Y pos:'+JSON.stringify(x)+','+JSON.stringify(y));
                            //console.log('MARKER CURRENT POS:'+JSON.stringify(position));
                            if ((point.selected == true) || (point.box.selected == true)) {

                                ctx.globalAlpha = 0.7;
                            } else {

                                ctx.globalAlpha = 0.5;
                            }
                            ctx.beginPath();
                            ctx.lineWidth = 1;
                            ctx.fillStyle = "#000000";
                            ctx.strokeStyle = "#000000";
                            ctx.moveTo(position.x, marker_y);

                            //console.log('POSITION of LINE:'+JSON.stringify(position.x)+','+JSON.stringify(marker_y)+','+JSON.stringify(position.y));

                            var halfWidth = point.box.width / 2;
                            var halfHeight = point.box.height / 2;

                            lineX = x + halfWidth;
                            if ((lineX - position.x) > halfWidth) {
                                lineX = x;
                            }
                            if ((position.x - lineX) > halfWidth) {
                                lineX = x + point.box.width;
                            }
                            lineY = y + halfHeight;
                            if ((lineY - position.y) > halfHeight) {
                                lineY = y;
                            }
                            if ((position.y - lineY) > halfHeight) {
                                lineY = y + point.box.height;
                            }

                            ctx.lineTo(lineX, lineY);
                            ctx.stroke();
                            ctx.rect(x, y, point.box.width, point.box.height);
                            ctx.fill();

                            // draw marker text
                            ctx.globalAlpha = 1.0;

                            x = instance.marker.convertPercentToX(point.box.x) + point.box.offsetX + 4;
                            y = instance.marker.convertPercentToY(point.box.y) + point.box.offsetY + 3;
                            ctx.fillStyle = "#ffffff";
                            if (point.text != null) {
                                if (point.text.length != 0) {
                                    ctx.font = "14px Arial";
                                    ctx.fillText(point.text, x, y);
                                    y = y + 16;
                                }
                            }
                            ctx.font = "12px Arial";
                            ctx.fillText(self.assembleLabelForX(point), x, y);
                            y = y + 14;

                            ctx.fillText(self.assembleLabelForY(point), x, y);
                            y = y + 14;

                            ctx.restore();
                        }
                    });
                }

                for (render_index = 0; render_index < max_curve_num; render_index++) {
                    instance.chart.getDatasetMeta(render_index).data.forEach(function (element, index) {
                        if (instance.marker.points[(index * (max_curve_num)) + render_index] != null) {
                            var ctx = instance.chart.ctx;
                            var position = element.tooltipPosition();
                            var point = instance.marker.points[(index * (max_curve_num)) + render_index];
                            var x = 0;
                            var y = 0;
                            var lineX = 0;
                            var lineY = 0;
                            var marker_x = instance.marker.convertPercentToX(position.xLabel);
                            var marker_y = element.tooltipPosition().y;


                            ctx.save();

                            // draw marker box
                            //TODO the box display should be another function due to simultaneous displaying
                            x = instance.marker.convertPercentToX(point.box.x) + point.box.offsetX;
                            y = instance.marker.convertPercentToY(point.box.y) + point.box.offsetY;
                            if ((point.selected == true) || (point.box.selected == true)) {

                                ctx.globalAlpha = 0.7;
                            } else {

                                ctx.globalAlpha = 0.5;
                            }
                            ctx.beginPath();
                            ctx.lineWidth = 1;
                            ctx.fillStyle = "#000000";
                            ctx.strokeStyle = "#000000";
                            ctx.moveTo(position.x, marker_y);

                            var halfWidth = point.box.width / 2;
                            var halfHeight = point.box.height / 2;

                            lineX = x + halfWidth;
                            if ((lineX - position.x) > halfWidth) {
                                lineX = x;
                            }
                            if ((position.x - lineX) > halfWidth) {
                                lineX = x + point.box.width;
                            }
                            lineY = y + halfHeight;
                            if ((lineY - position.y) > halfHeight) {
                                lineY = y;
                            }
                            if ((position.y - lineY) > halfHeight) {
                                lineY = y + point.box.height;
                            }

                            ctx.lineTo(lineX, lineY);
                            ctx.stroke();
                            ctx.rect(x, y, point.box.width, point.box.height);
                            ctx.fill();

                            // draw marker text
                            ctx.globalAlpha = 1.0;

                            x = instance.marker.convertPercentToX(point.box.x) + point.box.offsetX + 4;
                            y = instance.marker.convertPercentToY(point.box.y) + point.box.offsetY + 3;
                            ctx.fillStyle = "#ffffff";
                            if (point.text != null) {
                                if (point.text.length != 0) {
                                    ctx.font = "14px Arial";
                                    ctx.fillText(point.text, x, y);
                                    y = y + 16;
                                }
                            }
                            ctx.font = "12px Arial";
                            ctx.fillText(self.assembleLabelForX(point), x, y);
                            y = y + 14;

                            ctx.fillText(self.assembleLabelForY(point), x, y);
                            y = y + 14;

                            ctx.restore();
                        }
                    });
                }

            }, // render

        };

        // initialize marker extension
        instance.marker.initialize();

        return (instance);
    },



    initChart(element, key) {


        console.debug('base_initiable init chart');
        let ctx = this.getCanvasContext(element);
        if (!key) {
            key = 'data';
        }
        this.charts[key] = this.createChart(ctx, this.default_options);
    },

    getChart(key) {
        return this.charts[key];
    },



    setAsHistogram(chart, dataset, bottom_label_values, top_label_values) {
        chart.data = {
            labels: [],//data.data_index_category,
            datasets: [dataset]
        };

        chart.options.scales = {
            xAxes: [
                {
                    //stacked:'false',
                    labelAutoFit: true,
                    scaleLabel: {
                        display: true,
                        labelString: 'Löket [kHz]'
                    },
                    labels: bottom_label_values,
                    id: "x_lower",
                    position: 'bottom',
                    barPercentage: 1,
                    categoryPercentage: 1,
                    display: true,

                    ticks: {
                        //maxTicksLimit: 10,
                        //suggestedMax: 100,
                        beginAtZero: true,
                        //labelOffset: -45

                    }
                },
                {
                    //stacked:'true',
                    offset: 0.333,
                    labelAutoFit: true,
                    scaleLabel: {
                        display: true,
                        labelString: 'MPX teljesítmény [dBr]'
                    },
                    labels: top_label_values, //TODO adding 1 extra value!!!
                    id: "x_upper",
                    position: 'top',
                    barPercentage: 1,
                    categoryPercentage: 1,
                    display: true,
                    gridLines: {
                        display: false
                    },
                    ticks: {
                        maxTicksLimit: 10,
                        //suggestedMax: 100,
                        beginAtZero: true,
                        //labelOffset: 15
                    }
                }
            ],
            yAxes: [{
                //stacked:'true',
                scaleLabel: {
                    display: true,
                    labelString: 'MPX előfordulás'
                },
                //labels: 'Löket [kHz]',
                id: "y_right",
                position: 'right'
            },
                {
                    //stacked:'true',
                    scaleLabel: {
                        display: true,
                        labelString: 'Löket előfordulás'
                    },
                    //labels: 'Löket [kHz]',
                    id: "y_left",
                    position: 'left'
                }]
        }


    },

    setXAxisAsTime: function (options) {
        options.scales.xAxes = [{
            type: "time",
            ticks: {
                autoSkip: true,
                maxTicksLimit: 20
            },
            time: {
                displayFormats: {
                    second: "HH:mm:ss"
                },
                unit: "second"
            }
        }];
    },


    assembleLabelForY: function (point) {
        return point.label;
    },


    assembleLabelForX: function (point) {
        return point.title;
    }

};


const base_initiable = {

    
    
};


const sat_tandberg_initiable = {
    initChart(element, key) {
        console.debug('sat_tandberg_initiable init chart');
        let ctx = this.getCanvasContext(element);

        /*
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' N koordináta';
            }
        };
        */
        /*
        this.default_options.options.tooltips.callbacks={
                    title: function (tooltipItems, data) {
                        return (tooltipItems[0].xLabel);
                    },
                    label: function (tooltipItem, data) {
                        return tooltipItem.yLabel + ' '+data.datasets[2].label +  ' koordináta';
                    }

        };
        */


        this.default_options.options.tooltips.callbacks = {

            title: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            label: function (tooltipItem, data) {
                current_line_index = tooltipItem.datasetIndex; //only those measurement required this which has more than 1 data
                max_curve_num = 4; //each measure define the max markerable
                interpolation_choose = 0;
                let label = data.datasets[tooltipItem.datasetIndex].label;
                //let value = data.datasets[tooltipItem.datasetIndex].data[tooltipItem.index];
                return [label + ':' + tooltipItem.yLabel];
            }

        };


        this.default_options.data.datasets[0].type = 'line';
        general_chartable.setXAxisAsTime(this.default_options.options);

        this.default_options.data.datasets[0].type = 'line';
        this.default_options.data.datasets[0].yAxisID = 'left_axis';


        this.default_options.data.datasets =
            this.default_options.data.datasets.concat(
                [
                    {
                        yAxisID: "right_axis",
                        type: 'line',
                        borderColor: "purple",
                        label: 'CN',
                        fill: false,
                        radius: 0,
                        data: [],
                        xValueType: "dateTime"
                    }, {
                    yAxisID: "right_axis",
                    type: 'line',
                    borderColor: "green",
                    label: 'CN margin',
                    fill: false,
                    radius: 0,
                    data: [],
                    xValueType: "dateTime"
                }, {
                    yAxisID: "right_axis",
                    type: 'line',
                    borderColor: "red",
                    label: 'BER',
                    fill: false,
                    radius: 0,
                    data: [],
                    xValueType: "dateTime"
                }
                ]);


        this.default_options.options.scales.yAxes = [{
            id: "left_axis",
            scaleLabel: {
                display: true,
                labelString: 'Bemeneti jelszint [dBm]'
            },
            position: 'left'

        }, {
            id: "right_axis",
            scaleLabel: {
                display: true,
                labelString: 'CN,CN-margin, BER [dB]'
            },
            position: 'right'
        }];
        delete this.default_options.options.type;
        this.chart = this.createChart(ctx, this.default_options);
    }
};


const narda_initiable = {
    initChart(element, key) {
        console.debug('narda_initiable init chart');
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 0;
        let ctx = this.getCanvasContext(element);
        this.default_options.options.tooltips.callbacks = {
            button: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const occupancy_hp_initiable = {
    initChart(element, key) {
        console.debug('occupancy_hp_initiable init chart');
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 0;
        let ctx = this.getCanvasContext(element);

        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const urh_band_measure_hp_initiable = {
    initChart(element, key) {
        console.debug('urh_band_measure_hp_initiable init chart');
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 0;
        let ctx = this.getCanvasContext(element);
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        this.default_options.data.datasets[0].type = 'line';
        this.default_options.data.datasets =
            this.default_options.data.datasets.concat(
                [{

                    type: 'line',
                    label: 'OBW',
                    fill: true,
                    backgroundColor: 'rgba(228, 122, 15, 0.2)',
                    lineTension: 0,
                    pointRadius: 0,
                    pointBorderWidth: 0,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'transparent',
                    borderColor: 'rgba(228, 122, 15, 0.9)',
                    data: []
                }]);
//        general_chartable.setXAxisAsTime(this.default_options.options);
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const urh_band_measure_hp_tandberg_initiable = {
    initChart(element, key) {
        console.debug('urh_band_measure_hp_tandberg_initiable init chart');
        let ctx = this.getCanvasContext(element);
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        general_chartable.setXAxisAsTime(this.default_options.options);
        this.chart = this.createChart(ctx, this.default_options);
    }
};


const field_strength_esmb_initiable = {
    initChart(element, key) {
        console.debug('esmb_initiable init chart');
        let ctx = this.getCanvasContext(element);
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 0;

        this.default_options.options.tooltips.callbacks = {
            title: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            label: function (tooltipItem, data) {
                let label = data.datasets[tooltipItem.datasetIndex].label;
                //let value = data.datasets[tooltipItem.datasetIndex].data[tooltipItem.index];
                return [label + ':' + tooltipItem.yLabel + ' dBuV/m'];
            }

        };

        this.default_options.data.datasets[0].type = 'line';
        this.default_options.data.datasets[0].label = 'Térerősség';
        this.default_options.options.scales.xAxes = [{

            scaleLabel: {
                display: true,
                labelString: 'Time'
            }
        }];
        general_chartable.setXAxisAsTime(this.default_options.options);

        this.default_options.data.datasets =
            this.default_options.data.datasets.concat(
                [{

                    type: 'line',
                    borderColor: "red",
                    label: 'MAX limit',
                    fill: false,
                    radius: 0,

                    data: [],
                    xValueType: "dateTime"
                }, {
                    type: 'line',
                    borderColor: "yellow",
                    label: 'MIN limit',
                    fill: false,
                    radius: 0,
                    data: [],
                    xValueType: "dateTime"
                }]);
        delete this.default_options.options.type;
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const urh_demodulation_initiable = {
    initChart(element, key) {
        console.debug('urh_demodulation_initiable init chart');
        let ctx = this.getCanvasContext(element);

        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        general_chartable.setXAxisAsTime(this.default_options.options);
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const antenna_rotator_initiable = {
    initChart(element, key) {
        console.debug('antenna_rotator_initiable init chart');
        let ctx = this.getCanvasContext(element);
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        general_chartable.setXAxisAsTime(this.default_options.options);
        this.chart = this.createChart(ctx, this.default_options);
    }
};


const adam_relay_initiable = {
    initChart(element, key) {
        console.debug('adam_relay_initiable init chart');
        let ctx = this.getCanvasContext(element);
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        general_chartable.setXAxisAsTime(this.default_options.options);
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const miki_selector_initiable = {
    initChart(element, key) {
        console.debug('miki_selector_initiable init chart');
        let ctx = this.getCanvasContext(element);
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        general_chartable.setXAxisAsTime(this.default_options.options);
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const esmb_urh_initiable = {
    initChart(element, key) {
        console.debug('esmb_urh_initiable init chart');
        let ctx = this.getCanvasContext(element);
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 0;
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        general_chartable.setXAxisAsTime(this.default_options.options);
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const field_strength_ek_initiable = {
    initChart(element, key) {
        console.debug('field_strength_ek_initiable init chart');

        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 0;
        let ctx = this.getCanvasContext(element);

        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV';
            }
        };
        this.setXAxisAsTime(this.default_options.options);
        this.chart = this.createChart(ctx, this.default_options);
    }
};


const gps_request_initiable = {
    initChart(element, key) {
        console.debug('gps_request_initiable init chart');

        let ctx = this.getCanvasContext(element);

        /*
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' N koordináta';
            }
        };
        */
        /*
        this.default_options.options.tooltips.callbacks={
                    title: function (tooltipItems, data) {
                        return (tooltipItems[0].xLabel);
                    },
                    label: function (tooltipItem, data) {
                        return tooltipItem.yLabel + ' '+data.datasets[2].label +  ' koordináta';
                    }

        };
        */


        this.default_options.options.tooltips.callbacks = {
            title: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            label: function (tooltipItem, data) {
                let label = data.datasets[tooltipItem.datasetIndex].label;
                //let value = data.datasets[tooltipItem.datasetIndex].data[tooltipItem.index];
                return [label + ':' + tooltipItem.yLabel];
            }

        };


        this.default_options.data.datasets[0].type = 'line';
        this.default_options.options.scales.yAxes = [{

            scaleLabel: {
                display: true,
                labelString: 'Fok'
            }
        }];
        this.default_options.options.scales.xAxes = [{

            scaleLabel: {
                display: true,
                labelString: 'Time'
            }
        }];
        general_chartable.setXAxisAsTime(this.default_options.options);

        this.default_options.data.datasets =
            this.default_options.data.datasets.concat(
                [{

                    //type: 'line',
                    label: 'width',
                    fill: false,
                    lineTension: 0,
                    pointRadius: 5,
                    pointBorderWidth: 0,
                    pointHoverRadius: 5,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'rgba(228, 50, 30, 0.9)',
                    backgroundColor: 'rgba(228, 50, 30, 0.9)',
                    data: [],
                    xValueType: "dateTime"
                }, {
                    //type: 'line',
                    label: 'height',
                    fill: false,
                    lineTension: 0,
                    pointRadius: 5,
                    pointBorderWidth: 0,
                    pointHoverRadius: 5,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'rgba(22, 50, 30, 0.9)',
                    backgroundColor: 'rgba(20, 50, 30, 0.9)',
                    data: [],
                    xValueType: "dateTime"
                }]);
        delete this.default_options.options.type;
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const duodem_initiable = {
    initChart(element, key) {
        console.debug('duodem_initiable init chart');

        let ctx = this.getCanvasContext(element);


        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel;
            }
        };


        this.default_options.options.tooltips.callbacks = {
            title: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            //let: label = data.datasets[tooltipItem.datasetIndex].label;

            label: function (tooltipItem, data) {
                current_line_index = tooltipItem.datasetIndex; //only those measurement required this which has more than 1 data
                max_curve_num = 3; //each measure define the max markerable
                interpolation_choose = 0;
                return tooltipItem.yLabel + ' ' + data.datasets[tooltipItem.datasetIndex].label;
            }

        };


        /*
        this.default_options.options.tooltips.callbacks={
                    title: function (tooltipItems, data) {
                        return (tooltipItems[0].xLabel);
                    },
                    label : function(tooltipItem, data) {
                    let label = data.datasets[tooltipItem.datasetIndex].label;
                    //let value = data.datasets[tooltipItem.datasetIndex].data[tooltipItem.index];
                    return [label + ':' + tooltipItem.yLabel];
                    }

        };
        */


        this.default_options.options.scales.xAxes = [{

            scaleLabel: {
                display: true,
                labelString: 'Time'
            }
        }];
        general_chartable.setXAxisAsTime(this.default_options.options);

        this.default_options.data.datasets[0].type = 'line';
        this.default_options.data.datasets[0].yAxisID = 'left_axis';


        this.default_options.data.datasets =
            this.default_options.data.datasets.concat(
                [
                    {
                        yAxisID: "right_axis",
                        type: 'line',
                        borderColor: "purple",
                        label: 'Fast AVG',
                        fill: false,
                        radius: 0,
                        data: [],
                        xValueType: "dateTime"
                    }, {
                    yAxisID: "right_axis",
                    type: 'line',
                    borderColor: "green",
                    label: 'ITU AVG',
                    fill: false,
                    radius: 0,
                    data: [],
                    xValueType: "dateTime"
                }
                ]);


        this.default_options.options.scales.yAxes = [

            {
                id: "left_axis",
                scaleLabel: {
                    display: true,
                    labelString: 'Löket [kHz]'
                },
                position: 'left'

            },
            {

                id: "right_axis",
                scaleLabel: {
                    display: true,
                    labelString: 'Avg szint [dBr]'
                },
                position: 'right'
            }];

        console.log('creat default chart');

        delete this.default_options.options.type;
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const duodem_histogram = {
    initChart(element, key) {
        general_chartable.initChart(element, key);
        console.debug('duodem_initiable init chart');


        //TODO disable all tooltip

        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel;
            }
        };


        this.default_options.options.tooltips.callbacks = {
            title: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            //let: label = data.datasets[tooltipItem.datasetIndex].label;

            label: function (tooltipItem, data) {
                current_line_index = tooltipItem.datasetIndex; //only those measurement required this which has more than 1 data
                max_curve_num = 3; //each measure define the max markerable
                interpolation_choose = 0;
                return tooltipItem.yLabel + ' ' + data.datasets[tooltipItem.datasetIndex].label;
            }

        };


        this.default_options.type = 'bar';

        //delete this.default_options.options.type;
//        this.chart = this.createChart(ctx, this.default_options);
    }
};


const esmb_fft_initiable = {
    initChart(element, key) {
        console.debug('esmb_fft_initiable init chart');
        let ctx = this.getCanvasContext(element);
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 1;
        this.default_options.data.datasets[0].type = 'line';
        this.default_options.data.datasets =
            this.default_options.data.datasets.concat(
                [{

                    type: 'line',
                    borderColor: "red",
                    label: 'MAX limit',
                    fill: false,
                    radius: 0,

                    data: []
                }, {
                    type: 'line',
                    borderColor: "yellow",
                    label: 'MIN limit',
                    fill: false,
                    radius: 0,
                    data: []
                }]);
        delete this.default_options.options.type;
        this.chart = this.createChart(ctx, this.default_options);
    }

};

const esmb_fft_frequency_corr_initiable = {
    initChart(element, key) {
        let ctx = this.getCanvasContext(element);
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 1;
        this.default_options.data.datasets =
            this.default_options.data.datasets.concat(
                [{
                    type: 'line',
                    label: 'OBW',
                    fill: true,
                    backgroundColor: 'rgba(228, 122, 15, 0.2)',
                    lineTension: 0,
                    pointRadius: 0,
                    pointBorderWidth: 0,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'transparent',
                    borderColor: 'rgba(228, 122, 15, 0.9)',
                    data: []
                }, {
                    type: 'line',
                    label: 'Interpolált érték',
                    fill: false,
                    lineTension: 0,
                    pointRadius: 5,
                    pointBorderWidth: 0,
                    pointHoverRadius: 5,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'rgba(228, 50, 30, 0.9)',
                    backgroundColor: 'rgba(228, 50, 30, 0.9)',
                    data: []
                }]);

        console.debug('esmb_fft_frequency_corr_initiable init chart');
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV';
            }
        };

        this.chart = this.createChart(ctx, this.default_options);
    }
};

const fft_frequency_corr_initiable = {
    initChart(element, key) {
        let ctx = this.getCanvasContext(element);
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 1;
        this.default_options.data.datasets[0].type = 'line';
        this.default_options.data.datasets[0].label = 'dBuV';
        this.default_options.data.datasets =
            this.default_options.data.datasets.concat(
                [{
                    type: 'line',
                    label: 'OBW',
                    fill: true,
                    backgroundColor: 'rgba(228, 122, 15, 0.2)',
                    lineTension: 0,
                    pointRadius: 0,
                    pointBorderWidth: 0,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'transparent',
                    borderColor: 'rgba(228, 122, 15, 0.9)',
                    data: []
                }, {
                    type: 'line',
                    label: 'Interpolált érték',
                    fill: false,
                    lineTension: 0,
                    pointRadius: 5,
                    pointBorderWidth: 0,
                    pointHoverRadius: 5,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'rgba(228, 50, 30, 0.9)',
                    backgroundColor: 'rgba(228, 50, 30, 0.9)',
                    data: []
                }]);

        console.debug('fft_frequency_corr_initiable init chart');

        delete this.default_options.options.type;
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const frequency_ek_fft_initiable = {
    initChart(element, key) {
        let ctx = this.getCanvasContext(element);
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 1;
        this.default_options.data.datasets[0].type = 'line';
        this.default_options.data.datasets[0].label = 'dBuV';
        this.default_options.data.datasets =
            this.default_options.data.datasets.concat(
                [{
                    type: 'line',
                    label: 'OBW',
                    fill: true,
                    backgroundColor: 'rgba(228, 122, 15, 0.2)',
                    lineTension: 0,
                    pointRadius: 0,
                    pointBorderWidth: 0,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'transparent',
                    borderColor: 'rgba(228, 122, 15, 0.9)',
                    data: []
                }, {
                    type: 'line',
                    label: 'Interpolált érték',
                    fill: false,
                    lineTension: 0,
                    pointRadius: 5,
                    pointBorderWidth: 0,
                    pointHoverRadius: 5,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'rgba(228, 50, 30, 0.9)',
                    backgroundColor: 'rgba(228, 50, 30, 0.9)',
                    data: []
                }]);

        console.debug('frequency_ek_fft_initiable init chart');
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV';
            }
        };

        delete this.default_options.options.type;
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const field_strength_hp_initiable = {
    initChart(element, key) {
        console.debug('field_strength_hp_initiable init chart');
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 0;
        let ctx = this.getCanvasContext(element);
        delete this.default_options.options.tooltips.callbacks.title;

        general_chartable.setXAxisAsTime(this.default_options.options);
        this.chart = this.createChart(ctx, this.default_options);
    }
};
