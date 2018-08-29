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
        this.changeCalculations(this.activeResult.additionalCalculation);

        this.updateMarkers();
        console.log('initialization end')

    }

    initVariables(element) {
        this.element = element;
        this.title_text =
            'Név: ' + this.name + '  Tipus: ' + this.equipment_type;
        console.log('naming end')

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

    setAsHistogram(chart,data_to_display, bottom_label_values, top_label_values) {
      chart.data = {
          labels: [],//data.data_index_category,
          datasets: data_to_display
        };

      chart.options.scales= {
          xAxes: [
              {
                        //stacked:'false',
                        labelAutoFit: true,
                        scaleLabel: {
                            display: true,
                            labelString: 'Löket [kHz]'
                          },
                        labels: bottom_label_values,
                        id: "x_lower",
                        position: 'bottom',
                            barPercentage: 1,
                            categoryPercentage: 1,
                            display: true,

                            ticks: {
                                        //maxTicksLimit: 10,
                                          //suggestedMax: 100,
                                          beginAtZero: true,
                                           //labelOffset: -45

                                    }
                        },
              {
                        //stacked:'true',
                        offset: 0.333,
                        labelAutoFit: true,
                        scaleLabel: {
                            display: true,
                            labelString: 'MPX teljesítmény [dBr]'
                          },
                        labels: top_label_values, //TODO adding 1 extra value!!!
                        id: "x_upper",
                        position: 'top',
                        barPercentage: 1,
                        categoryPercentage: 1,
                        display: true,
                          gridLines: {
                            display:false
                        },
                        ticks: {
                                maxTicksLimit: 10,
                              //suggestedMax: 100,
                              beginAtZero: true,
                            //labelOffset: 15
                        }
                        }
                    ],
          yAxes: [ {
                        //stacked:'true',
                        scaleLabel: {
                            display: true,
                            labelString: 'MPX előfordulás'
                          },
                        //labels: 'Löket [kHz]',
                        id: "y_right",
                        position: 'right'
                        },
              {
                        //stacked:'true',
                        scaleLabel: {
                            display: true,
                            labelString: 'Löket előfordulás'
                          },
                        //labels: 'Löket [kHz]',
                        id: "y_left",
                        position: 'left'
                        }]
                }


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

            $('#parameters tbody').html(result.config);
            console.log('update end')


//            this.changeCalculations(data);

//        } catch (err) {
//            console.error(err);
//        }

    }

    postProcessData(ts, data) {
        console.debug('BaseMeasureResult.postProcessData', data);
        this.chart.data.datasets[0].data = data.data;
        this.chart.options.title.text = this.title_text + '  Idő: ' + ts;
    }

    changeCalculations(additional_calculation){
        try {
            console.debug('BaseMeasureResult.changeCalculations', additional_calculation);

            let calculations = null;
            let results_element = $('#results');

            calculations = additional_calculation ? additional_calculation : {}

            if(calculations) {
                let container = results_element.find('tbody');
                let rows = [];

                calculations.forEach(function (c) {
                    rows.push('<tr><th class="col-xs-4 text-right">' + c.label + '</th><td>' + c.value + '</td></tr>');
                }, this);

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
            // FIXME: Valamiért szerver oldalrol mindig egy string jon JSON lista helyett, utána kell nézni.
            let magic = activeItem.data().additionalCalculation.replace(/\'/g, "\"");
            let calcs = JSON.parse(magic);
            this.activeResult = {
                id: activeItem.data('measure-result-id'),
                title: activeItem.data('result-title'),
                result: activeItem.data('chart-data'),
                time: activeItem.data('time'),
                additionalCalculation: calcs
            };
        }else{
            this.activeResult = null;
        }
    }

    updateMarkers() {
        let instance = this.chart;
        this.chart.measureResultId = this.activeResult.id;
        $.ajax({
            type: "GET",
            url: '/markers/' + instance.measureResultId,
            success: function (response) {
                console.log('Markers fetched for measure-result:', instance.measureResultId, response);
                instance.marker.points = response;
                instance.render();
            },
            dataType: 'json',
            contentType: 'application/json'
        });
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

            that.updateMarkers();

            console.log('Change to measure-result', that.activeResult.id);

            that.changeChart(that.activeResult);
            that.changeCalculations(that.activeResult.additionalCalculation);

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
        this.chart.data.datasets[0].data = data.chart;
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

    postProcessData(ts, data) {
        console.debug('OccupancyHpMeasureResult.postProcessData', data);
        this.chart.data.datasets[0].data = data.chart;
    }
}

Object.assign(OccupancyHpMeasureResult.prototype, general_chartable);
Object.assign(OccupancyHpMeasureResult.prototype, occupancy_hp_initiable);


class NardaMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';
    }

    postProcessData(ts, data) {
        console.debug('NardaMeasureResult.postProcessData', data);
        this.chart.data.datasets[0].data = data.chart;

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
Object.assign(AntennaRotatorMeasureResult.prototype, antenna_rotator_initiable);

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

class FieldStrengthEsmbMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';

    }

    postProcessData(ts, data) {
        console.debug('FieldStrengthEsmbMeasureResult.postProcessData', data);
        this.chart.data.labels = data.labels;

        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;

        this.chart.data.datasets[0].data = data.data;
    }
}

Object.assign(FieldStrengthEsmbMeasureResult.prototype, general_chartable);
Object.assign(FieldStrengthEsmbMeasureResult.prototype, field_strength_esmb_initiable);

class FieldStrengthEkMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';

    }

    postProcessData(ts, data) {
        console.debug('FieldStrengthEkMeasureResult.postProcessData', data);
        this.chart.data.labels = data.labels;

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
        this.chart.data.datasets[0].label = 'N';
        this.chart.data.datasets[1].data = data.data_h;
        this.chart.data.datasets[1].label = 'E';
        this.setXAxisAsTime(this.chart.options);
    }

}

