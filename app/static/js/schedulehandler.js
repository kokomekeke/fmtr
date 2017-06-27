class ScheduleHandler {
    constructor(name, chart, modal_element, form_element) {
        this.name = name;
        this.chart = chart;
        this.modal_element = modal_element;
        this.modal = $(this.modal_element);
        this.form_element = form_element;
        this.form = $(this.form_element);

        this.initForm();

        let t = this;
        this.chart.form.find('button.schedule').click(function() {
            t.chart.submitForm(t.chart.form.data('validate-action'), function() {
                t.chart.setStatus(false);
                t.modal.modal('show');
            }, function() {
            });
        });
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
            let data = t.form.serializeJSON();
            let chart_data = t.chart.form.serializeJSON();
            for(let key in chart_data) {
                data['chart_data_' + key] = chart_data[key];
            }

            data = jQuery.param(data);

            t.setStatus(true);

            $.post(t.form.attr('action'), data, function (response) {
                if (response && typeof response.errors !== "undefined") {
                    t.setStatus(false);
                    t.handleErrors(response.errors);
                } else if (response && response.status === 1) {
                    t.setStatus(false);
                    if (typeof response.message !== 'undefined') {
                        $('#schedule-alerts').html('<div class="alert alert-success">' + response.message + '</div>');
                    }
                }
            }, 'json');

            return false;
        });
    }
}
