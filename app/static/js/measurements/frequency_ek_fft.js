class FrequencyEkFftMeasureHandler extends MeasureHandler {

    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV]';
        this.unit = 'dBuV';
        this.default_options.options.scales.yAxes[0].scaleLabel =  { display: true, labelString: 'dBuV' };
    }

//    setRemainTime() {
//        $('#remain_time span').html();
//        //document.getElementById("remain_time").value = 15;
//
//        /*
//            var timeleft = 10;
//                var downloadTimer = setInterval(function(){
//                document.getElementById("remain_time").value = 10 - --timeleft;
//
//                if(timeleft <= 0)
//                clearInterval(downloadTimer);
//                },1000);
//             */
//
//    }

    postProcessData(data) {
        console.debug('FftFrequencyCorrMeasureHandler.postProcessData', data);

        let chart_min = data.min;
        let chart_max = data.max;
        this.showCalculations(data.additional_calculation);

        this.chart_data = data;

        this.chart.data.datasets[0].data = data.data;

        // Riasztasi tolerancia also es felso hatara
        this.initAndSetDataset(1, data.data_limit_max, this.unit, 'MAX limit', 'yellow');
        this.initAndSetDataset(2, data.data_limit_min, this.unit, 'MIN limit', 'red');
    }
}

Object.assign(FrequencyEkFftMeasureHandler.prototype, general_chartable);
Object.assign(FrequencyEkFftMeasureHandler.prototype, frequency_ek_fft_initiable);