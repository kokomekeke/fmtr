class FieldStrengthEsmbFftMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV]';
    }

    postProcessData(data) {
        console.debug('FieldStrengthEsmbFftMeasureHandler.postProcessData', data);

        let chart_min = data.min;
        let chart_max = data.max;

        this.chart_data = data;

        this.chart.data.datasets[0].data = data.data;

        // Riasztasi tolerancia also es felso hatara
        this.initAndSetDataset(1, data.data_limit_max, this.unit, 'MAX limit', 'red');
        this.initAndSetDataset(2, data.data_limit_min, this.unit, 'MIN limit', 'yellow');

        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;
    }


}

Object.assign(FieldStrengthEsmbFftMeasureHandler.prototype, general_chartable);
Object.assign(FieldStrengthEsmbFftMeasureHandler.prototype, esmb_fft_initiable);