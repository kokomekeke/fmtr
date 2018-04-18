class DuodemMeasureHandler extends MeasureHandler {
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
        this.chart.data.datasets[0].data =data.data_last_max;
        this.chart.data.datasets[1].data =data.data;
        this.chart.data.datasets[2].data =data.data_h;
        //document.getElementById("frequency_f").value = 15;
        this.chart.update();
    }
}

Object.assign(DuodemMeasureHandler.prototype, general_chartable);
Object.assign(DuodemMeasureHandler.prototype, duodem_initiable);
