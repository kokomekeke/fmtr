const visualization = {
    changeOptions(options, element) {
        console.debug('change chart[field_strength_hp] configuration');

        let callbacks = {
            title: function (tooltipItems, data) {
                return `Időbélyeg: ${tooltipItems[0].xLabel}`;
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


class DuodemMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Szint [dBm]';

        // this.key = options.dataKey;
        // this.titleLabel = options.titleLabel;
        // this.color = options.color;
    }

    postProcessData(data) {
        console.debug('DuodemMeasureHandler.postProcessData', data);

        this.chart_data = data;
        this.chart.data.datasets[0].data =data.data; //last max index in kHz
        this.chart.data.datasets[1].data =data.data_fast_avg; //fast_avg in dBr
        this.chart.data.datasets[2].data =data.data_itu_avg; //avg_index in dBr

        console.log('ALERT MAX in chart:'+JSON.stringify(data.data_limit_max));
        this.initAndSetDataset(3, data.data_limit_max, this.unit, 'MAX limit', 'red', "left_axis");
        this.initAndSetDataset(4, data.data_limit_min, this.unit, 'MIN limit', 'yellow', "left_axis");

        $('#parameters tbody').html(data.config);
    }

}

Object.assign(DuodemMeasureHandler.prototype, general_chartable);
Object.assign(DuodemMeasureHandler.prototype, duodem_initiable);


class DuodemMeasureResult extends BaseMeasureResult {

    constructor(options) {
        super();
        this.dataKey = options.dataKey;
        this.titleLabel = options.titleLabel;
        this.color = options.color;
        this.verticalTitle = options.verticalTitle;
        this.verticalLabels = options.verticalLabels;
        this.horizontalTitle = options.horizontalTitle;
        this.horizontalLabels = options.horizontalLabels;
        this.labelsKey = options.labelsKey;
        this.horizontalUnit = options.horizontalUnit;

    }

    postProcessData(ts, data) {
        console.debug('DuodemMeasureResult.postProcessData', data);
        this.setAsHistogram(this.chart, {
            label: this.titleLabel,
            backgroundColor: this.color,
            borderWidth: 0,
            data: data[this.dataKey]
        }, data[this.labelsKey]);

    }
}

Object.assign(DuodemMeasureResult.prototype, general_chartable);
Object.assign(DuodemMeasureResult.prototype, duodem_histogram);
