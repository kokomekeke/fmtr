

class MeasurementList {
    constructor(record, schedule) {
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

    initStream() {
        let t = this;

        this.socket.on('m_' + this.name + '_status', function (data) {
            if (data.status == 'stop') {
                t.setStatus(false);
            } else if (data.status == 'start') {
                t.calibrateChart(data);
                t.setStatus(true);
            } else if (data.status == 'error') {
                t.handleErrors(data.errors);
            }
        });

        this.socket.on('m_' + this.name, function (d) {
            if (typeof d.additional_calculation !== 'undefined' || typeof d.sweep_time !== 'undefined') {
                let calculations = d.additional_calculation ? d.additional_calculation : {};

                if(d.sweep_time){
                    calculations['sweep_time'] = {
                        'label': 'Sweep time',
                        'value': d.sweep_time + ' ms',
                    };
                }

                t.showCalculations(calculations);
            }
            t.chart_data = d;
            t.chart.data.datasets[0].data = d.data;
            t.calibrateChart(d);
            t.chart.update();
        });
    }
}

Object.assign(MeasurementList.prototype, general_chartable);
Object.assign(MeasurementList.prototype, base_initiable);