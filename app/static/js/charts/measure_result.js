class BaseMeasureResult{
    constructor(element) {
        this.activeResultTitle = null;

        this.initVariables(element);
        this.initChart();
        this.initEventListeners()
    }

    initVariables(element) {
        this.element = element;
        this.dataset_label = 'dBuV/m';
    }

    changeData(data){
        if (typeof data.min !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.min = data.min;
        }
        if (typeof data.max !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.max = data.max;
        }
        if (typeof data.labels !== 'undefined') {
            this.chart.data.labels = data.labels;
        }

        this.chart.data.datasets[0].data = data.data;
        this.chart.update();
    }

    initEventListeners() {
        let that = this;
        $('.chart-data-loader').on('click', function(){
            that.changeData($(this).data('chart-data'));
            that.activeResultTitle = $(this).data('result-title')

            return false;
        });

        $('.chart-exporter').on('click', function(e){
            let image = that.chartToBase64Image();
            // image = image.replace('data:image/jpeg', 'data:application/octet-stream');
            $(this).attr({ download: that.activeResultTitle ? that.activeResultTitle : 'download' });
            e.originalEvent.currentTarget.href = image;
        })
    }

    chartToBase64Image(){
        return this.chart.toBase64Image('image/jpeg', 1.0);
    }
}

Object.assign(BaseMeasureResult.prototype, general_chartable);
Object.assign(BaseMeasureResult.prototype, base_initiable);


class FieldStrengthHPMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        this.element = element;
        this.dataset_label = 'Field strength';
    }
}

Object.assign(FieldStrengthHPMeasureResult.prototype, general_chartable);
Object.assign(FieldStrengthHPMeasureResult.prototype, hp_initable);


class FieldStrengthESMBMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        this.element = element;
        this.dataset_label = 'Field strength';
    }
}

Object.assign(FieldStrengthESMBMeasureResult.prototype, general_chartable);
Object.assign(FieldStrengthESMBMeasureResult.prototype, esmb_initiable);

class FieldStrengthESMBFFTMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        this.element = element;
        this.dataset_label = 'Field strength';
    }

    changeData(data){
        if (typeof data.min !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.min = data.min;
        }
        if (typeof data.max !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.max = data.max;
        }
        if (typeof data.labels !== 'undefined') {
            this.chart.data.labels = data.labels;
        }

        this.chart.data.datasets[0].data = data.data;

        if (typeof data.seek_level !== 'undefined') {
            this.chart.data.datasets[2].data = [
                {
                    x: data.seek_level.seek_freq,
                    y: data.seek_level.seek_level
                }
            ]
        }

        if (typeof data.obw_data !== 'undefined') {
            this.chart.data.datasets[1].data = [
                {
                    x: parseFloat(data.obw_data.left_freq),
                    y: data.min
                },
                {
                    x: parseFloat(data.obw_data.left_freq),
                    y: data.max
                },
                {
                    x: parseFloat(data.obw_data.right_freq),
                    y: data.max
                },
                {
                    x: parseFloat(data.obw_data.right_freq),
                    y: data.min
                }
            ];
        }


        this.chart.update();
    }
}

Object.assign(FieldStrengthESMBFFTMeasureResult.prototype, general_chartable);
Object.assign(FieldStrengthESMBFFTMeasureResult.prototype, esmb_fft_initiable);