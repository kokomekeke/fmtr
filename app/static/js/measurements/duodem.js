class DuodemMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Szint [dBm]';

        // this.key = options.dataKey;
        // this.titleLabel = options.titleLabel;
        // this.color = options.color;
    }

    postProcessData(data) {
        console.debug('DuodemMeasureHandler.postProcessData', data);

        this.chart_data = data;
        this.chart.data.datasets[0].data =data.data; //last max index in kHz
        this.chart.data.datasets[1].data =data.data_fast_avg; //fast_avg in dBr
        this.chart.data.datasets[2].data =data.data_itu_avg; //avg_index in dBr

        console.log('ALERT MAX in chart:'+JSON.stringify(data.data_limit_max));
        this.initAndSetDataset(3, data.data_limit_max, this.unit, 'MAX limit', 'red', "left_axis");
        this.initAndSetDataset(4, data.data_limit_min, this.unit, 'MIN limit', 'yellow', "left_axis");

        $('#parameters tbody').html(data.config);
    }

}

Object.assign(DuodemMeasureHandler.prototype, general_chartable);
Object.assign(DuodemMeasureHandler.prototype, duodem_initiable);


class DuodemMeasureResult extends BaseMeasureResult {

    constructor(options) {
        super();
        this.dataKey = options.dataKey;
        this.titleLabel = options.titleLabel;
        this.color = options.color;
        this.verticalTitle = options.verticalTitle;
        this.verticalLabels = options.verticalLabels;
        this.horizontalTitle = options.horizontalTitle;
        this.horizontalLabels = options.horizontalLabels;
        this.labelsKey = options.labelsKey;
        this.horizontalUnit = options.horizontalUnit;

    }

    postProcessData(ts, data) {
        console.debug('DuodemMeasureResult.postProcessData', data);
        this.setAsHistogram(this.chart, {
            label: this.titleLabel,
            backgroundColor: this.color,
            borderWidth: 0,
            data: data[this.dataKey]
        }, data[this.labelsKey]);

    }
}

Object.assign(DuodemMeasureResult.prototype, general_chartable);
Object.assign(DuodemMeasureResult.prototype, duodem_histogram);
