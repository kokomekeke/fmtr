var global_k_factor;
var global_ref_level_normalized;
var global_ref_level_f;
var ref_level_default;
var global_inp_att_f;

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
        this.channelBound = false;
        this.dataset_limit_prototype = {
            fill: false,
            lineTension: 0,
            pointRadius: 0,
            pointBorderWidth: 0,
            borderWidth: 1,
            pointBorderColor: 'transparent',
            pointBackgroundColor: 'transparent',
            borderColor: 'rgba(0, 76, 153, 0.9)',
            data: [],
        };
        console.debug('New MeasureHandler', this.name, this.dataset_label);
    }

    init() {
        console.log('MeasureHandler[' + this.name + ']', 'initialize ...');
        this.chart = this.initChart(this.element, Object.assign({}, this.default_options));
        this.initForm();
        this.initStream();
        this.postProcessData(this.chart_data);
    }

    /**
     Ha igazra állítjuk, akkor csak az utána következőleg elindított mérést adja ki a grafikonra.
     */
    setChannelBound(value) {
        this.channelBound = value;
    }

    setLabels(labels) {
        console.debug('MeasureHandler[' + this.name + ']', 'set labels', labels);
        this.chart.data.labels = labels;
        this.chart.update();
    }

    calibrateChart(data) {
        console.debug('MeasureHandler[' + this.name + ']', 'calibrate data', data);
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

    setStatus(status, measureRunId) {
        if (!status) {
            console.debug('Close channel to', this.name, this.measureRunId);
            this.measureRunId = null;
        }


        if (measureRunId !== undefined && this.measureRunId === null && this.status === true) {
            this.measureRunId = measureRunId;
            console.debug('Open channel to', this.name, this.measureRunId);
        }

        this.status = status;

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
        console.debug('MeasureHandler[' + this.name + ']', 'handle errors', errors);

        let errs = [];
        for (let field in errors) {
            $('#' + field).closest('.form-group').addClass('has-error');
            if (typeof errors[field] === 'object') {
                errs.push(errors[field].join('<br>'));
            } else {
                errs.push(errors[field]);
            }
        }
        $('#alerts').html('<div class="alert alert-danger">' + errs.join('<br>') + '</div>');

        let event = new CustomEvent("current_meas_state_changed", {
            compose: true, bubbles: true, detail: {
                job_running: false
            }
        });
        dispatchEvent(event);
    }

    handleSuccess(message) {
        console.debug('MeasureHandler[' + this.name + ']', 'handle success', message);

        $('#alerts').html('<div class="alert alert-success">' + message + '</div>');
    }

    submitForm(button, only_validating, success_cb, error_cb) {
        console.log('MeasureHandler[' + this.name + ']', 'submit form ...');

        let t = this;
        let action_url;

        if (typeof only_validating === 'undefined') {
            only_validating = false;
        }

        if (!only_validating) {
            t.setStatus(true);
            action_url = t.form.attr('action');
        } else {
            action_url = t.form.data('validate-action');
        }

        t.form.find('.has-error').removeClass('has-error');
        $('#alerts').html('');

        let data = t.form.serialize();

        if (button) {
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
                if (typeof response.message !== 'undefined') {
                    t.handleSuccess(response.message);
                }
                if (typeof success_cb !== 'undefined') {
                    success_cb(response);
                }
                if (typeof response.link !== 'undefined') {
                    window.location.href = response.link;
                }
            }
        }, 'json');

        return false;
    }

    initForm() {
        console.log('MeasureHandler[' + this.name + ']', 'init form');

        let t = this;
        t.form.find('button[type="submit"]').on('click', function () {

            return t.submitForm($(this));
        });
    }

    setSweepTime(sweep_time) {
        console.debug('MeasureHandler[' + this.name + ']', 'set sweep time', sweep_time);

        $('#sweep_time span').html(sweep_time + ' ms');
    }


    showIndicators(indicators) {
        console.debug('MeasureHandler[' + this.name + ']', 'show indicators', indicators);
        $.each(indicators, function (index, indicator) {
            let indicator_field = $('#' + index);
            if (indicator_field.length) {
                indicator_field.val(indicator.value);
            }
        });
    }

    showCalculations(calculations) {
        console.debug('MeasureHandler[' + this.name + ']', 'show calculations', calculations);

        if (this.results_element && calculations) {
            //this.results_element.show();
            let container = this.results_element.find('tbody');
            let rows = [];

            for (let key in calculations) {
                if (key.includes('meas_name_')) {
                    rows.push('<tr class="info"><th class="lead" colspan="2">' + calculations[key].value + '</th></tr>')
                } else {
                    rows.push('<tr><th class="col-xs-4 text-right">' + calculations[key].label + '</th><td>' + calculations[key].value + '</td></tr>')
                }
            }

            container.html(rows);
        }
    }

    initStream() {
        console.debug('MeasureHandler[' + this.name + ']', 'initialize stream');
        let t = this;

        this.socket.on('m_' + this.name + '_status', function (data) {
            t.onStateSocket(data)
        });

        this.socket.on('m_' + this.name, function (d) {
            t.onDataSocket(d);
        });
    }

    postProcessData(data) {
        this.chart.data.datasets[0].data = data.chart;
    }

    onDataSocket(data) {
        let event = new CustomEvent("current_context_changed", {
            compose: true,
            bubbles: true,
            detail: data.context
        });
        dispatchEvent(event);

        if (this.channelBound) {
            if (data.measure_run_id !== this.measureRunId) {
                console.debug('Trying to handle message from channel[', data.measure_run_id, '] on channel[', this.measureRunId, ']');
                return;
            }
        }

        this.chart.resultId = data.result_id;
        if ($('#markers') && $('#markers').length) {
            $('#markers')[0].measureResultId = data.result_id;
        }

        this.postProcessData(data);

        let calculations = data.additional_calculation ? data.additional_calculation : {};
        this.showCalculations(calculations);
        this.showIndicators(data.indicators);

        this.chart_data = data;
        this.calibrateChart(data);
        this.updateData(data);
    }

    getMaxOfJson(jsonalreadyparsed, property) {
        var max = null;
        for (var i = 0; i < jsonalreadyparsed.length; i++) {

            if (max == null) {

                max = jsonalreadyparsed[i][property];

            } else {

                if (parseFloat(jsonalreadyparsed[i][property]) > max) {

                    max = jsonalreadyparsed[i][property];

                }

            }

        }
        return max;
    }

    getMinOfJson(jsonalreadyparsed, property) {
        var min = null;
        for (var i = 0; i < jsonalreadyparsed.length; i++) {

            if (min == null) {

                min = jsonalreadyparsed[i][property];

            } else {

                if (parseFloat(jsonalreadyparsed[i][property]) < min) {

                    min = jsonalreadyparsed[i][property];

                }

            }

        }
        return min;
    }

    initAndSetDataset(index, data, label, title, color, yaxis) {
        if (data) {
            let dataset = JSON.parse(JSON.stringify(this.dataset_limit_prototype));
            if (yaxis != undefined) {
                //this.chart.data.datasets[index].yAxisID=yaxis;
                //this.default_options.data.datasets[index].yAxisID='left_axis';
                dataset.yAxisID = yaxis; //by default we set alert only the major excited signa
            }
            dataset.data = data;
            dataset.label = label;
            dataset.title = title;
            dataset.borderColor = color;
            this.chart.data.datasets[index] = dataset;
            // console.log('limit set end:');


//            if (this.chart.data.datasets[index]) {
//                this.chart.data.datasets.push(dataset);
//            } else {
//                this.chart.data.datasets[index].data = data;
//            }
        }
    }

    onStateSocket(data) {
        if (data.status == 'stop') {
            this.setStatus(false);

//            if (this.channelBound) {
//                if (data.measure_run_id === this.measureRunId) {
            let event = new CustomEvent("current_meas_state_changed", {
                compose: true,
                bubbles: true,
                detail: {
                    job_running: false
                }
            });
            dispatchEvent(event);
//                }
//            }
            let measureFinishedEvent = new CustomEvent("MEASURE_FINISHED", {
                compose: true,
                bubbles: true,
                detail: {
                    measure_id: data.measure_id
                }
            });
            dispatchEvent(measureFinishedEvent);


        } else if (data.status === 'start') {
            this.calibrateChart(data);
            this.setStatus(true, data.measure_run_id);

            if (this.channelBound) {
                if (data.measure_run_id === this.measureRunId) {
                    let event = new CustomEvent("current_meas_state_changed", {
                        compose: true,
                        bubbles: true,
                        detail: {
                            job_running: true
                        }
                    });
                    dispatchEvent(event);
                }
            }
        } else if (data.status === 'alert_over') {
            this.calibrateChart(data);
            this.setStatus(true, data.measure_run_id);

            if (this.channelBound) {
                if (data.measure_run_id === this.measureRunId) {
                    let event = new CustomEvent("current_meas_state_changed", {
                        compose: true,
                        bubbles: true,
                        detail: {
                            job_running: true,
                            alert_state_over: true
                        }
                    });
                    dispatchEvent(event);
                }
            }

        } else if (data.status === 'alert_under') {
            this.calibrateChart(data);
            this.setStatus(true, data.measure_run_id);

            if (this.channelBound) {
                if (data.measure_run_id === this.measureRunId) {
                    let event = new CustomEvent("current_meas_state_changed", {
                        compose: true,
                        bubbles: true,
                        detail: {
                            job_running: true,
                            alert_state_under: true
                        }
                    });
                    dispatchEvent(event);
                }
            }
        } else if (data.status === 'alert_normal') {
            this.calibrateChart(data);
            this.setStatus(true, data.measure_run_id);

            if (this.channelBound) {
                if (data.measure_run_id === this.measureRunId) {
                    let event = new CustomEvent("current_meas_state_changed", {
                        compose: true,
                        bubbles: true,
                        detail: {
                            job_running: true,
                            alert_state_normal: true
                        }
                    });
                    dispatchEvent(event);
                }
            }

        } else if (data.status === 'error') {
            this.handleErrors(data.errors);
        }

    }
}

