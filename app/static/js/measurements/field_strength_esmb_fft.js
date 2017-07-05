class FieldStrengthESMBFFTMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, socket) {
        super(name, element, form_element, socket);
        this.dataset_label = 'Field Strength';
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
            t.chart_data = d;
            t.chart.data.datasets[0].data = d.data;

            if (typeof d.seek_level !== 'undefined') {
                t.chart.data.datasets[2].data = [
                    {
                        x: d.seek_level.seek_freq,
                        y: d.seek_level.seek_level
                    }
                ]
            }

            if (typeof d.obw_data !== 'undefined') {
                let chart_min = t.chart.scales['y-axis-0'].min;
                let chart_max = t.chart.scales['y-axis-0'].max;
                t.chart.data.datasets[1].data = [
                    {
                        x: parseFloat(d.obw_data.left_freq),
                        y: chart_min
                    },
                    {
                        x: parseFloat(d.obw_data.left_freq),
                        y: chart_max
                    },
                    {
                        x: parseFloat(d.obw_data.right_freq),
                        y: chart_max
                    },
                    {
                        x: parseFloat(d.obw_data.right_freq),
                        y: chart_min
                    }
                ];
            }
            t.chart.update();
        });
    }

    getMedian(data) {
        if (!data.length) {
            return 0
        }
        let numbers = data.slice(0).sort((a, b) => a.y - b.y);
        let middle = Math.floor(numbers.length / 2);
        let isEven = numbers.length % 2 === 0;
        return isEven ? (numbers[middle].y + numbers[middle - 1].y) / 2 : numbers[middle].y;
    }

    showResults() {
        let min, max, median, range;

        for (let x in this.chart_data.data) {
            let v = parseFloat(this.chart_data.data[x].y);
            if (typeof min === 'undefined' || min > v) {
                min = v;
            }
            if (typeof max === 'undefined' || max < v) {
                max = v;
            }
        }

        median = this.getMedian(this.chart_data.data);
        range = max-min;

        $('#results .min').html((Math.round(min*100)/100) + ' dBuV/m');
        $('#results .max').html((Math.round(max*100)/100) + ' dBuV/m');
        $('#results .median').html((Math.round(median*100)/100) + ' dBuV/m');
        $('#results .range').html((Math.round(range*100)/100) + ' dBuV/m');

        $('#results .obw_left').html(formatHertz(this.chart_data.obw_data.left_freq));
        $('#results .obw_right').html(formatHertz(this.chart_data.obw_data.right_freq));
        $('#results .obw').html(formatHertz(this.chart_data.obw_data.band));

        $('#results .seek_freq').html(formatHertz(this.chart_data.seek_level.seek_freq));
        $('#results .seek_level').html(this.chart_data.seek_level.seek_level + ' dBuV/m');
    }

}

Object.assign(FieldStrengthESMBFFTMeasureHandler.prototype, general_chartable);
Object.assign(FieldStrengthESMBFFTMeasureHandler.prototype, esmb_fft_initiable);