class AdamRelayMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV/m]';
    }

    postProcessData(data) {
        console.debug('AdamRelayMeasureHandler.postProcessData', data);
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.data.datasets[0].data = data.data;
        $('#parameters tbody').html(data.config);
        this.chart.update();
    }
}

Object.assign(AdamRelayMeasureHandler.prototype, general_chartable);
Object.assign(AdamRelayMeasureHandler.prototype, adam_relay_initiable);
