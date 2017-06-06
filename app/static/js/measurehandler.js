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
        let t = this;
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
            legend: {
                show: false
            },
            axis: {
                y: {
                    label: 'dBuV/m'
                },
                x: {
                    label: 'Frekvencia',
                    tick: {
                        //count: 10,
                        centered: true,
                        culling: true,
                        format: function (x) {
                            if (x > 1000) {
                                return Math.round(x/10)/100 + ' kHz';
                            }
                            return Math.round(x) + ' Hz';
                        }
                    }
                }
            },
            point: {
                show: false
            },
            bindto: this.element,
            data: {
                json: [],
                keys: {
                    value: ['value']
                },
                names: {
                    value: 'dBuV/m'
                }
            }
        });
    }

    initStream() {
        let t = this;

        this.socket.on('m_'+this.name, function(data) {
            console.log(data);
            t.chart.load({
                json: data,
                keys: {
                    value: ['value'],
                    x: 'freq'
                }
            });
        });
    }

}