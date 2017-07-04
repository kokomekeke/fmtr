class MeasureHandler {
    constructor(name, element, form_element, socket) {
        this.dataset_label = 'dBuV/m';
        this.name = name;
        this.element = element;
        this.chart = null;
        this.chart_data = [];
        this.socket = socket;
        this.form_element = form_element;
        this.form = $(this.form_element);
        this.status = false;
    }

    init() {
        this.initChart();
        this.initForm();
        this.initStream();
    }

    setLabels(labels) {
        this.chart.data.labels = labels;
        this.chart.update();
    }

    calibrateChart(data) {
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

    setStatus(status) {
        this.status = status;
        if (status) {
            this.form.find('.loader').removeClass('hidden');
            this.form.find('button[type="submit"]').attr('disabled', true);
        } else {
            this.form.find('.loader').addClass('hidden');
            // this.form.find('input, select, textarea, button').attr('disabled', false);
            this.form.find('button[type="submit"]').attr('disabled', false);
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
        $('#alerts').html('<div class="alert alert-danger">' + errs.join('<br>') + '</div>');
    }

    submitForm(action_url, success_cb, error_cb) {
        let t = this;

        if (t.status) {
            return false;
        }
        t.form.find('.has-error').removeClass('has-error');
        $('#alerts').html('');
        let data = t.form.serialize();

        t.setStatus(true);

        $.post(action_url, data, function (response) {
            if (response && typeof response.errors !== "undefined") {
                t.setStatus(false);
                t.handleErrors(response.errors);
                if (typeof error_cb !== 'undefined') {
                    error_cb(response);
                }
            } else {
                if (typeof success_cb !== 'undefined') {
                    success_cb(response);
                }
            }
        }, 'json');

        return false;
    }

    initForm() {
        let t = this;

        t.form.submit(function () {
            return t.submitForm(t.form.attr('action'));
        });
    }

    // initChart() {
    //     let ctx = document.getElementById(this.element).getContext('2d');
    //     this.chart = new Chart(ctx, {
    //         type: 'line',
    //         data: {
    //             datasets: [{
    //                 label: this.dataset_label,
    //                 fill: false,
    //                 lineTension: 0,
    //                 //backgroundColor: 'transparent',
    //                 pointRadius: 0,
    //                 pointBorderWidth: 0,
    //                 borderWidth: 1,
    //                 pointBorderColor: 'transparent',
    //                 pointBackgroundColor: 'transparent',
    //                 borderColor: 'rgba(0, 76, 153, 0.9)',
    //                 data: [70, 80],
    //             }]
    //         },
    //         options: {
    //             tooltips: {
    //                 intersect: false,
    //                 enabled: true,
    //                 mode: 'nearest',
    //                 callbacks: {
    //                     title: function(tooltipItems, data) {
    //                         return formatHertz(tooltipItems[0].xLabel);
    //                     },
    //                     label: function(tooltipItem, data) {
    //                         return tooltipItem.yLabel + ' dBuV/m';
    //                     }
    //                 }
    //             },
    //             animation: {
    //                 duration: 0
    //             },
    //             scales: {
    //                 yAxes: [{
    //                     scaleLabel: {
    //                         display: true,
    //                         labelString: 'dBuV/m'
    //                     },
    //                 }],
    //                 xAxes: [{
    //                     type: 'linear',
    //                     ticks: {
    //                         autoSkip: true,
    //                         maxTicksLimit: 20,
    //                         callback: function(value, index, values) {
    //                             return formatHertz(value);
    //                         }
    //                     }
    //                 }]
    //             }
    //         }
    //     });
    // }

    setSweepTime(sweep_time) {
        $('#sweep_time span').html(sweep_time+' ms');
    }

    showResults() {
    }

    initStream() {
        let t = this;

        this.socket.on('m_' + this.name + '_status', function (data) {
            if (data.status == 'stop') {
                t.setStatus(false);
                t.showResults();
            } else if (data.status == 'start') {
                t.calibrateChart(data);
                t.setStatus(true);
            } else if (data.status == 'error') {
                t.handleErrors(data.errors);
            }
        });

        this.socket.on('m_' + this.name, function (d) {
            if (typeof d.labels !== 'undefined') {
                t.setLabels(d.labels);
            }
            if (typeof d.sweep_time !== 'undefined') {
                t.setSweepTime(d.sweep_time);
            }
            t.chart_data = d;
            t.chart.data.datasets[0].data = d.data;
            t.chart.update();
        });
    }
}

Object.assign(MeasureHandler.prototype, general_chartable);
Object.assign(MeasureHandler.prototype, base_initiable);