Object.assign(GpsRequestMeasureResult.prototype, general_chartable);
Object.assign(GpsRequestMeasureResult.prototype, gps_request_initiable);

class DuodemMeasureResult extends BaseMeasureResult {
    //TODO one chart enough
    //TODO multiple X axis required!!!
    postProcessData(ts, data) {
        var labeling=JSON.stringify((data.data_index_category));
        console.log('data from json'+labeling);


        var distIndex = {
            label: 'Index',
            xAxisID: 'x_lower',
            yAxisID: 'y_left',
            backgroundColor: 'rgba(99, 132, 0, 0.8)',
            borderWidth: 0,
              data: data.chart_index_histo
            };

        var distMpxFast = {
            label: 'MPX FAST',
            xAxisID: 'x_upper',
            yAxisID: 'y_right',
            backgroundColor: 'rgba(0, 99, 132, 0.4)',
            borderWidth: 0,
              data: data.chart_fast_avg_histo
            };

        var distMpxItu = {
            label: 'MPX ITU',
            xAxisID: 'x_upper',
            yAxisID: 'y_right',
            backgroundColor: 'rgba(200, 0, 132, 0.4)',
            borderWidth: 0,
              data: data.chart_itu_avg_histo
            };


        //this.chart.options=chartOptions;

        this.setAsHistogram(this.chart,[distIndex, distMpxFast, distMpxItu], data.data_index_category, data.data_mpx_category);
        //this.setXAxisAsTime(this.chart.options);
    }
}

Object.assign(DuodemMeasureResult.prototype, general_chartable);
Object.assign(DuodemMeasureResult.prototype, duodem_histogram);

class SatTandbergMeasureResult extends GpsRequestMeasureResult {

}

Object.assign(SatTandbergMeasureResult.prototype, general_chartable);
Object.assign(SatTandbergMeasureResult.prototype, sat_tandberg_initiable);


class FieldStrengthEsmbFftMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';
    }

    postProcessData(ts, data) {
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.data.labels = data.labels;

        this.chart.data.datasets[0].data = data.chart;

    }
}

Object.assign(FieldStrengthEsmbFftMeasureResult.prototype, general_chartable);
Object.assign(FieldStrengthEsmbFftMeasureResult.prototype, esmb_fft_initiable);

class EsmbFftFrequencyCorrMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';
    }

    postProcessData(ts, data) {
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.data.labels = data.labels;

        this.chart.data.datasets[0].data = data.chart;

    }
}

Object.assign(EsmbFftFrequencyCorrMeasureResult.prototype, general_chartable);
Object.assign(EsmbFftFrequencyCorrMeasureResult.prototype, esmb_fft_frequency_corr_initiable);

class FftFrequencyCorrMeasureResult extends BaseMeasureResult{
    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';
    }

    postProcessData(ts, data) {
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.data.labels = data.labels;

        this.chart.data.datasets[0].data = data.chart;
    }
}

Object.assign(FftFrequencyCorrMeasureResult.prototype, general_chartable);
Object.assign(FftFrequencyCorrMeasureResult.prototype, fft_frequency_corr_initiable);

class FrequencyEkFftMeasureResult extends BaseMeasureResult{

    initVariables(element) {
        super.initVariables(element);
        this.default_options.data.datasets[0].label = 'Field strength';
    }

    postProcessData(ts, data) {
        this.chart.options.scales.yAxes[0].ticks.min = data.min;
        this.chart.options.scales.yAxes[0].ticks.max = data.max;
        this.chart.data.labels = data.labels;

        this.chart.data.datasets[0].data = data.chart;
    }
}

Object.assign(FrequencyEkFftMeasureResult.prototype, general_chartable);
Object.assign(FrequencyEkFftMeasureResult.prototype, frequency_ek_fft_initiable);