class SatTandbergMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV/m]';
    }

    calibrateChart(data) {
        if (typeof data.status !== 'undefined' && data.status == 'start') {
            let now = new Date();
            // TODO szerver oldalról kellene az x tengelyre az időpontok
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
        this.chart.data.datasets[0].data =data.data;
        this.chart.data.datasets[1].data =data.data_cn;
        this.chart.data.datasets[2].data =data.data_margin;
        this.chart.data.datasets[3].data =data.data_ber;
        this.initAndSetDataset(4, data.data_limit_max, this.unit, 'MAX limit', 'red');
        this.initAndSetDataset(5, data.data_limit_min, this.unit, 'MIN limit', 'yellow');

        //document.getElementById("frequency_f").value = 15;
        this.chart.update();
    }
}

Object.assign(SatTandbergMeasureHandler.prototype, general_chartable);
Object.assign(SatTandbergMeasureHandler.prototype, sat_tandberg_initiable);