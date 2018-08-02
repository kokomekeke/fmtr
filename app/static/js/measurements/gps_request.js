class GpsRequestMeasureHandler extends MeasureHandler {

    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV/m]';
    }

    postProcessData(data) {
        console.debug('GpsRequestMeasureHandler.postProcessData', data);
        let t = this;
        t.chart_data = data;
        t.chart.data.datasets[0].data = data.data;
        t.chart.data.datasets[0].label = 'N';
        t.chart.data.datasets[1].data = data.data_h;
        t.chart.data.datasets[1].label = 'E';
    }


}

Object.assign(GpsRequestMeasureHandler.prototype, general_chartable);
Object.assign(GpsRequestMeasureHandler.prototype, gps_request_initiable);
