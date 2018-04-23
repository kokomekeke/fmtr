class OccupancyHpMeasureHandler extends MeasureHandler {

    postProcessData(data) {
        console.debug('OccupancyHpMeasureHandler.postProcessData', data);
        let t = this;
        let chart_min = data.min;
        let chart_max = data.max;
        let d = data;
        t.showCalculations(d.additional_calculation);
        t.chart_data = d;
        t.chart.data.datasets[0].data = d.data;
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.data.datasets[0].data = data.data;
        $('#parameters tbody').html(data.config);
    }
}

Object.assign(OccupancyHpMeasureHandler.prototype, general_chartable);
Object.assign(OccupancyHpMeasureHandler.prototype, occupancy_hp_initiable);