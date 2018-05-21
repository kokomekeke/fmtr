class FftFrequencyCorrMeasureHandler extends MeasureHandler {

    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV]';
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

        let t = this;
        let chart_min = data.min;
        let chart_max = data.max;
        let d = data;

        t.showCalculations(d.additional_calculation);

        t.chart_data = d;

        t.chart.data.datasets[0].data = d.data;


    }

}

Object.assign(FftFrequencyCorrMeasureHandler.prototype, general_chartable);
Object.assign(FftFrequencyCorrMeasureHandler.prototype, fft_frequency_corr_initiable);