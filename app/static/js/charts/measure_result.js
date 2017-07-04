class BaseMeasureResult{
    constructor(element) {
        this.element = element;

        this.initChart();
        this.initEventListeners()
    }

    changeData(data){

        if (typeof data.min !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.min = data.min;
        }
        if (typeof data.max !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.max = data.max;
        }

        this.chart.data.labels = data.labels;
        this.chart.data.datasets[0].data = data.data;
        this.chart.update();
    }

    initEventListeners() {
        let that = this;
        $('.chart-data-loader').on('click', function(){
            that.changeData($(this).data('chart-data'));
        })
    }
}

Object.assign(BaseMeasureResult.prototype, general_chartable);
Object.assign(BaseMeasureResult.prototype, base_initiable);