//TODO avoid the usage of the jquery variables, use local variables
//this function sens the antenna selection
function refreshAntennaFactor(antenna) {
    var response_obj;
    //$('#antenna').bind('keyup mouseup change', function(){
    //var selected_status = $('#antenna').val();
    //var status_text = (selected_status);

    $.ajax({
        url: '/get_k_factor',
        data: $('#antenna'),
        type: 'POST',
        success: function (response) {
            response_obj = $.parseJSON(response);
            console.log(response_obj);
            global_k_factor = Number(response_obj.k_factor);
            global_ref_level_normalized = global_k_factor + 107; //set to 0DBM the ref level by default
            ref_level_default = global_ref_level_normalized;
            global_ref_level_f = global_ref_level_normalized - global_k_factor - 107;
            console.log('antenna changing' + global_ref_level_f);
            document.getElementById("ant_k_fact").value = global_k_factor;
            document.getElementById("ref_level_f").value = global_ref_level_f;
            document.getElementById("ref_level_normalized").value = global_ref_level_normalized;
        },
        error: function (error) {
            console.log('gaz van');
        }
    });
    //TODO put values into html gui, initialize
}

function calculateMinimumNormalizedReference(k_factor) {
	let k_factor_number;
	if (typeof k_factor === "number") k_factor_number = k_factor;
	else k_factor_number = parseFloat(document.getElementById(k_factor).value);
	return k_factor + 77;
}

