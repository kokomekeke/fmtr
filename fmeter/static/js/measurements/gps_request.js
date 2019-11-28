window.visualization = {
    changeOptions(options, element) {
        console.debug('change chart[gps_request] configuration');

        let callbacks = {


            title: function (tooltipItems, data) {
                return `Időbélyeg: ${tooltipItems[0].xLabel}`;
            },
            label: function (tooltipItem, data) {
                let label = data.datasets[tooltipItem.datasetIndex].label;
                //let value = data.datasets[tooltipItem.datasetIndex].data[tooltipItem.index];
                return `${label}: ${tooltipItem.yLabel.toFixed(4)}°`;
            }

        };
        element.set('options.tooltips.callbacks', callbacks);

        let scales = {
            yAxes: [{
                scaleLabel: {
                    display: true,
                    //labelString: 'Idő',
                    labelString: element.verticalTitle,
                },
            }],
            xAxes: [{
                scaleLabel: {
                    display: true,
                    //labelString: 'Idő',
                    labelString: element.horizontalTitle,
                },
                type: "time",
                ticks: {
                    autoSkip: true,
                    maxTicksLimit: 20
                },
                time: {
                    displayFormats: {
                        second: "HH:mm:ss"
                    },
                    unit: "second"
                }
            }]
        };

        element.set('options.scales', scales);
    },

    changeData(data, frame, element) {
        const frameData = frame.visualization_data;
        element.set('data.longitude', frame.visualization_data[element.dataKey][0].y);
        element.set('data.latitude', frame.visualization_data['data_h'][0].y);

        const markers = [];

        frameData[element.dataKey].forEach((value, index) => {
            markers.push({
                     longitude: value.y,
                     latitude: frameData['data_h'][index].y,
                    })
        });

        element.set('data.markers', markers);

        /*


        console.debug('change chart[gps_request] data');
        let datasets = [
            {
                label: 'Szélességi Fok',
                type: 'line',
                fill: false,
                lineTension: 0,
                pointRadius: 0,
                pointBorderWidth: 0,
                borderWidth: 1,
                pointBorderColor: 'transparent',
                pointBackgroundColor: 'transparent',
                borderColor: 'rgba(0, 76, 153, 0.9)',
            },
            {
                label: 'Hosszúsági Fok',
                type: 'line',
                fill: false,
                lineTension: 0,
                pointRadius: 0,
                pointBorderWidth: 0,
                borderWidth: 1,
                pointBorderColor: 'transparent',
                pointBackgroundColor: 'transparent',
                borderColor: 'rgba(0, 76, 0, 0.9)',
            },
            {
                label: "Felső határ",
                type: 'line',
                fill: false,
                lineTension: 0,
                pointRadius: 0,
                pointBorderWidth: 0,
                borderWidth: 1,
                pointBorderColor: 'transparent',
                pointBackgroundColor: 'transparent',
                borderColor: 'red',
            },
            {
                label: "Alsó határ",
                type: 'line',
                fill: false,
                lineTension: 0,
                pointRadius: 0,
                pointBorderWidth: 0,
                borderWidth: 1,
                pointBorderColor: 'transparent',
                pointBackgroundColor: 'transparent',
                borderColor: 'yellow',
            }
        ];

        datasets[0].data = frame.visualization_data[element.dataKey];
        datasets[1].data = frame.visualization_data['data_h'];
        datasets[2].data = frame.visualization_data.data_limit_max;
        datasets[3].data = frame.visualization_data.data_limit_min;

        element.set('data.datasets', datasets);


         */
    }
};

class GpsRequestMeasureHandler extends MeasureHandler {

    constructor(name, element, form_element, results_element, socket) {
        super(name, element, form_element, results_element, socket);
        this.dataset_label = 'GPS koordináták';
        this.unit_0 = 'Szélesség';
        this.unit_1 = 'Hosszúság';
        this.default_options.options.scales.yAxes[0].scaleLabel =  { display: true, labelString: 'Fok' };
    }

    postProcessData(data) {
        console.debug('GpsRequestMeasureHandler.postProcessData', data);
        let t = this;
        t.chart_data = data;
        this.initAndSetDataset(0, data.data, this.unit_0, 'N', 'black');
        this.initAndSetDataset(1, data.data_h, this.unit_1, 'E', 'green');


        /*
        t.chart.data.datasets[0].data = data.data;
        t.chart.data.datasets[0].label = 'N';
        t.chart.data.datasets[1].data = data.data_h;
        t.chart.data.datasets[1].label = 'E';
        */
    }

}
// gps spec diagram
//Object.assign(GpsRequestMeasureHandler.prototype, general_chartable);
Object.assign(GpsRequestMeasureHandler.prototype, gps_request_initiable);
