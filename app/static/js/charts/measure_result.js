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

    changeChart(data){
        try {
            let result = data.result;


            if (typeof result.min !== 'undefined') {
                this.chart.options.scales.yAxes[0].ticks.min = result.min;
            }
            if (typeof result.max !== 'undefined') {
                this.chart.options.scales.yAxes[0].ticks.max = result.max;
            }
            if (typeof result.labels !== 'undefined') {
                this.chart.data.labels = result.labels;
            }

            this.postProcessData(data.time, result);


            this.chart.update();

        } catch (err) {
            console.error(err);
        }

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

    postProcessData(ts, data) {
        console.debug('NardaMeasureResult.postProcessData', data);
        this.chart.data.datasets[0].data = data.data;
    }
}

Object.assign(NardaMeasureResult.prototype, general_chartable);
Object.assign(NardaMeasureResult.prototype, narda_initiable);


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
}

Object.assign(FieldStrengthEsmbMeasureResult.prototype, general_chartable);
Object.assign(FieldStrengthEsmbMeasureResult.prototype, field_strength_ek_initiable);


class GpsRequestMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';
    }


    postProcessData(ts, data) {
        console.debug('GpsRequestMeasureResult.postProcessData', data);

//        this.chart.data.datasets[0].data = data.data;
//        this.chart.data.datasets[1].data = data.data_h;
//        this.chart.data.data.datasets[2].data =data.data_h;
        this.chart.options.title.text = this.title_text + '  Idő: ' + ts;

                        this.chart.data.datasets[0].data =[{'x': '2018-01-29 10:29:21', 'y': '18.526400000000002'}, {'x': '2018-01-29 10:29:22', 'y': '18.526400000000002'}];
//                t.chart.data.datasets[1].data =t.chart_data.data;
//
//
//
                this.chart.data.datasets[1].data = [{'x': '2018-01-29 10:29:21', 'y': '47.2284'}, {'x': '2018-01-29 10:29:22', 'y': '47.2284'}];
//                t.chart.data.datasets[2].data =t.chart_data.data_h;
//

//        let t = this.chart;
//        t.chart_data = data;

//        this.setXAxisAsTime(this.chart.options);
            //t.chart.data.datasets[0].data = d.data;



//            if (typeof data.data !== 'undefined') {
//                //let chart_min = t.chart.scales['y-axis-0'].min;
//                //let chart_max = t.chart.scales['y-axis-0'].max;
//                //t.chart.data.datasets[1].data =[{'x': '2018-01-29 10:29:21', 'y': '18.526400000000002'}, {'x': '2018-01-29 10:29:22', 'y': '18.526400000000002'}];
//                    t.data.datasets[1].data =data.data;
//
//
//
//                //t.chart.data.datasets[2].data = [{'x': '2018-01-29 10:29:21', 'y': '47.2284'}, {'x': '2018-01-29 10:29:22', 'y': '47.2284'}];
//                t.data.datasets[2].data =data.data_h;
//
//            }

//            t.calibrateChart(data);
//            t.chart.update();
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

//    changeChart(data){
//        if (typeof data.min !== 'undefined') {
//            this.chart.options.scales.yAxes[0].ticks.min = data.min;
//        }
//        if (typeof data.max !== 'undefined') {
//            this.chart.options.scales.yAxes[0].ticks.max = data.max;
//        }
//        if (typeof data.labels !== 'undefined') {
//            this.chart.data.labels = data.labels;
//        }
//
//        this.chart.data.datasets[0].data = data.data;
//
//
//        if (typeof data.seek_level !== 'undefined') {
//            this.chart.data.datasets[2].data = [
//                {
//                    x: 0,
//                    y: data.seek_level.data.data
//                }
//            ];
//        }
//
//        if (typeof data.obw_data !== 'undefined') {
//            this.chart.data.datasets[1].data = [
//                {
//                    x: parseFloat(data.obw_data.left_freq),
//                    y: data.min
//                },
//                {
//                    x: parseFloat(data.obw_data.left_freq),
//                    y: data.max
//                },
//                {
//                    x: parseFloat(data.obw_data.right_freq),
//                    y: data.max
//                },
//                {
//                    x: parseFloat(data.obw_data.right_freq),
//                    y: data.min
//                }
//            ];
//        }
//
//        t.postProcess(data);
//            //t.chart.data.datasets[0].data = d.data;


//
//        t.chart_data = data;
//
//            if (typeof t.chart_data.data !== 'undefined') {
//                //let chart_min = t.chart.scales['y-axis-0'].min;
//                //let chart_max = t.chart.scales['y-axis-0'].max;

//            }
//    }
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

    changeChart(data){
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
                    x: 0,
                    y: data.seek_level.data.data
                }
            ];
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

Object.assign(FieldStrengthEsmbFftMeasureResult.prototype, general_chartable);
Object.assign(FieldStrengthEsmbFftMeasureResult.prototype, esmb_fft_initiable);

