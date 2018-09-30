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

    getCanvasContext(selector) {
        return document.getElementById(selector).getContext('2d');
    },

    createChart(context, options) {
        var self = this;
        options.plugins = options.plugins ? options.plugins : [];

        //setting the background to white
        options.plugins.push({
            beforeDraw: function (chartInstance) {
                var ctx = chartInstance.chart.ctx;
                ctx.fillStyle = "white";
                ctx.fillRect(0, 0, chartInstance.chart.width, chartInstance.chart.height);
            }
        });

        // create a new chart
        var instance = new Chart(context, options);

        // initialize marker
        instance.marker = new FmeterMarkerView();
        instance.canvas.parentElement.append(instance.marker);
        instance.marker.instance = instance;
        instance.marker.data.index = instance.id;



        // initialize marker extension
        instance.marker.initialize();

        return instance;
    },

    setAsHistogram(chart, data_to_display, labels) {
        chart.data = {
            labels: [],//data.data_index_category,
            datasets: [data_to_display]
        };

        chart.options.scales = {
            xAxes: [
                {
                    //stacked:'false',
                    labelAutoFit: true,
                    scaleLabel: {
                        display: true,
                        labelString: this.horizontalTitle
                    },
                    labels: labels,
                    id: "x_top",
                    position: 'top',
                    barPercentage: 1,
                    categoryPercentage: 1,
                    display: true,

                    ticks: {
                        //maxTicksLimit: 10,
                        //suggestedMax: 100,
                        beginAtZero: true,
                        //labelOffset: -45

                    }
                }
            ],
            yAxes: [{
                //stacked:'true',
                scaleLabel: {
                    display: true,
                    labelString: this.verticalTitle
                },
                //labels: 'Löket [kHz]',
                id: "y_left",
                position: 'left'
            }]
        };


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
    },

    initChart(element, options) {
        console.debug('base_initiable init chart');
        let ctx = this.getCanvasContext(element);
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }

};


const base_initiable = {



};


