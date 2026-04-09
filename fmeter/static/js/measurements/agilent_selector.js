class AgilentSelectorMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Agilent 34970A';
    }

    postProcessData(data) {
        if (typeof data.status !== 'undefined' && data.status === 'start') {
            let now = new Date();
            let start = new Date(now.getTime() - 2000);
            let end = new Date(start.getTime() + parseInt($('#interval').val()) * 1000 + 1000);
            this.chart.options.scales.xAxes[0].time.min = start;
            this.chart.options.scales.xAxes[0].time.max = end;
        }

        if (typeof data.min !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.min = data.min;
        }
        if (typeof data.max !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.max = data.max;
        }
        if (typeof data.config !== 'undefined') {
            $('#parameters tbody').html(data.config);
        }

        this.chart.data.datasets[0].data = data.data;
    }
}

Object.assign(AgilentSelectorMeasureHandler.prototype, general_chartable);
Object.assign(AgilentSelectorMeasureHandler.prototype, miki_selector_initiable);