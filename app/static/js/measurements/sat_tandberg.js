const visualization = {
    changeOptions(options, element) {
        console.debug('change chart[sat_tandberg] configuration');

        /* Marker and tooltip text generated here */
        element.set('options.tooltips.callbacks', {
            title: function (tooltipItems, data) {
                return `Időbélyeg: ${tooltipItems[0].xLabel}`;
            },
            label: function (tooltipItem, data) {
                let label = data.datasets[tooltipItem.datasetIndex].label;
                return `${label}: ${tooltipItem.yLabel.toFixed(3)} dBuV`;
            }
        });

        /* Chart scale configuration */
        element.set('options.scales', {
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
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV/m]';
    }

    initChart(element, options) {
        console.debug('sat_tandberg_initiable init chart');
        let ctx = this.getCanvasContext(element);


        options.options.tooltips.callbacks = {

            title: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            label: function (tooltipItem, data) {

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

    postProcessData(data) {
//        if (typeof data.status !== 'undefined' && data.status == 'start') {
//            let now = new Date();
//            // TODO szerver oldalról kellene az x tengelyre az időpontok
//            let start = new Date(now.getTime() - 2000);
//            let end = new Date(start.getTime() + parseInt($('#interval').val()) * 1000 + 1000);
//            this.chart.options.scales.xAxes[0].time.min = start;
//            this.chart.options.scales.xAxes[0].time.max = end;
//        }
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;

        this.chart.data.datasets[0].data =data.data;
        this.chart.data.datasets[1].data =data.data_cn;
        this.chart.data.datasets[2].data =data.data_margin;
        this.chart.data.datasets[3].data =data.data_ber;
        this.initAndSetDataset(4, data.data_limit_max, this.unit, 'MAX limit', 'red');
        this.initAndSetDataset(5, data.data_limit_min, this.unit, 'MIN limit', 'yellow');

         $('#parameters tbody').html(data.config);
    }
}

Object.assign(SatTandbergMeasureHandler.prototype, general_chartable);
Object.assign(SatTandbergMeasureHandler.prototype, sat_tandberg_initiable);


class SatTandbergMeasureResult extends BaseMeasureResult {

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

    }

    initChart(element, options) {
        console.debug('sat_tandberg_initiable init chart');
        let ctx = this.getCanvasContext(element);


        options.options.tooltips.callbacks = {

            title: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            label: function (tooltipItem, data) {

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


        options.data.datasets = [
                    {
                        yAxisID: "right_axis",
                        type: 'line',
                        borderColor: "purple",
                        label: 'CN',
                        fill: false,
                        radius: 0,
                        data: [],
                        xValueType: "dateTime"
                    }
                ];


        options.options.scales.yAxes = [{
            id: "left_axis",
            scaleLabel: {
                display: true,
                labelString: 'Bemeneti jelszint [dBm]'
            },
            position: 'left'

        }];
        delete options.options.type;
        this.chart = this.createChart(ctx, options);

        return this.chart;
    }

    postProcessData(ts, data) {
        this.setXAxisAsTime(this.chart.options);


        this.chart.options.scales.xAxes[0].scaleLabel = {
            labelString: this.horizontalTitle
        };

        this.chart.options.scales.yAxes[0].scaleLabel.labelString = this.verticalTitle;
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;

        this.chart.data.datasets[0].data = data[this.dataKey];

//        this.initAndSetDataset(4, data.data_limit_max, this.unit, 'MAX limit', 'red');
//        this.initAndSetDataset(5, data.data_limit_min, this.unit, 'MIN limit', 'yellow');

    }

}

Object.assign(SatTandbergMeasureResult.prototype, general_chartable);
Object.assign(SatTandbergMeasureResult.prototype, sat_tandberg_initiable);