window.visualization = {
    changeOptions(options, element) {
        console.debug('change chart[agilent_selector] configuration');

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
        console.debug('change chart[agilent_selector] data');
        let datasets = [
            {
                label: 'Antenna',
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
//            {
//                label: "Felső határ",
//                type: 'line',
//                fill: false,
//                lineTension: 0,
//                pointRadius: 0,
//                pointBorderWidth: 0,
//                borderWidth: 1,
//                pointBorderColor: 'transparent',
//                pointBackgroundColor: 'transparent',
//                borderColor: 'red',
//            },
//            {
//                label: "Alsó határ",
//                type: 'line',
//                fill: false,
//                lineTension: 0,
//                pointRadius: 0,
//                pointBorderWidth: 0,
//                borderWidth: 1,
//                pointBorderColor: 'transparent',
//                pointBackgroundColor: 'transparent',
//                borderColor: 'yellow',
//            }
        ];

        datasets[0].data = frame.visualization_data.data;
//        datasets[1].data = frame.visualization_data.data_limit_max;
//        datasets[2].data = frame.visualization_data.data_limit_min;

        element.set('data.datasets', datasets);
    }
};

class AgilentSelectorMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Antenna';
    }

    postProcessData(data) {
        if (typeof data.status !== 'undefined' && data.status == 'start') {
            let now = new Date();
            // TODO szerver oldalról kellene az x tengelyre az időpontok
            let start = new Date(now.getTime() - 2000);
            let end = new Date(start.getTime() + parseInt($('#interval').val()) * 1000 + 1000);
            this.chart.options.scales.xAxes[0].time.min = start;
            this.chart.options.scales.xAxes[0].time.max = end;
        }
        if (typeof data.min !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.min = data.min;
        }
        if (typeof data.max !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.max = data.max;
        }


        if (typeof data.config !== 'undefined') {
            $('#parameters tbody').html(data.config);
        }

        this.chart.data.datasets[0].data = data.data;

        //document.getElementById("frequency_f").value = 15;
//        this.chart.update();
    }
}

Object.assign(AgilentSelectorMeasureHandler.prototype, general_chartable);
Object.assign(AgilentSelectorMeasureHandler.prototype, agilent_selector_initiable);
