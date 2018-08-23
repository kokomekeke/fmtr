class UrhBandMeasureHpMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV/m]';
    }


    postProcessData(data) {
        console.debug('FieldStrengthEsmbFftMeasureHandler.postProcessData', data);

        let t = this;
        let chart_min = data.min;
        let chart_max = data.max;
        let d = data;

        t.chart_data = d;

        this.chart.data.datasets[0].data = d.data;
       this.chart.data.datasets[1].data = [
                    {
                        x: parseFloat(d.obw_data.left_freq),
                        y: 0
                    },
                    {
                        x: parseFloat(d.obw_data.left_freq),
                        y: 140
                    },
                    {
                        x: parseFloat(d.obw_data.right_freq),
                        y: 140
                    },
                    {
                        x: parseFloat(d.obw_data.right_freq),
                        y: 0
                    }
                ];
       /*
       this.chart.data.datasets[2].data = [
            {
                x: d.left_freq,
               y: d.data_limit_min
           },
           {
                x: d.right_freq,
                y: d.data_limit_min
            }
       ];
       */

//
       /*
        this.chart.data.datasets[1].data = [
           {
                x: d.seek_freq,
               y: d.seek_level
            }
        ];
        */

        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.initAndSetDataset(2, data.data_limit_max, this.unit, 'MAX limit', 'red');
        this.initAndSetDataset(3, data.data_limit_min, this.unit, 'MIN limit', 'yellow');


        $('#parameters tbody').html(data.config);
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

Object.assign(UrhBandMeasureHpMeasureHandler.prototype, general_chartable);
Object.assign(UrhBandMeasureHpMeasureHandler.prototype, urh_band_measure_hp_initiable);