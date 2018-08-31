class NardaMeasureHandler extends MeasureHandler {

    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV/m]';
        this.unit = 'dBuV/m';
    }

    postProcessData(data) {
        console.debug('NardaMeasureHandler.postProcessData', data);
        let t = this;
        let chart_min = data.min;
        let chart_max = data.max;
        let d = data;
        t.showCalculations(d.additional_calculation);
        t.chart_data = d;
        t.chart.data.datasets[0].data = d.data;
        console.log('current min:'+Number(data.min));

        //this.chart.options.scales.yAxes[0].ticks.min = data.min;
        //this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.data.datasets[0].data = data.data;

        // Riasztasi tolerancia also es felso hatara
        this.initAndSetDataset(1, data.data_limit_max, this.unit, 'MAX limit', 'red');
        this.initAndSetDataset(2, data.data_limit_min, this.unit, 'MIN limit', 'yellow');

        $('#parameters tbody').html(data.config);
    }
}

Object.assign(NardaMeasureHandler.prototype, general_chartable);
Object.assign(NardaMeasureHandler.prototype, narda_initiable);