const visualization = {
    changeOptions(options, element) {
        console.debug('change chart[field_strength_hp] configuration');

        let callbacks = {
            title: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            label: function (tooltipItem, data) {
                let label = data.datasets[tooltipItem.datasetIndex].label;
                return [label + ':' + tooltipItem.yLabel + ' dBuV/m'];
            }

        };
        element.set('options.tooltips.callbacks', callbacks);

        let scales = {
            yAxes: [{
                scaleLabel: {
                    display: true,
                    //labelString: 'Idő',
                    labelString: element.verticalTitle,
                },
            }],
            xAxes: [{
                scaleLabel: {
                    display: true,
                    //labelString: 'Idő',
                    labelString: element.horizontalTitle,
                },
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
        };

        element.set('options.scales', scales);
    },

    changeData(data, frame, element) {
        console.debug('change chart[field_strength_hp] data');
        let datasets = [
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
            }
        ];

        datasets[0].data = frame.visualization_data[element.dataKey];
        datasets[1].data = frame.visualization_data.data_limit_max;
        datasets[2].data = frame.visualization_data.data_limit_min;

        element.set('data.datasets', datasets);
        }
};

class FieldStrengthHpMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV/m]';
        this.unit = 'dBuV/m';
    }

    postProcessData(data) {
        console.debug('FieldStrengthHpMeasureHandler.postProcessData', data);

//        let now = new Date(data.time);
        // TODO: Miért kell ez bele?
//        let start = new Date(now.getTime() - 2000);
//        let end = new Date(start.getTime() + parseInt($('#interval').val()) * 1000 + 1000);
        let start = new Date(data.begin_time);
        let end = new Date(data.finish_time);

        this.chart.options.scales.xAxes[0].time.min = start;
        this.chart.options.scales.xAxes[0].time.max = end;
//



//        this.chart.options.scales.yAxes[0].ticks.min = data.min;
//        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.data.datasets[0].data = data.chart;

        // Riasztasi tolerancia also es felso hatara
        this.initAndSetDataset(1, data.data_limit_max, this.unit, 'MAX limit', 'red');
        this.initAndSetDataset(2, data.data_limit_min, this.unit, 'MIN limit', 'yellow');

        $('#parameters tbody').html(data.config);

    }
}

Object.assign(FieldStrengthHpMeasureHandler.prototype, general_chartable);
Object.assign(FieldStrengthHpMeasureHandler.prototype, field_strength_hp_initiable);