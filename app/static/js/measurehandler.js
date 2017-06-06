class MeasureHandler {
    constructor (name, element, form_element, socket) {
        this.name = name;
        this.element = element;
        this.socket = socket;
        this.form_element = form_element;

        this.initChart();
        this.initForm();
        this.initStream();
    }

    initForm() {
        $(this.form_element).submit(function() {
            let form = $(this);
            form.find('.has-error').removeClass('has-error');
            $('#alerts').html('');
            $.post(form.attr('action'), form.serialize(), function(response) {
                if (response && response.errors !== "undefined") {
                    let errors = [];
                    for(let field in response.errors) {
                        $('#' + field).closest('.form-group').addClass('has-error');
                        errors.push(response.errors[field]);
                    }
                    $('#alerts').html('<div class="alert alert-danger">' + errors.join('<br>') + '</div>');
                }
            }, 'json');
            return false;
        });
    }

    initChart() {
        console.log('sdf');
        this.chart = c3.generate({
            point: {
                show: false
            },
            bindto: this.element,
            data: {
                json: [],
                keys: {
                    value: ['dbm']
                }
            }
        });
    }

    initStream() {
        let t = this;

        this.socket.on('m_'+this.name, function(data) {
            t.chart.load({
                json: data
            });
        });
    }

}