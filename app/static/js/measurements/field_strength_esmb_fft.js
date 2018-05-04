class FieldStrengthEsmbFftMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV]';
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
        console.debug('FieldStrengthEsmbFftMeasureHandler.postProcessData', data);

        let t = this;
        let chart_min = data.min;
        let chart_max = data.max;
        let d = data;

        t.chart_data = d;

        t.chart.data.datasets[0].data = d.data;

//        t.chart.data.datasets[1].data = [
//            {
//                x: d.left_freq,
//                y: chart_min
//            },
//            {
//                x: d.left_freq,
//                y: chart_max
//            },
//            {
//                x: d.right_freq,
//                y: chart_max
//            },
//            {
//                x: d.right_freq,
//                y: chart_min
//            }
//        ];
//
//        t.chart.data.datasets[2].data = [
//            {
//                x: d.seek_freq,
//                y: d.seek_level
//            }
//        ];

        this.chart.options.scales.yAxes[0].ticks.min = 14;
        this.chart.options.scales.yAxes[0].ticks.max = 126;
        this.chart.options.scales.yAxes[0].ticks.steps = 5;
        this.chart.options.scales.yAxes[0].ticks.stepValue= 20;
    }

//
//    initStream() {
//        let t = this;
//
//
////        this.socket.on('m_' + this.name + '_status', function (data) {
////            if (data.status == 'stop') {
////                t.setStatus(false);
////            } else if (data.status == 'start') {
////                t.calibrateChart(data);
////                t.setStatus(true);
////            } else if (data.status == 'error') {
////                t.handleErrors(data.errors);
////            }
////
////
////        });
//
//
//        this.socket.on('m_' + this.name, function (d) {
//
//
//
//            if (typeof d.additional_calculation !== 'undefined') {
//
////                if(d.delay_time){
////                    d.additional_calculation['delay_time'] = {
////                        'label': 'Delay time',
////                        'value': d.delay_time + ' ms',
////                    };
////                }
//                t.showCalculations(d.additional_calculation);
//
//            }
//            t.chart_data = d;
//            t.chart.data.datasets[0].data = d.data;
//
//
//            if (typeof d.seek_level !== 'undefined') {
//                t.chart.data.datasets[2].data = [
//                    {
//                        x: d.seek_level.seek_freq,
//                        y: d.seek_level.seek_level
//                    }
//                ]
//            }
//
//            if (typeof d.obw_data !== 'undefined') {
//                let chart_min = t.chart.scales['y-axis-0'].min;
//                let chart_max = t.chart.scales['y-axis-0'].max;
//
//                t.chart.data.datasets[1].data = [
//                    {
//                        x: parseFloat(d.obw_data.left_freq),
//                        y: chart_min
//                    },
//                    {
//                        x: parseFloat(d.obw_data.left_freq),
//                        y: chart_max
//                    },
//                    {
//                        x: parseFloat(d.obw_data.right_freq),
//                        y: chart_max
//                    },
//                    {
//                        x: parseFloat(d.obw_data.right_freq),
//                        y: chart_min
//                    }
//                ];
//            }
//
//
//            t.chart.update();
//
//        });
//    }

}

Object.assign(FieldStrengthEsmbFftMeasureHandler.prototype, general_chartable);
Object.assign(FieldStrengthEsmbFftMeasureHandler.prototype, esmb_fft_initiable);