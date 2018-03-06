const general_chartable = {
    default_options: {
        type: 'line',

        data: {
            datasets: [{
                label: 'dBuV/m',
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
            tooltips: {
                intersect: false,
                enabled: true,
                mode: 'nearest',
                callbacks: {
                    title: function (tooltipItems, data) {
                        return formatHertz(tooltipItems[0].xLabel);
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
            legend: { display: false },
            animation: {
                duration: 0
            },
	    plugins: {
	      datalabels: {
                formatter: function(data) {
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
    getCanvasContext(selector) {
        return document.getElementById(selector).getContext('2d');
    },
    createChart(context, options){
        var instance = null;

        options.plugins = options.plugins ? options.plugins : [];

        //setting the background to white
        options.plugins.push({
            beforeDraw: function(chartInstance) {
                var ctx = chartInstance.chart.ctx;
                ctx.fillStyle = "white";
                ctx.fillRect(0, 0, chartInstance.chart.width, chartInstance.chart.height);
            }
        });

        // create a new chart
        instance = new Chart(context, options);

        // initialize marker
        instance.marker = {
          // pointer data
          pointer: {
            // index
            index: 0,
            // title
            title: null,
            // label
            label: null
          },
          // points
          points: [],

          // initialize
          initialize: function() {
            // register plugin afterDatasetsDraw handler
            Chart.plugins.register({
              afterDatasetsDraw: function(chart, easing) {
                // render marker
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
            $(".chart-exporter").click(function(event) {
              var image = instance.toBase64Image('image/jpeg', 1.0);
              $(this).attr({ 
                download: (this.activeResult != null) ? this.activeResult.title : 'download' 
              });
              event.originalEvent.currentTarget.href = image;
            });

            // add mouse onclick handler
            document.getElementById(instance.canvas.id).addEventListener("click", function(event) {
              if (instance.marker.points[instance.marker.pointer.index] == null) {
                instance.marker.points[instance.marker.pointer.index] = {
                  title: instance.marker.pointer.title,
                  label: instance.marker.pointer.label,
                  text: $("#marker #text").val()
                };
              } else {
                delete instance.marker.points[instance.marker.pointer.index];
              }

              // render chart
              instance.chart.render();
            }, false);

            // add tooltips after title handler
            instance.options.tooltips.callbacks.afterTitle = function (tooltipItems, data) {
              // set pointer data
              instance.marker.pointer.index = tooltipItems[0].index;
              instance.marker.pointer.title = instance.options.tooltips.callbacks.title(tooltipItems, data);
              instance.marker.pointer.label = instance.options.tooltips.callbacks.label(tooltipItems[0], data);
            };
          }, // initialize

          // render markers
          render: function(chart) {
            chart.getDatasetMeta(0).data.forEach(function(element, index) {
              // draw marker
              if (instance.marker.points[index] != null) {
                var position = element.tooltipPosition();

                chart.ctx.save();
                if (instance.marker.index == index) {
                  chart.ctx.globalAlpha = 1.0;
                } else {
                  chart.ctx.globalAlpha = 0.6;
                }
                chart.ctx.fillStyle = "#a00000";
                chart.ctx.beginPath();
                chart.ctx.arc(position.x, position.y, 5, 0, 2 * Math.PI, false);
                chart.ctx.fill();
                if (instance.marker.index == index) {
                  chart.ctx.lineWidth = 2;
                  chart.ctx.strokeStyle = "#004000";
                  chart.ctx.stroke();
                }
                chart.ctx.globalAlpha = 1.0;
                chart.ctx.font = "14px Arial";
                chart.ctx.fillStyle = "#000000";
                chart.ctx.fillText(instance.marker.points[index].text, position.x + 8, position.y - 12);
                chart.ctx.font = "12px Arial";
                chart.ctx.fillText(instance.marker.points[index].title, position.x + 8, position.y + 2);
                chart.ctx.fillText(instance.marker.points[index].label, position.x + 8, position.y + 14);
                chart.ctx.restore();
              }
            });
          }, // render
        };

        // initialize marker extension
        instance.marker.initialize();
  
        return (instance);
    },
};



const base_initiable = {
    initChart(){
        let ctx = this.getCanvasContext(this.element);
        this.chart = this.createChart(ctx, this.default_options);
    }
};


const sat_tandberg_initiable = {
    initChart(){
        let ctx = this.getCanvasContext(this.element);
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        this.default_options.options.scales.xAxes = [{
            type: 'time',
            ticks: {
                autoSkip: true,
                maxTicksLimit: 20
            }
        }];
        this.chart = this.createChart(ctx, this.default_options);
    }
};


const narda_initiable = {
    initChart(){
        let ctx = this.getCanvasContext(this.element);
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        this.default_options.options.scales.xAxes = [{
            type: 'time',
            ticks: {
                autoSkip: true,
                maxTicksLimit: 20
            }
        }];
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const occupancy_hp_initiable = {
    initChart(){
        let ctx = this.getCanvasContext(this.element);
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        this.default_options.options.scales.xAxes = [{
            type: 'time',
            ticks: {
                autoSkip: true,
                maxTicksLimit: 20
            }
        }];
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const urh_band_measure_hp_initiable = {
    initChart(){
        let ctx = this.getCanvasContext(this.element);
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        this.default_options.options.scales.xAxes = [{
            type: 'time',
            ticks: {
                autoSkip: true,
                maxTicksLimit: 20
            }
        }];
        this.chart = this.createChart(ctx, this.default_options);
    }
};


const field_strength_esmb_initiable = {
    initChart(){
        let ctx = this.getCanvasContext(this.element);
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        this.default_options.options.scales.xAxes = [{
            type: 'time',
            ticks: {
                autoSkip: true,
                maxTicksLimit: 20
            }
        }];
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const adam_relay_initiable = {
    initChart(){
        let ctx = this.getCanvasContext(this.element);
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        this.default_options.options.scales.xAxes = [{
            type: 'time',
            ticks: {
                autoSkip: true,
                maxTicksLimit: 20
            }
        }];
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const miki_selector_initiable = {
    initChart(){
        let ctx = this.getCanvasContext(this.element);
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        this.default_options.options.scales.xAxes = [{
            type: 'time',
            ticks: {
                autoSkip: true,
                maxTicksLimit: 20
            }
        }];
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const esmb_urh_initiable = {
    initChart(){
        let ctx = this.getCanvasContext(this.element);
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        this.default_options.options.scales.xAxes = [{
            type: 'time',
            ticks: {
                autoSkip: true,
                maxTicksLimit: 20
            }
        }];
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const field_strength_ek_initiable = {
    initChart(){
        let ctx = this.getCanvasContext(this.element);
        this.default_options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        this.default_options.options.scales.xAxes = [{
            type: 'time',
            ticks: {
                autoSkip: true,
                maxTicksLimit: 20
            }
        }];
        this.chart = this.createChart(ctx, this.default_options);
    }
};



const gps_request_initiable = {
    initChart() {
        let ctx = this.getCanvasContext(this.element);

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
        this.default_options.options.scales.xAxes = [{
            type: 'time',
            ticks: {
                autoSkip: true,
                maxTicksLimit: 20
            }
        }];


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
    initChart() {
        let ctx = this.getCanvasContext(this.element);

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
        this.default_options.options.scales.xAxes = [{
            type: 'time',
            ticks: {
                autoSkip: true,
                maxTicksLimit: 20
            }
        }];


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


const esmb_fft_initiable = {
    initChart() {

        let ctx = this.getCanvasContext(this.element);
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
        delete this.default_options.options.type;
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const esmb_fft_frequency_corr_initiable = {
    initChart() {
        let ctx = this.getCanvasContext(this.element);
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
        delete this.default_options.options.type;
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const fft_frequency_corr_initiable = {
    initChart() {
        let ctx = this.getCanvasContext(this.element);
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
        delete this.default_options.options.type;
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const frequency_ek_fft_initiable = {
    initChart() {
        let ctx = this.getCanvasContext(this.element);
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
        delete this.default_options.options.type;
        this.chart = this.createChart(ctx, this.default_options);
    }
};

const field_strength_hp_initiable = {
    initChart() {
        let ctx = this.getCanvasContext(this.element);
        delete this.default_options.options.tooltips.callbacks.title;
        this.default_options.options.scales.xAxes = [{
            type: 'time',
            ticks: {
                autoSkip: true,
                maxTicksLimit: 20
            }
        }];
        this.chart = this.createChart(ctx, this.default_options);
    }
};