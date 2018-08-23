class FieldStrengthHpMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV/m]';
        this.unit = 'dBuV/m';
    }

    postProcessData(data) {
        console.debug('FieldStrengthHpMeasureHandler.postProcessData', data);

//        let now = new Date(data.time);
        // TODO: Miért kell ez bele?
//        let start = new Date(now.getTime() - 2000);
//        let end = new Date(start.getTime() + parseInt($('#interval').val()) * 1000 + 1000);
        let start = new Date(data.begin_time);
        let end = new Date(data.finish_time);

        this.chart.options.scales.xAxes[0].time.min = start;
        this.chart.options.scales.xAxes[0].time.max = end;
//



//        this.chart.options.scales.yAxes[0].ticks.min = data.min;
//        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.data.datasets[0].data = data.chart;

        // Riasztasi tolerancia also es felso hatara
        this.initAndSetDataset(1, data.data_limit_max, this.unit, 'MAX limit', 'yellow');
        this.initAndSetDataset(2, data.data_limit_min, this.unit, 'MIN limit', 'red');

        $('#parameters tbody').html(data.config);

    }
}

Object.assign(FieldStrengthHpMeasureHandler.prototype, general_chartable);
Object.assign(FieldStrengthHpMeasureHandler.prototype, field_strength_hp_initiable);