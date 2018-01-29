class GPSRequestMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV/m]';
    }

    initStream() {
        let t = this;

        this.socket.on('m_' + this.name + '_status', function (data) {
            if (data.status == 'stop') {
                t.setStatus(false);
            } else if (data.status == 'start') {
                t.calibrateChart(data);
                t.setStatus(true);
            } else if (data.status == 'error') {
                t.handleErrors(data.errors);
            }
        });

        this.socket.on('m_' + this.name, function (d) {
            if (typeof d.additional_calculation !== 'undefined') {
                t.showCalculations(d.additional_calculation);
            }
            t.chart_data = d;
            //t.chart.data.datasets[0].data = d.data;


            /*
            t.chart.options.scales.xAxes.min = d.time_stamp;
            t.chart.options.scales.xAxes.max = d.time_stamp;
            */


            if (typeof d.data !== 'undefined') {
                //let chart_min = t.chart.scales['y-axis-0'].min;
                //let chart_max = t.chart.scales['y-axis-0'].max;
                //t.chart.data.datasets[1].data =[{'x': '2018-01-29 10:29:21', 'y': '18.526400000000002'}, {'x': '2018-01-29 10:29:22', 'y': '18.526400000000002'}];
                t.chart.data.datasets[1].data =d.data;



                //t.chart.data.datasets[2].data = [{'x': '2018-01-29 10:29:21', 'y': '47.2284'}, {'x': '2018-01-29 10:29:22', 'y': '47.2284'}];
                t.chart.data.datasets[2].data =d.data_h;

            }

            //t.calibrateChart(d);
            t.chart.update();
        });
    }

}

Object.assign(GPSRequestMeasureHandler.prototype, general_chartable);
Object.assign(GPSRequestMeasureHandler.prototype, gps_initiable);
