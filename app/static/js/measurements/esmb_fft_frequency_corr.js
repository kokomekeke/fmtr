class EsmbFftFrequencyCorrMeasureHandler extends MeasureHandler {

    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV/m]';
    }

//    setRemainTime() {
//        $('#remain_time span').html();
//        var delayTimer = setInterval(function(){
//            $('#remain_time span').html();
//        },1000);
//        //document.getElementById("remain_time").value = 15;
//
//        /*
//            var timeleft = 10;
//                var downloadTimer = setInterval(function(){
//                document.getElementById("remain_time").value = 10 - --timeleft;
//
//                if(timeleft <= 0)
//                clearInterval(downloadTimer);
//
//             */
//
//    }

    postProcessData(data) {
        console.debug('EsmbFftFrequencyCorrMeasureHandler.postProcessData', data);

        let t = this;
        let chart_min = data.min;
        let chart_max = data.max;
        let d = data;

        t.showCalculations(d.additional_calculation);

        t.chart_data = d;

        t.chart.data.datasets[0].data = d.data;

        t.chart.data.datasets[1].data = [
            {
                x: d.left_freq,
                y: chart_min
            },
            {
                x: d.left_freq,
                y: chart_max
            },
            {
                x: d.right_freq,
                y: chart_max
            },
            {
                x: d.right_freq,
                y: chart_min
            }
        ];

        t.chart.data.datasets[2].data = [
            {
                x: d.seek_freq,
                y: d.seek_level
            }
        ];
    }

}

Object.assign(EsmbFftFrequencyCorrMeasureHandler.prototype, general_chartable);
Object.assign(EsmbFftFrequencyCorrMeasureHandler.prototype, esmb_fft_frequency_corr_initiable);