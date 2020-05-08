window.visualization = {
    changeOptions(options, element) {
        console.debug('change chart[sat_tandberg] configuration');

        /* Marker and tooltip text generated here */
        element.set('options.tooltips.callbacks', {
            title: function (tooltipItems, data) {
                return `${tooltipItems[0].xLabel}`;
            },
            label: function (tooltipItem, data) {
                return `${tooltipItem.yLabel.toFixed(3)} ${element.verticalUnit}`;
            }
        });

        
        const yAxesDefault = [{

                scaleLabel: {
                    display: true,
                    //labelString: 'Idő',
                    labelString: element.verticalTitle,
                },

        }];

        const yAxesBer = [{
                type: 'logarithmic',
                ticks: {
                    autoSkip: true,
                    min: 1e-9,
                    max: 1e-3
                },
                scaleLabel: {
                    display: true,
                    //labelString: 'Idő',
                    labelString: element.verticalTitle,
                },
        }];

        /* Chart scale configuration */
        element.set('options.scales', {
            yAxes: element.get('visualizationId') === 'chart4' ? yAxesBer:yAxesDefault,
            xAxes: [{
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
            }]
        });

    },


    changeData(data, frame, element) {
        console.debug('change chart[sat_tandberg] data');

        /* Loading data sets into chart */
        element.set('data.datasets', [
            {
                label: 'Térerősség',
                type: 'line',
                fill: false,
                lineTension: 0,
                pointRadius: 0,
                pointBorderWidth: 0,
                borderWidth: 1,
                pointBorderColor: 'transparent',
                pointBackgroundColor: 'transparent',
                borderColor: 'rgba(0, 76, 153, 0.9)',
                data: frame.visualization_data[element.dataKey]
            },
            {
                label: "Felső határ",
                type: 'line',
                fill: false,
                lineTension: 0,
                pointRadius: 0,
                pointBorderWidth: 0,
                borderWidth: 1,
                pointBorderColor: 'transparent',
                pointBackgroundColor: 'transparent',
                borderColor: 'red',
            },
            {
                label: "Alsó határ",
                type: 'line',
                fill: false,
                lineTension: 0,
                pointRadius: 0,
                pointBorderWidth: 0,
                borderWidth: 1,
                pointBorderColor: 'transparent',
                pointBackgroundColor: 'transparent',
                borderColor: 'yellow',
            },
            {
                label: "OBW",
                type: 'line',
                fill: false,
                lineTension: 0,
                pointRadius: 0,
                pointBorderWidth: 0,
                borderWidth: 1,
                pointBorderColor: 'transparent',
                pointBackgroundColor: 'transparent',
                borderColor: 'orange',
            }
        ]);

        //datasets[1].data = frame.visualization_data.chart_limit_max;
        //datasets[2].data = frame.visualization_data.chart_limit_min;
        //datasets[3].data = frame.visualization_data.obw_curve;
        //datasets[3].data = frame.visualization_data['chart_obw'];

    }
};


class SatTandbergMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name,
              element,
              form_element,
              results_element,
              socket);

        this.dataset_label = 'Térerősség [dBuV/m]';
    }

    postProcessData(data) {
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;

        this.chart.data.datasets[0].data = data.data;
        //this.chart.data.datasets[1].data =data.data_cn;
        //this.chart.data.datasets[2].data =data.data_margin;
        //this.chart.data.datasets[3].data =data.data_ber;
        //this.initAndSetDataset(4, data.data_limit_max, this.unit, 'MAX limit', 'red');
        //this.initAndSetDataset(5, data.data_limit_min, this.unit, 'MIN limit', 'yellow');

         $('#parameters tbody').html(data.config);
    }
}

Object.assign(SatTandbergMeasureHandler.prototype, general_chartable);
Object.assign(SatTandbergMeasureHandler.prototype, sat_tandberg_initiable);
