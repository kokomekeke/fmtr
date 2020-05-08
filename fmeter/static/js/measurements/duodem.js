window.visualization = {
    changeOptions(options, element) {
        console.debug('change chart[DUODEM] configuration');

        let callbacks = {

            title: function (tooltipItems, data) {
                //return `Frekvencia: ${tooltipItems[0].xLabel.toFixed(3)} Hz`;
                return '';
            },
            label: function (tooltipItem, data) {
                let label = data.datasets[tooltipItem.datasetIndex].label;
                return '';
                //return `${label}: ${tooltipItem.yLabel.toFixed(3)} dBuV/m`;
            }

        };
        element.set('options.tooltips.callbacks', callbacks);

        element.set('options.scales', {
            xAxes: [
                {
                    //stacked:'false',
                    // labelAutoFit: true,
                    scaleLabel: {
                        display: true,
                        labelString: `${element.horizontalTitle} [${element.horizontalUnit}]`
                    },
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
                    labelString: `${element.verticalTitle} [${element.verticalUnit}]`
                },
                //labels: 'Löket [kHz]',
                id: "y_left",
                position: 'left'
            }]
        });

        element._setType('bar');
    },

    changeData(data, frame, element) {
        console.debug('change chart[DUODEM] data');


        element.set('options.scales.xAxes.0.labels', frame.visualization_data[element.labelsKey]);

        element.set('data.datasets', [


            {
                //label: '',
                backgroundColor: "#017f1a",
                borderWidth: 2,
                data: frame.visualization_data[element.dataKey]
            },

            /*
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
            */
        ]);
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


        this.chart.data.datasets[0].data = data.data; //last max index in kHz
        this.chart.data.datasets[1].data = data.data_fast_avg; //fast_avg in dBr
        this.chart.data.datasets[2].data = data.data_itu_avg; //avg_index in dBr

        //console.log('ALERT DATA:'+JSON.stringify(data));
        //console.log('ALERT MAX in chart:'+JSON.stringify(data.max));
        //console.log('ALERT MIN in chart:'+JSON.stringify(data.min));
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
         console.log('DuodemMeasureResult.postProcessData', JSON.stringify(data));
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
