class GpsRequestMeasureHandler extends MeasureHandler {

    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'GPS koordináták';
        this.unit_0 = 'Szélesség';
        this.unit_1 = 'Hosszúság';
        this.default_options.options.scales.yAxes[0].scaleLabel =  { display: true, labelString: 'Fok' };
    }

    postProcessData(data) {
        console.debug('GpsRequestMeasureHandler.postProcessData', data);
        let t = this;
        t.chart_data = data;
        this.initAndSetDataset(0, data.data, this.unit_0, 'N', 'black');
        this.initAndSetDataset(1, data.data_h, this.unit_1, 'E', 'green');


        /*
        t.chart.data.datasets[0].data = data.data;
        t.chart.data.datasets[0].label = 'N';
        t.chart.data.datasets[1].data = data.data_h;
        t.chart.data.datasets[1].label = 'E';
        */
    }


}
//gps spec diagram
//Object.assign(GpsRequestMeasureHandler.prototype, general_chartable);
Object.assign(GpsRequestMeasureHandler.prototype, gps_request_initiable);
