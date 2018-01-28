class GPSRequestMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'Térerősség [dBuV/m]';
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
            if (typeof d.additional_calculation !== 'undefined') {
                t.showCalculations(d.additional_calculation);
            }
            t.chart_data = d;
            t.chart.data.datasets[0].data = d.data;

            if (typeof d.data !== 'undefined') {
                t.chart.data.datasets[2].data = [

                    {'y': '47.2284', 'x': 'new Date(2015,03,6,07,11,35)'}, {'y': '47.2284', 'x': '2018-01-27 09:42:05'}, {'y': '47.2284', 'x': '2018-01-27 09:42:06'}, {'y': '47.2284', 'x': '2018-01-27 09:42:07'}, {'y': '47.2284', 'x': '2018-01-27 09:42:08'}, {'y': '47.2284', 'x': '2018-01-27 09:42:09'}, {'y': '47.2284', 'x': '2018-01-27 09:42:10'}, {'y': '47.2284', 'x': '2018-01-27 09:42:11'}, {'y': '47.2284', 'x': '2018-01-27 09:42:12'}, {'y': '47.2284', 'x': '2018-01-27 09:42:13'}

                    //{'y': '47.2284', 'x': 42}, {x: 44, y: parseFloat(d.seek_level)}, {x: 46,y: 50}, {x: 50, y: 40 }

                ]
            }

            if (typeof d.data !== 'undefined') {
                let chart_min = t.chart.scales['y-axis-0'].min;
                let chart_max = t.chart.scales['y-axis-0'].max;
                t.chart.data.datasets[1].data = [
                    /*
                    {
                        x: -20,
                        y: 0
                    },
                    */
                    {
                        x: '2018-01-28 20:49:34',
                        y: parseFloat(d.coor_n)
                    }
                    /*
                    {
                        x: 100,
                        y: -20
                    }
                    */
                ];
                t.chart.data.datasets[2].data = [
                    /*
                    {
                        x: -20,
                        y: 0
                    },
                    */
                    {
                        x: '2018-01-28 20:49:34',
                        y: parseFloat(d.coor_e)
                    }
                    /*
                    {
                        x: 100,
                        y: -20
                    }
                    */
                ];
            }

            t.calibrateChart(d);
            t.chart.update();
        });
    }

}

Object.assign(GPSRequestMeasureHandler.prototype, general_chartable);
Object.assign(GPSRequestMeasureHandler.prototype, gps_initiable);
