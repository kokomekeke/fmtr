

class MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        this.dataset_label = 'Térerősség [dBuV/m]';
        this.name = name;
        this.element = element;
        this.chart = null;
        this.chart_data = [];
        this.socket = socket;
        this.form_element = form_element;
        this.form = $(this.form_element);
        this.results_element = results_element ? $(results_element) : null;
        this.status = false;
        this.measureRunId = null;
        console.debug('New MeasureHandler', this.name, this.dataset_label)
    }

    init() {
        console.debug('MeasureHandler[' + this.name + ']','initialize ...');
        this.initChart();
        this.initForm();
        this.initStream();
        this.postProcessData(this.chart_data);
    }

    setLabels(labels) {
        console.debug('MeasureHandler[' + this.name + ']','set labels', labels);
        this.chart.data.labels = labels;
        this.chart.update();
    }

    calibrateChart(data) {
        console.debug('MeasureHandler[' + this.name + ']','calibrate data', data);
        if (typeof data.labels !== 'undefined') {
            this.setLabels(data.labels);
        }
        if (typeof data.min !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.min = data.min;
        }
        if (typeof data.max !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.max = data.max;
        }

        this.chart.update();
    }

    updateData(data) {
        console.debug('MeasureHandler[' + this.name + ']', 'update', data)
        if (typeof data.config !== 'undefined') {
            $('tbody#parameters').html(data.config);
        }

        if (typeof data.sweep_time !== 'undefined' && document.getElementById("sweep_time") !== null) {
            document.getElementById("sweep_time").value = data.sweep_time;
        }
    }

    setStatus(status) {
        if (!status) {
            this.measureRunId = null;
        }

        
/*
        this.status = status;
        if (status) {
            this.form.find('.loader').removeClass('hidden');
            this.form.find('button[type="submit"]').attr('disabled', true);
        } else {
            this.form.find('.loader').addClass('hidden');
            // this.form.find('input, select, textarea, button').attr('disabled', false);
            this.form.find('button[type="submit"]').attr('disabled', false);
        }
*/
    }

    handleErrors(errors) {
        console.debug('MeasureHandler[' + this.name + ']','handle errors', errors);

        let errs = [];
        for (let field in errors) {
            $('#' + field).closest('.form-group').addClass('has-error');
            if (typeof errors[field] == 'object') {
                errs.push(errors[field].join('<br>'));
            } else {
                errs.push(errors[field]);
            }
        }
        $('#alerts').html('<div class="alert alert-danger">' + errs.join('<br>') + '</div>');
    }

    handleSuccess(message) {
        console.debug('MeasureHandler[' + this.name + ']','handle success', message);

        $('#alerts').html('<div class="alert alert-success">' + message + '</div>');
    }

    submitForm(button, only_validating, success_cb, error_cb) {
        console.debug('MeasureHandler[' + this.name + ']','submit form ...');

        let t = this;
        let action_url;

        if (typeof only_validating === 'undefined') {
            only_validating = false;
        }

        if (!only_validating) {
            t.measureRunId = null;
            if (t.status) {
                return false;
            }
            t.setStatus(true);

            action_url = t.form.attr('action');
        } else {
            action_url = t.form.data('validate-action');
        }

        t.form.find('.has-error').removeClass('has-error');
        $('#alerts').html('');

        let data = t.form.serialize();

        if(button){
            data += '&' + encodeURI(button.attr('name')) + '=' + encodeURI(button.attr('value'));
        }


        $.post(action_url, data, function (response) {
            if (response && typeof response.errors !== "undefined") {
                if (!only_validating) {
                    t.setStatus(false);
                }
                t.handleErrors(response.errors);
                if (typeof error_cb !== 'undefined') {
                    error_cb(response);
                }
            } else {
                if(typeof response.message !== 'undefined'){
                    t.handleSuccess(response.message);
                }
                if (typeof success_cb !== 'undefined') {
                    success_cb(response);
                }
                if(typeof response.link !== 'undefined'){
                    window.location.href = response.link;
                }
            }
        }, 'json');

        return false;
    }

    initForm() {
        console.debug('MeasureHandler[' + this.name + ']','init form');

        let t = this;
        t.form.find('button[type="submit"]').on('click', function(){
           return  t.submitForm($(this));
        });
    }

    setSweepTime(sweep_time) {
        console.debug('MeasureHandler[' + this.name + ']','set sweep time', sweep_time);

        $('#sweep_time span').html(sweep_time+' ms');
    }

    showIndicators(indicators){
        console.debug('MeasureHandler[' + this.name + ']','show indicators', indicators);
        $.each(indicators, function(index, indicator) {
            let indicator_field = $('#'+index);
            if(indicator_field.length ){
                indicator_field.val(indicator.value);
            }
        });
    }

    showCalculations(calculations){
        console.debug('MeasureHandler[' + this.name + ']','show calculations', calculations);

        if(this.results_element && calculations){
            //this.results_element.show();
            let container = this.results_element.find('tbody');
            let rows = [];

            for(let key in calculations){
                if (key.includes('meas_name_')){
                    rows.push('<tr class="info"><th class="lead" colspan="2">' + calculations[key].value + '</th></tr>')
                } else {
                    rows.push('<tr><th class="col-xs-4 text-right">' + calculations[key].label + '</th><td>' + calculations[key].value + '</td></tr>')
                }
            }

            container.html(rows);
        }
    }

    initStream() {
        console.debug('MeasureHandler[' + this.name + ']','initialize stream');
        let t = this;

        this.socket.on('m_' + this.name + '_status', function (data) {
            if (data.status == 'stop') {
                t.setStatus(false);
            } else if (data.status == 'start') {
                if (t.measureRunId === null) {
                    t.measureRunId = data.measure_run_id;
                    console.debug('Open channel to', t.name, t.measureRunId);
                }
                t.calibrateChart(data);
                t.setStatus(true);
            } else if (data.status == 'error') {
                t.handleErrors(data.errors);
            }
        });

        this.socket.on('m_' + this.name, function (d) {


            if (t.measureRunId !== d.measure_run_id) return;

//            if (typeof d.additional_calculation !== 'undefined' || typeof d.sweep_time !== 'undefined') {
                let calculations = d.additional_calculation ? d.additional_calculation : {};




//                if(d.sweep_time){
//                    calculations['sweep_time'] = {
//                        'label': 'Sweep time',
//                        'value': d.sweep_time + ' s',
//                    };
//                }

                t.showIndicators(d.indicators)
                t.showCalculations(calculations);
//            }
            t.postProcessData(d);


            t.chart_data = d;
            t.calibrateChart(d);
            t.updateData(d);
        });
    }

    postProcessData(data) {
        this.chart.data.datasets[0].data = data.chart;
    }
}

Object.assign(MeasureHandler.prototype, general_chartable);
Object.assign(MeasureHandler.prototype, base_initiable);