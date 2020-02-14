window.visualization = {
    changeOptions(options, element) {
        console.debug('change chart[narda] configuration');

        let callbacks = {
            button: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            title: function (tooltipItems, data) {
                return `Frekvencia: ${tooltipItems[0].xLabel.toFixed(3)} Hz`;
            },
            label: function (tooltipItem, data) {
                let label = data.datasets[tooltipItem.datasetIndex].label;
                return `${label}: ${tooltipItem.yLabel} dBuV/m`;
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
                type: 'linear',
                    ticks: {
                        autoSkip: true,
                        maxTicksLimit: 20,
                        callback: function (value, index, values) {
                            return formatHertz(value);
                    }
                }
            }]
        };

        element.set('options.scales', scales);
    },

    changeData(data, frame, element) {
        console.debug('change chart[narda] data');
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


class NardaMeasureHandler extends MeasureHandler {

    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV/m]';
        this.unit = 'dBuV/m';
    }

    postProcessData(data) {
        console.debug('NardaMeasureHandler.postProcessData', data);
        let t = this;
        let chart_min = data.min;
        let chart_max = data.max;
        let d = data;
        t.showCalculations(d.additional_calculation);
        t.chart_data = d;
        t.chart.data.datasets[0].data = d.data;
        // console.log('current min:'+Number(data.min));

        //this.chart.options.scales.yAxes[0].ticks.min = data.min;
        //this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.data.datasets[0].data = data.data;

        // Riasztasi tolerancia also es felso hatara
        this.initAndSetDataset(1, data.data_limit_max, this.unit, 'MAX limit', 'red');
        this.initAndSetDataset(2, data.data_limit_min, this.unit, 'MIN limit', 'yellow');

        $('#parameters tbody').html(data.config);
    }
}

Object.assign(NardaMeasureHandler.prototype, general_chartable);
Object.assign(NardaMeasureHandler.prototype, narda_initiable);