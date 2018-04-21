class BaseMeasureResult{
    constructor() {
        this.activeResult = null;
    }

    init(element){
        this.initVariables(element);
        this.initChart();
        this.initEventListeners();

        this.updateActiveData();
        this.changeChart(this.activeResult);
        this.changeCalculations(this.activeResult.result);
    }

    initVariables(element) {
        this.element = element;
        this.title_text =
            'Név: ' + this.name + '  Tipus: ' + this.equipment_type;
    }


    setXAxisAsTime(options) {
      options.scales.xAxes = [{
        type: "time",
        ticks: {
          autoSkip: true,
          maxTicksLimit: 20
        },
        time: {
          displayFormats: {
            second: "HH:mm:ss"
          },
          unit: "second"
        }
      }];
    }

    changeChart(data){
//        try {
            let result = data.result;


//            if (typeof result.min !== 'undefined') {
//                this.chart.options.scales.yAxes[0].ticks.min = result.min;
//            }
//            if (typeof result.max !== 'undefined') {
//                this.chart.options.scales.yAxes[0].ticks.max = result.max;
//            }
//            if (typeof result.labels !== 'undefined') {
//                this.chart.data.labels = result.labels;
//            }
//
            this.postProcessData(data.time, result);


            this.chart.update();

//        } catch (err) {
//            console.error(err);
//        }

    }

    postProcessData(ts, data) {
        console.debug('BaseMeasureResult.postProcessData', data);
        this.chart.data.datasets[0].data = data.data;
        this.chart.options.title.text = this.title_text + '  Idő: ' + ts;
    }

    changeCalculations(data){
        try {
            let calculations = null;
            if (typeof data.additional_calculation !== 'undefined' || typeof data.sweep_time !== 'undefined') {
                calculations = data.additional_calculation ? data.additional_calculation : {};

                if(data.sweep_time){
                    calculations['sweep_time'] = {
                        'label': 'Sweep time',
                        'value': data.sweep_time + ' ms',
                    };
                }
            }

            let results_element = $('#results');

            if(calculations) {
                let container = results_element.find('tbody');
                let rows = [];

                for (let key in calculations) {
                    rows.push('<tr><th class="col-xs-4 text-right">' + calculations[key].label + '</th><td>' + calculations[key].value + '</td></tr>');
                }

                results_element.show();
                container.html(rows);
            }else{
                results_element.hide();
            }
        } catch (err) {
            console.error(err);
        }
    }

    updateActiveData(){
        let activeItem = $('.measure-result-chart .list-group-item.active .chart-data-loader');

        if(activeItem){
            this.activeResult = {
                title: activeItem.data('result-title'),
                result: activeItem.data('chart-data'),
                time: activeItem.data('time')
            };
        }else{
            this.activeResult = null;
        }
    }

    setActive(element){
        $('.measure-result-chart .list-group-item.active').removeClass('active');
        element.closest('.list-group-item').addClass('active');
    }

    initEventListeners() {
        let that = this;
        $('.chart-data-loader').on('click', function(){
            that.setActive($(this));
            that.updateActiveData();
            that.changeChart(that.activeResult);
            that.changeCalculations(that.activeResult.result);

            return false;
        });

    }
}

Object.assign(BaseMeasureResult.prototype, general_chartable);
Object.assign(BaseMeasureResult.prototype, base_initiable);


class FieldStrengthHpMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';
    }

    postProcessData(ts, data) {
        console.debug('FieldStrengthHpMeasureResult.postProcessData', data);
        this.chart.data.datasets[0].data = data.data;
        this.chart.options.title.text = this.title_text + '  Idő: ' + ts;
    }
}

Object.assign(FieldStrengthHpMeasureResult.prototype, general_chartable);
Object.assign(FieldStrengthHpMeasureResult.prototype, field_strength_hp_initiable);

class OccupancyHpMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';
    }
}

Object.assign(FieldStrengthHpMeasureResult.prototype, general_chartable);
Object.assign(FieldStrengthHpMeasureResult.prototype, field_strength_hp_initiable);


class NardaMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';
    }

    postProcessDataf(ts, data) {
        console.debug('NardaMeasureResult.postProcessData', data);
        this.chart.data.datasets[0].data = data.data;
    }
}

