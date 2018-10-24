class OccupancyHpMeasureHandler extends MeasureHandler {

    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV/m]';
        this.unit = 'dBuV/m';
    }

    postProcessData(data) {
        console.debug('OccupancyHpMeasureHandler.postProcessData', data);
        let chart_min = data.min;
        let chart_max = data.max;
        this.showCalculations(data.additional_calculation);
        this.chart_data = data;
        this.chart.data.datasets[0].data = data.data;
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.data.datasets[0].data = data.data;

        // Riasztasi tolerancia also es felso hatara
        this.initAndSetDataset(1, data.data_limit_max, this.unit, 'MAX limit', 'yellow');
        this.initAndSetDataset(2, data.data_limit_min, this.unit, 'MIN limit', 'red');

        $('#parameters tbody').html(data.config);
    }
}

Object.assign(OccupancyHpMeasureHandler.prototype, general_chartable);
Object.assign(OccupancyHpMeasureHandler.prototype, occupancy_hp_initiable);