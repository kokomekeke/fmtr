class DuodemMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Szint [dBm]';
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

        console.debug('DuodemMeasureHandler.postProcessData', data);


        let t = this;
        t.chart_data = data;
            //t.chart.data.datasets[0].data = d.data;
        //var max_value = this.getMaxOfJson(data.data, "y");
        //var min_value = this.getMinOfJson(data.data, "y");

        //t.chart.options.scales.yAxes[0].ticks.min = min_value;
        //t.chart.options.scales.yAxes[0].ticks.max = max_value;



//            if (typeof data.data !== 'undefined') {
                //let chart_min = t.chart.scales['y-axis-0'].min;
                //let chart_max = t.chart.scales['y-axis-0'].max;
                //t.chart.data.datasets[1].data =[{'x': '2018-01-29 10:29:21', 'y': '18.526400000000002'}, {'x': '2018-01-29 10:29:22', 'y': '18.526400000000002'}];
        t.chart.data.datasets[0].data =data.data; //last max index in kHz
        t.chart.data.datasets[1].data =data.data_fast_avg; //fast_avg in dBr
        t.chart.data.datasets[2].data =data.data_itu_avg; //avg_index in dBr
        //TODO take care data_itu_avg occuring only after 60 sec!!!!!!!!!4
        //var arr = $.parseJSON(data);

        console.log('ALERT MAX in chart:'+JSON.stringify(data.data_limit_max));
        this.initAndSetDataset(3, data.data_limit_max, this.unit, 'MAX limit', 'red', "left_axis");
        this.initAndSetDataset(4, data.data_limit_min, this.unit, 'MIN limit', 'yellow', "left_axis");
        //TODO suit to current data

         //this.chart.options.scales.yAxes[0].ticks.min = data.min;
        //this.chart.options.scaleOverride = 'true';
        //t.chart.options.scales.yAxes[0].ticks.min = min_value;
        //this.chart.options.scales.yAxes[0].ticks.max = Number(max_value);



        $('#parameters tbody').html(data.config);


    }

}

Object.assign(DuodemMeasureHandler.prototype, general_chartable);
Object.assign(DuodemMeasureHandler.prototype, duodem_initiable);
