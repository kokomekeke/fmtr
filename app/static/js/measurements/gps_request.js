class GpsRequestMeasureHandler extends MeasureHandler {

    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV/m]';
    }

//    initStream() {
//        let t = this;
//
//        this.socket.on('m_' + this.name + '_status', function (data) {
//            if (data.status == 'stop') {
//                t.setStatus(false);
//            } else if (data.status == 'start') {
//                t.calibrateChart(data);
//                t.setStatus(true);
//            } else if (data.status == 'error') {
//                t.handleErrors(data.errors);
//            }
//        });
//
//        this.socket.on('m_' + this.name, function (d) {
//            console.debug('Data', t.name, d);
//
//            if (typeof d.additional_calculation !== 'undefined') {
//                t.showCalculations(d.additional_calculation);
//            }
//            t.postProcessData(d);
//        });
//    }

    postProcessData(data) {

        console.debug('GpsRequestMeasureHandler.postProcessData', data);


        let t = this;
        t.chart_data = data;
            //t.chart.data.datasets[0].data = d.data;



//            if (typeof data.data !== 'undefined') {
                //let chart_min = t.chart.scales['y-axis-0'].min;
                //let chart_max = t.chart.scales['y-axis-0'].max;
                //t.chart.data.datasets[1].data =[{'x': '2018-01-29 10:29:21', 'y': '18.526400000000002'}, {'x': '2018-01-29 10:29:22', 'y': '18.526400000000002'}];
                t.chart.data.datasets[0].data = data.data;
                t.chart.data.datasets[0].label = 'E';



                //t.chart.data.datasets[2].data = [{'x': '2018-01-29 10:29:21', 'y': '47.2284'}, {'x': '2018-01-29 10:29:22', 'y': '47.2284'}];
                t.chart.data.datasets[1].data = data.data_h;
                t.chart.data.datasets[1].label = 'N';

//            }

//            //t.calibrateChart(d);
//            t.chart.update();
    }

//    calibrateChart(data) {
//        console.debug('MeasureHandler[' + this.name + ']','calibrate data', data);
//        if (typeof data.labels !== 'undefined') {
//            this.setLabels(data.labels);
//        }
//        if (typeof data.min !== 'undefined') {
//            this.chart.options.scales.yAxes[0].ticks.min = data.min;
//        }
//        if (typeof data.max !== 'undefined') {
//            this.chart.options.scales.yAxes[0].ticks.max = data.max;
//        }
//
//        this.chart.update();
//    }

//    updateData(data) {
//        console.debug('MeasureHandler[' + this.name + ']', 'update', data)
//        if (typeof data.config !== 'undefined') {
//            $('tbody#parameters').html(data.config);
//        }
//
//        if (typeof data.sweep_time !== 'undefined' && document.getElementById("sweep_time") !== null) {
//            document.getElementById("sweep_time").value = data.sweep_time;
//        }
//    }

}

Object.assign(GpsRequestMeasureHandler.prototype, general_chartable);
Object.assign(GpsRequestMeasureHandler.prototype, gps_request_initiable);