Object.assign(NardaMeasureResult.prototype, general_chartable);
Object.assign(NardaMeasureResult.prototype, narda_initiable);

class UrhBandMeasureHpMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';
    }

    postProcessData(ts, data) {
        console.debug('UrhBandMeasureHpMeasureResult.postProcessData', data);
        this.chart.data.datasets[0].data = data.data;
    }
}

Object.assign(UrhBandMeasureHpMeasureResult.prototype, general_chartable);
Object.assign(UrhBandMeasureHpMeasureResult.prototype, urh_band_measure_hp_initiable);


class UrhBandMeasureHpTandbergMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';
    }

    postProcessData(ts, data) {
        console.debug('UrhBandMeasureHpTandbergMeasureResult.postProcessData', data);
        this.chart.data.datasets[0].data = data.data;
    }
}

Object.assign(UrhBandMeasureHpTandbergMeasureResult.prototype, general_chartable);
Object.assign(UrhBandMeasureHpTandbergMeasureResult.prototype, urh_band_measure_hp_tandberg_initiable);


class FieldStrengthEsmbMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';

    }
}

Object.assign(FieldStrengthEsmbMeasureResult.prototype, general_chartable);
Object.assign(FieldStrengthEsmbMeasureResult.prototype, field_strength_esmb_initiable);

class UrhDemodulationMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';

    }
}

Object.assign(UrhDemodulationMeasureResult.prototype, general_chartable);
Object.assign(UrhDemodulationMeasureResult.prototype, urh_demodulation_initiable);


class AntennaRotatorMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';

    }
}

Object.assign(AntennaRotatorMeasureResult.prototype, general_chartable);
Object.assign(AntennaRotatorMeasureResult.prototype, field_strength_esmb_initiable);

class AdamRelayMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Antenna';

    }
}

Object.assign(AdamRelayMeasureResult.prototype, general_chartable);
Object.assign(AdamRelayMeasureResult.prototype, adam_relay_initiable);

class MikiSelectorMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';

    }
}

Object.assign(MikiSelectorMeasureResult.prototype, general_chartable);
Object.assign(MikiSelectorMeasureResult.prototype, miki_selector_initiable);

class EsmbUrhMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';

    }
}

Object.assign(EsmbUrhMeasureResult.prototype, general_chartable);
Object.assign(EsmbUrhMeasureResult.prototype, esmb_urh_initiable);

class FieldStrengthEkMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';

    }

    postProcessData(ts, data) {
        console.debug('FieldStrengthEkMeasureResult.postProcessData', data);
//        this.chart.data.datasets[0].data = data.chart;
//        this.setXAxisAsTime(this.chart.options);
//        this.chart.options.scales.yAxes[0].ticks.min = data.min;
//        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.data.labels = data.labels;


//        let now = new Date(data.begin_time);
//        // TODO: Miért kell ez bele?
//        let start = new Date(now.getTime() - 2000);
//        let end = new Date(start.getTime() + parseInt($('#interval').val()) * 1000 + 1000);

//        this.chart.options.scales.xAxes[0].time.min = start;
//        this.chart.options.scales.xAxes[0].time.max = end;

        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;

        this.chart.data.datasets[0].data = data.data;
    }
}

Object.assign(FieldStrengthEkMeasureResult.prototype, general_chartable);
Object.assign(FieldStrengthEkMeasureResult.prototype, field_strength_ek_initiable);


class GpsRequestMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
//        this.default_options.data.datasets[0].label = 'Field strength';
//        this.default_options.data.datasets[1].label = 'Field strength';
    }


    postProcessData(ts, data) {
        console.debug('GpsRequestMeasureResult.postProcessData', data);
        this.chart.options.title.text = this.title_text + '  Idő: ' + ts;
        this.chart.data.datasets[0].data = data.data;
        this.chart.data.datasets[1].data = data.data_h;
        this.setXAxisAsTime(this.chart.options);
    }

}

Object.assign(GpsRequestMeasureResult.prototype, general_chartable);
Object.assign(GpsRequestMeasureResult.prototype, gps_request_initiable);

class DuodemMeasureResult extends GpsRequestMeasureResult {

}