function calculateMaximumNormalizedReference(k_factor) {
	let k_factor_number;
	if (typeof k_factor === "number") k_factor_number = k_factor;
	else k_factor_number = parseFloat(document.getElementById(k_factor).value);
	return k_factor_number + 127;
}

function refreshNormalizedReference() {
	let kFactor = Number(document.getElementById("ant_k_fact").value);
	let maximum = kFactor + 127;
	let minimum = kFactor + 77;
	let refLevelNormalizedCurrent = Number(document.getElementById("ref_level_normalized").value);
	let refLevel = refLevelNormalizedCurrent - kFactor - 107;
	let attenuator = refLevel + 30;
	document.getElementById("ref_level_normalized").setAttribute("min", minimum);
	document.getElementById("ref_level_normalized").setAttribute("max", maximum);
	
    document.getElementById("ref_level_f").value = refLevel;
    document.getElementById("inp_att_f").value = attenuator;
}

/*
TODO: ?REMOVE?

//TODO avoid the usage of the jquery variables, use local variables
//TODO this function sens the scrolling
function refreshNormalizedReference() {
    console.log('mouse changing' + global_ref_level_normalized);
    //$('#ref_level_normalized').on('input change', function()
    //$('#ref_level_normalized').on('mousewheel', function(event){ #scrolling
    if (global_ref_level_normalized === undefined) { //when we not yet choose any antenna before scrolling
        global_ref_level_normalized = document.getElementById("ref_level_normalized").value;
        ref_level_default = document.getElementById("ref_level_normalized").value;

        global_k_factor = document.getElementById("ant_k_fact").value;
    }

	var maximum = parseFloat(Number(global_k_factor) + 127);
	var minimum = parseFloat(Number(global_k_factor) + 77);
    event.preventDefault();
    event.stopPropagation();

    console.log('ez erkezik be a js szamlaloba' + ref_level_default);
    var delta = event.deltaY;
    console.log('ez erkezik be a js delta val: ' + Number(delta));
    var element = Number(global_ref_level_normalized);

    // Set rules here
    if ((delta) < 0) {
        ref_level_default = Number(ref_level_default) + 1;
        global_ref_level_normalized = Number(ref_level_default);

    } else {
        ref_level_default = Number(ref_level_default) - 1;
        global_ref_level_normalized = Number(ref_level_default);
    }
    if (ref_level_default > maximum) {
        ref_level_default = maximum;
        global_ref_level_normalized = Number(maximum);
    } else if (ref_level_default < minimum) {
        ref_level_default = minimum;
        global_ref_level_normalized = Number(minimum);
    }
    //TODO final calculation
    global_ref_level_f = Number(global_ref_level_normalized) - Number(global_k_factor) - 107;
    global_inp_att_f = Number(global_ref_level_f) + 30;
    console.log('ez megy ki a js szamlalobol' + Number(global_ref_level_normalized));
    //TODO put values into html gui
    document.getElementById("ref_level_f").value = global_ref_level_f;
    document.getElementById("ref_level_normalized").value = global_ref_level_normalized;
    document.getElementById("inp_att_f").value = global_inp_att_f;

}
*/

Object.assign(MeasureHandler.prototype, general_chartable);
Object.assign(MeasureHandler.prototype, base_initiable);