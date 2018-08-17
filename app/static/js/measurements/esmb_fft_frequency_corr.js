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

Object.assign(EsmbFftFrequencyCorrMeasureHandler.prototype, general_chartable);
Object.assign(EsmbFftFrequencyCorrMeasureHandler.prototype, esmb_fft_frequency_corr_initiable);