const sat_tandberg_initiable = {
    initChart(element, options) {
        console.debug('sat_tandberg_initiable init chart');
        let ctx = this.getCanvasContext(element);


        options.options.tooltips.callbacks = {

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


        options.data.datasets[0].type = 'line';
        general_chartable.setXAxisAsTime(options.options);

        options.data.datasets[0].type = 'line';
        options.data.datasets[0].yAxisID = 'left_axis';


        options.data.datasets =
            options.data.datasets.concat(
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


        options.options.scales.yAxes = [{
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
        delete options.options.type;
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};


const narda_initiable = {
    initChart(element, options) {
        console.debug('narda_initiable init chart');
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 0;
        let ctx = this.getCanvasContext(element);
        options.options.tooltips.callbacks = {
            button: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};

const occupancy_hp_initiable = {
    initChart(element, options) {
        console.debug('occupancy_hp_initiable init chart');
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 0;
        let ctx = this.getCanvasContext(element);

        options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};

const urh_band_measure_hp_initiable = {
    initChart(element, options) {
        console.debug('urh_band_measure_hp_initiable init chart');
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 0;
        let ctx = this.getCanvasContext(element);
        options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        options.data.datasets[0].type = 'line';
        options.data.datasets =
            options.data.datasets.concat(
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
//        general_chartable.setXAxisAsTime(options.options);
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};

const urh_band_measure_hp_tandberg_initiable = {
    initChart(element, options) {
        console.debug('urh_band_measure_hp_tandberg_initiable init chart');
        let ctx = this.getCanvasContext(element);
        options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        general_chartable.setXAxisAsTime(options.options);
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};


const field_strength_esmb_initiable = {
    initChart(element, options) {
        console.debug('esmb_initiable init chart');
        let ctx = this.getCanvasContext(element);
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 0;

        options.options.tooltips.callbacks = {
            title: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            label: function (tooltipItem, data) {
                let label = data.datasets[tooltipItem.datasetIndex].label;
                //let value = data.datasets[tooltipItem.datasetIndex].data[tooltipItem.index];
                return [label + ':' + tooltipItem.yLabel + ' dBuV/m'];
            }

        };

        options.data.datasets[0].type = 'line';
        options.data.datasets[0].label = 'Térerősség';
        options.options.scales.xAxes = [{

            scaleLabel: {
                display: true,
                labelString: 'Time'
            }
        }];
        general_chartable.setXAxisAsTime(options.options);

        options.data.datasets =
            options.data.datasets.concat(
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
        delete options.options.type;
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};

const urh_demodulation_initiable = {
    initChart(element, options) {
        console.debug('urh_demodulation_initiable init chart');
        let ctx = this.getCanvasContext(element);

        options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        general_chartable.setXAxisAsTime(options.options);
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};

const antenna_rotator_initiable = {
    initChart(element, options) {
        console.debug('antenna_rotator_initiable init chart');
        let ctx = this.getCanvasContext(element);
        options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        general_chartable.setXAxisAsTime(options.options);
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};


const adam_relay_initiable = {
    initChart(element, options) {
        console.debug('adam_relay_initiable init chart');
        let ctx = this.getCanvasContext(element);
        options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        general_chartable.setXAxisAsTime(options.options);
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};

const miki_selector_initiable = {
    initChart(element, options) {
        console.debug('miki_selector_initiable init chart');
        let ctx = this.getCanvasContext(element);
        options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        general_chartable.setXAxisAsTime(options.options);
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};

const esmb_urh_initiable = {
    initChart(element, options) {
        console.debug('esmb_urh_initiable init chart');
        let ctx = this.getCanvasContext(element);
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 0;
        options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV/m';
            }
        };
        general_chartable.setXAxisAsTime(options.options);
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};

const field_strength_ek_initiable = {
    initChart(element, options) {
        console.debug('field_strength_ek_initiable init chart');

        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 0;
        let ctx = this.getCanvasContext(element);

        options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV';
            }
        };
        this.setXAxisAsTime(options.options);
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};


const gps_request_initiable = {
    initChart(element, options) {
        console.debug('gps_request_initiable init chart');

        let ctx = this.getCanvasContext(element);


        options.options.tooltips.callbacks = {
            title: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            label: function (tooltipItem, data) {
                let label = data.datasets[tooltipItem.datasetIndex].label;
                //let value = data.datasets[tooltipItem.datasetIndex].data[tooltipItem.index];
                return [label + ':' + tooltipItem.yLabel];
            }

        };


        options.data.datasets[0].type = 'line';
        options.options.scales.yAxes = [{

            scaleLabel: {
                display: true,
                labelString: 'Fok'
            }
        }];
        options.options.scales.xAxes = [{

            scaleLabel: {
                display: true,
                labelString: 'Time'
            }
        }];
        general_chartable.setXAxisAsTime(options.options);

        options.data.datasets =
            options.data.datasets.concat(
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
        delete options.options.type;
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};

const duodem_initiable = {
    initChart(element, options) {
        console.debug('duodem_initiable init chart');



        options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel;
            }
        };


        options.options.tooltips.callbacks = {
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


        options.options.scales.xAxes = [{

            scaleLabel: {
                display: true,
                labelString: 'Time'
            }
        }];


        options.data.datasets[0].type = 'line';
        options.data.datasets[0].yAxisID = 'left_axis';


        options.data.datasets =
            options.data.datasets.concat(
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


        options.options.scales.yAxes = [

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

        delete options.options.type;


        general_chartable.setXAxisAsTime(options.options);

        return general_chartable.initChart(element, options);
    }
};

const duodem_histogram = {
    initChart(element, options) {
        console.debug('duodem_initiable init chart');

        let ctx = this.getCanvasContext(element);
        //TODO disable all tooltip

        options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel;
            }
        };


        options.options.tooltips.callbacks = {
            title: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            //let: label = data.datasets[tooltipItem.datasetIndex].label;

            label: function (tooltipItem, data) {
                interpolation_choose = 0;
                return tooltipItem.yLabel + ' ' + data.datasets[tooltipItem.datasetIndex].label;
            }

        };


        options.type = 'bar';

        //delete options.options.type;
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};


const esmb_fft_initiable = {
    initChart(element, options) {
        console.debug('esmb_fft_initiable init chart');
        let ctx = this.getCanvasContext(element);
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 1;
        options.data.datasets[0].type = 'line';
        options.data.datasets =
            options.data.datasets.concat(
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
        delete options.options.type;
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }

};

const esmb_fft_frequency_corr_initiable = {
    initChart(element, options) {
        let ctx = this.getCanvasContext(element);
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 1;
        options.data.datasets =
            options.data.datasets.concat(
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
        options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV';
            }
        };

        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};

const fft_frequency_corr_initiable = {
    initChart(element, options) {
        let ctx = this.getCanvasContext(element);
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 1;
        options.data.datasets[0].type = 'line';
        options.data.datasets[0].label = 'dBuV';
        options.data.datasets =
            options.data.datasets.concat(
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

        delete options.options.type;
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};

const frequency_ek_fft_initiable = {
    initChart(element, options) {
        let ctx = this.getCanvasContext(element);
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 1;
        options.data.datasets[0].type = 'line';
        options.data.datasets[0].label = 'dBuV';
        options.data.datasets =
            options.data.datasets.concat(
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
        options.options.tooltips.callbacks = {
            label: function (tooltipItem, data) {
                return tooltipItem.yLabel + ' dBuV';
            }
        };

        delete options.options.type;
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};

const field_strength_hp_initiable = {
    initChart(element, options) {
        console.debug('field_strength_hp_initiable init chart');
        current_line_index = 0; //only those measurement required this which has more than 1 data
        max_curve_num = 1; //each measure define the max markerable
        interpolation_choose = 0;
        let ctx = this.getCanvasContext(element);
        delete options.options.tooltips.callbacks.title;

        general_chartable.setXAxisAsTime(options.options);
        this.chart = this.createChart(ctx, options);
        return this.chart;
    }
};
