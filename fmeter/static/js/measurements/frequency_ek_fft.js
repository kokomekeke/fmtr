const visualization = {
    changeOptions(options, element) {
        console.debug('change chart[frequency_ek_fft] configuration');

        let callbacks = {
            button: function (tooltipItems, data) {
                return (tooltipItems[0].xLabel);
            },
            title: function (tooltipItems, data) {
                return `Frekvencia ${tooltipItems[0].xLabel.toFixed(3)} Hz`;
            },
            label: function (tooltipItem, data) {
                let label = data.datasets[tooltipItem.datasetIndex].label;
                return `${label}: ${tooltipItem.yLabel.toFixed(3)} dBuV`;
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
        console.debug('change chart[frequency_ek_fft] data');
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
        console.log('DIPLAY data:'+JSON.stringify(frame.visualization_data));
        datasets[0].data = frame.visualization_data[element.dataKey];
        datasets[1].data = frame.visualization_data.chart_limit_max;
        datasets[2].data = frame.visualization_data.chart_limit_min;
        datasets[3].data = frame.visualization_data['chart_obw'];

        element.set('data.datasets', datasets);
    }
};

class FrequencyEkFftMeasureHandler extends MeasureHandler {

    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV]';
        this.unit = 'dBuV';
        this.default_options.options.scales.yAxes[0].scaleLabel =  { display: true, labelString: 'dBuV' };
    }

//    setRemainTime() {
//        $('#remain_time span').html();
//        //document.getElementById("remain_time").value = 15;
//
//        /*
//            var timeleft = 10;
//                var downloadTimer = setInterval(function(){
//                document.getElementById("remain_time").value = 10 - --timeleft;
//
//                if(timeleft <= 0)
//                clearInterval(downloadTimer);
//                },1000);
//             */
//
//    }

    postProcessData(data) {
        console.debug('FftFrequencyCorrMeasureHandler.postProcessData', data);

        let chart_min = data.min;
        let chart_max = data.max;
        this.showCalculations(data.additional_calculation);

        this.chart_data = data;

        this.chart.data.datasets[0].data = data.data;

        // Riasztasi tolerancia also es felso hatara


        this.initAndSetDataset(1, data.data_limit_max, this.unit, 'MAX limit', 'red');
        this.initAndSetDataset(2, data.data_limit_min, this.unit, 'MIN limit', 'yellow');
        this.initAndSetDataset(3, data.obw_curve, this.unit, 'OBW', 'orange');
    }
}

Object.assign(FrequencyEkFftMeasureHandler.prototype, general_chartable);
Object.assign(FrequencyEkFftMeasureHandler.prototype, frequency_ek_fft_initiable);