Object.assign(DuodemMeasureResult.prototype, general_chartable);
Object.assign(DuodemMeasureResult.prototype, duodem_initiable);


class FieldStrengthEsmbFftMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';
    }

    postProcessData(ts, data) {
        if (typeof data.min !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.min = data.min;
        }
        if (typeof data.max !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.max = data.max;
        }
        if (typeof data.labels !== 'undefined') {
            this.chart.data.labels = data.labels;
        }
        this.chart.data.datasets[0].data = data.chart;
//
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

        if (typeof data.seek_level !== 'undefined') {
            this.chart.data.datasets[2].data = [
                {
                    x: data.seek_level.seek_freq,
                    y: data.seek_level.seek_level
                }
            ];
        }


//        this.chart.update();
    }
}

Object.assign(FieldStrengthEsmbFftMeasureResult.prototype, general_chartable);
Object.assign(FieldStrengthEsmbFftMeasureResult.prototype, esmb_fft_initiable);

class EsmbFftFrequencyCorrMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';
    }

    init(element){
        this.initVariables(element);
        this.initChart();
        this.initEventListeners();

        this.updateActiveData();
        this.changeChart(this.activeResult);
        this.changeCalculations(this.activeResult.result);
    }

    postProcessData(ts, data) {
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.data.labels = data.labels;

        this.chart.data.datasets[0].data = data.chart;

        this.chart.data.datasets[1].data = [
                {
                    x: data.left_freq,
                    y: data.min
                },
                {
                    x: data.left_freq,
                    y: data.max
                },
                {
                    x: data.right_freq,
                    y: data.max
                },
                {
                    x: data.right_freq,
                    y: data.min
                }
            ];

        this.chart.data.datasets[2].data = [
                {
                    x: data.seek_freq,
                    y: data.seek_level
                }
            ];
    }
}

Object.assign(EsmbFftFrequencyCorrMeasureResult.prototype, general_chartable);
Object.assign(EsmbFftFrequencyCorrMeasureResult.prototype, esmb_fft_frequency_corr_initiable);

class FftFrequencyCorrMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';
    }

    init(element){
        this.initVariables(element);
        this.initChart();
        this.initEventListeners();

        this.updateActiveData();
        this.changeChart(this.activeResult);
        this.changeCalculations(this.activeResult.result);
    }

    postProcessData(ts, data) {
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.data.labels = data.labels;

        this.chart.data.datasets[0].data = data.chart;

        this.chart.data.datasets[1].data = [
                {
                    x: data.left_freq,
                    y: data.min
                },
                {
                    x: data.left_freq,
                    y: data.max
                },
                {
                    x: data.right_freq,
                    y: data.max
                },
                {
                    x: data.right_freq,
                    y: data.min
                }
            ];

        this.chart.data.datasets[2].data = [
                {
                    x: data.seek_freq,
                    y: data.seek_level
                }
            ];
    }
}

Object.assign(FftFrequencyCorrMeasureResult.prototype, general_chartable);
Object.assign(FftFrequencyCorrMeasureResult.prototype, fft_frequency_corr_initiable);

class FrequencyEkFftMeasureResult extends BaseMeasureResult{

    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';
    }

    init(element){
        this.initVariables(element);
        this.initChart();
        this.initEventListeners();

        this.updateActiveData();
        this.changeChart(this.activeResult);
        this.changeCalculations(this.activeResult.result);
    }

    postProcessData(ts, data) {
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.data.labels = data.labels;

        this.chart.data.datasets[0].data = data.chart;

        this.chart.data.datasets[1].data = [
                {
                    x: data.left_freq,
                    y: data.min
                },
                {
                    x: data.left_freq,
                    y: data.max
                },
                {
                    x: data.right_freq,
                    y: data.max
                },
                {
                    x: data.right_freq,
                    y: data.min
                }
            ];

        this.chart.data.datasets[2].data = [
                {
                    x: data.seek_freq,
                    y: data.seek_level
                }
            ];
    }
}

Object.assign(FrequencyEkFftMeasureResult.prototype, general_chartable);
Object.assign(FrequencyEkFftMeasureResult.prototype, frequency_ek_fft_initiable);