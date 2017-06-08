class MeasureHandler {
    constructor(name, element, form_element, socket) {
        this.name = name;
        this.element = element;
        this.socket = socket;
        this.form_element = form_element;
        this.form = $(this.form_element);
        this.status = false;

        this.initChart();
        this.initForm();
        this.initStream();
    }

    calibrateChart() {
        return;
    }

    setStatus(status) {
        this.status = status;
        if (status) {
            this.form.find('.loader').removeClass('hidden');
            this.form.find('input, select, textarea, button').attr('disabled', true);
        } else {
            this.form.find('.loader').addClass('hidden');
            this.form.find('input, select, textarea, button').attr('disabled', false);
        }
    }

    initForm() {
        let t = this;
        t.form.submit(function () {
            if (t.status) {
                return false;
            }
            t.form.find('.has-error').removeClass('has-error');
            $('#alerts').html('');
            let data = t.form.serialize();

            t.setStatus(true);

            $.post(t.form.attr('action'), data, function (response) {
                if (response && typeof response.errors !== "undefined") {
                    t.setStatus(false);
                    let errors = [];
                    for (let field in response.errors) {
                        $('#' + field).closest('.form-group').addClass('has-error');
                        errors.push(response.errors[field]);
                    }
                    $('#alerts').html('<div class="alert alert-danger">' + errors.join('<br>') + '</div>');
                } else {
                    t.calibrateChart();
                }

            }, 'json');
            return false;
        });
    }

    initChart() {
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
                        count: 10,
                        centered: true,
                        culling: {
                            max: 10
                        },
                        format: function (x) {
                            if (x > 1000) {
                                return Math.round(x / 10) / 100 + ' kHz';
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

        this.socket.on('m_' + this.name + '_status', function (data) {
            if (data.status == 'stop') {
                t.setStatus(false);
            } else if (data.status == 'start') {
                t.setStatus(true);
            }
        });

        this.socket.on('m_' + this.name, function (data) {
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

class FieldStrengthHPMeasureHandler extends MeasureHandler {
    initChart() {
        this.chart = c3.generate({
            legend: {
                show: false
            },
            axis: {
                y: {
                    label: 'dBuV/m'
                },
                x: {
                    label: 'Idő',
                    type: 'timeseries',
                    tick: {
                        rotate: 30,
                        //count: 10,
                        //centered: true,
                        //culling: {
                            //max: 10
                        //},
                        format: '%H:%M:%S'
                    }
                }
            },
            point: {
                show: false
            },
            bindto: this.element,
            data: {
                xFormat: '%Y-%m-%d %H:%M:%S',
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

    calibrateChart() {
        let now = new Date();
        let start = new Date(now.getTime() - 1000);
        let end = new Date(start.getTime() + parseInt($('#interval').val())*1000 + 1000);
        console.log($('#interval').val());
        console.log(start, end);
        this.chart.axis.min({x: start});
        this.chart.axis.max({x: end});

    }

    initStream() {
        let t = this;

        this.socket.on('m_' + this.name + '_status', function (data) {
            if (data.status == 'stop') {
                t.setStatus(false);
            } else if (data.status == 'start') {
                t.setStatus(true);
            }
        });

        this.socket.on('m_' + this.name, function (data) {
            


            t.chart.load({
                json: data,
                keys: {
                    value: ['value'],
                    x: 'datetime'
                }
            });
        });
    }
}