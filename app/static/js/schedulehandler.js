class ScheduleHandler {
    constructor(button, modal_element, form_element, action) {
        this.button = button;
        this.modal_element = modal_element;
        this.modal = $(this.modal_element);
        this.form_element = form_element;
        this.form = $(this.form_element);
        this.lastEventOrigin = null;

        if(action === null){
            this.action = this.form.attr('action');
        }else{
            this.action = action;
        }

        this.initButton();
        this.initForm();

        this.callbacks = {
            'ajax_success': [],
            'ajax_error': [],
        }
    }

    handleErrors(errors) {
        let errs = [];
        for (let field in errors) {
            $('#' + field).closest('.form-group').addClass('has-error');
            if (typeof errors[field] == 'object') {
                errs.push(errors[field].join('<br>'));
            } else {
                errs.push(errors[field]);
            }
        }
        $('#schedule-alerts').html('<div class="alert alert-danger">' + errs.join('<br>') + '</div>');
    }

    setStatus(status) {
        this.status = status;
        if (status) {
            this.form.find('.loader').removeClass('hidden');
            this.form.find('.schedule-form-container:visible').find('input, select, textarea, button').attr('disabled', true);
        } else {
            this.form.find('.loader').addClass('hidden');
            this.form.find('.schedule-form-container:visible').find('input, select, textarea, button').attr('disabled', false);
        }
    }

    // TODO: ilyet sose csinalunk, de sajnos az az informacio elveszett hogy mi a tipus kodja
    setModel(model){
        let t = this.resolveScheduleType(model.type);
        this.form.find('#sched_type')[0].options.selectedIndex = t;
        if (t === 0) {
            this.form.find('#sched_date_run_date').attr('value', model.start_date);
        } else if (t === 1) {
            this.form.find('#sched_interval_start_date').attr('value', model.start_date);
            this.form.find('#sched_interval_end_date').attr('value', model.end_date);
            this.form.find('#sched_interval_period_value').attr('value', model.period_value);
            this.form.find('#sched_interval_period_unit').attr('value', model.period_unit);
        } else {
            this.form.find('#sched_infinite_start_date').attr('value', model.start_date);
            this.form.find('#sched_interval_period_value').attr('value', model.period_value);
            this.form.find('#sched_interval_period_unit').attr('value', model.period_unit);
        }




        console.log('shedule-handler set model', model);
    }
    resolveScheduleType(value) {
        let scheduleTypeOptionsList = ['date', 'interval', 'infinite'];
        let result = '';
        if (value === 'Exact date') result = 'date';
        else if (value === 'Végtelen') result = 'infinite';
        else result = 'interval';
        return scheduleTypeOptionsList.indexOf(result);
    }


    getFormData() {
        return this.form.serializeJSON();
    }

    getFormAction(selected_button) {
        if(typeof this.action === 'function'){
            return this.action(selected_button, this.modal, this.form);
        }

        return this.action;
    }

    initForm() {
        let t = this;

        t.form.find('#sched_type').change(function() {
            $('.schedule-form-container').find('input, select, textarea').attr('disabled', true);
            $('.schedule-form-container').hide();
            $('#schedule-form-' + $(this).val()).show();
            $('#schedule-form-' + $(this).val()).find('input, select, textarea').attr('disabled', false);
        });

        t.form.find('#sched_type').change();

        t.form.submit(function () {
            if (t.status) {
                return false;
            }
            t.form.find('.has-error').removeClass('has-error');
            $('#schedule-alerts').html('');

            let data = jQuery.param(t.getFormData());

            t.setStatus(true);

            $.post(t.action, data, function (response) {
                if (response && typeof response.errors !== "undefined") {
                    t.setStatus(false);
                    t.handleErrors(response.errors);

                    t.dispatchEvent('ajax_error', {response: response, lastEventOrigin: t.lastEventOrigin});
                } else if (response && response.status === 1) {
                    t.setStatus(false);
                    if (typeof response.message !== 'undefined') {
                        $('#schedule-alerts').html('<div class="alert alert-success">' + response.message + '</div>');
                    }

                    t.dispatchEvent('ajax_success', {response: response, lastEventOrigin: t.lastEventOrigin});
                }
            }, 'json');

            return false;
        });
    }

    initButton() {
        let t = this;
        this.button.click(function() {
            t.modal.modal('show');
            t.action = t.getFormAction($(this));
            t.lastEventOrigin = $(this);
        });
    }

    dispatchEvent(event, args){
        for(let key in this.callbacks[event]){
            this.callbacks[event][key](args);
        }
    }

    on(event, callback){
        if(typeof this.callbacks[event] === 'undefined'){
            throw new ReferenceError('Event ('+event+') is not allowed!');
        }

        this.callbacks[event].push(callback);
    }
}

class ChartScheduleHandler extends ScheduleHandler{
    constructor(chart, modal_element, form_element, action) {
        super(chart.form.find('button.schedule'), modal_element, form_element, action);

        this.chart = chart;
    }

    getFormData() {
        let data = super.getFormData();
        let chart_data = this.chart.form.serializeJSON();
        for(let key in chart_data) {
            data['chart_data_' + key] = chart_data[key];
        }

        return data;
    }

    initButton() {
        let t = this;
        this.button.click(function() {
            t.lastEventOrigin=$(this);
            t.chart.submitForm($(this), true, function() {
                t.modal.modal('show');
            });
        });
    }
}
