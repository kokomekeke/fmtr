const visualization = {
    changeOptions(options, element) {
        console.debug('change chart[urh_band_measure_hp] configuration');


        let callbacks = {
            button: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            title: function (tooltipItems, data) {
                return `Frekvencia: ${tooltipItems[0].xLabel.toFixed(3)} Hz`;
            },
            label: function (tooltipItem, data) {
                let label = data.datasets[tooltipItem.datasetIndex].label;
                return `${label}: ${tooltipItem.yLabel.toFixed(3)} dBuV/m`;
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
        console.debug('change chart[field_strength_esmb_fft] data');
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
        ];

        //console.log('CURR BLOCK;'+JSON.stringify(frame.visualization_data['chart_obw']));
        //console.log('CURR BLOCK;'+JSON.stringify(frame.visualization_data[element.dataKey]));
        console.log('DIPLAY data:'+JSON.stringify(frame.visualization_data));
        datasets[0].data = frame.visualization_data[element.dataKey];
        datasets[1].data = frame.visualization_data.chart_limit_max;
        datasets[2].data = frame.visualization_data.chart_limit_min;
        //datasets[3].data = frame.visualization_data.obw_curve;
        datasets[3].data = frame.visualization_data['chart_obw'];

        element.set('data.datasets', datasets);
    }
};

class UrhBandMeasureHpMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV]';
    }

    postProcessData(data) {
        console.debug('URHBandMeasureHPMeasureHandler.postProcessData', data);

        console.log('current min setting:'+data.min);

        let chart_min = data.min;
        let chart_max = data.max;

        this.chart_data = data;

        //var max_value = this.getMaxOfJson(data.data, "y");
        //var min_value = this.getMinOfJson(data.data, "y");
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;


        this.chart.data.datasets[0].data = data.data;


        // Riasztasi tolerancia also es felso hatara
        this.initAndSetDataset(3, data.obw_curve, this.unit, 'OBW', 'orange');
        this.initAndSetDataset(1, data.data_limit_max, this.unit, 'MAX limit', 'red');
        this.initAndSetDataset(2, data.data_limit_min, this.unit, 'MIN limit', 'yellow');
        console.log('current min value:');

        console.log('current min setting duodem:'+data.min);


    }


}



Object.assign(UrhBandMeasureHpMeasureHandler.prototype, general_chartable);
Object.assign(UrhBandMeasureHpMeasureHandler.prototype, urh_band_measure_hp_initiable);