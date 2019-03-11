import { dedupingMixin } from '@polymer/polymer/lib/utils/mixin.js';


// Create my namespace, if it doesn't exist
if (!window.Fmeter) {
    window.Fmeter = {};
}

Fmeter.ChartPropertyMixin = dedupingMixin((superClass) => class extends superClass {
    static get properties() {
        return {
            type: {
                type: String,
                readOnly: true,
                notify: true,
                value: 'bar',
            },
            chart: {
                type: Object,
                notify: true
            },
            data: {
                type: Object,
                notify: true,
                value: () => {
                    return {
                        datasets: []
                    }
                }
            },
            options: {
                type: Object,
                notify: true,
                value: () => {
                    return {

                        tooltips: {
                            intersect: false,
                            enabled: true,
                            mode: 'nearest',
                            displayColors: false,
                            titleFontSize: 14,
                            titleFontStyle: 'normal',
                            bodyFontSize: 14,
                            backgroundColor: 'rgba(0,0,0,1)',
                            callbacks: {

                                title: function (tooltipItems, data) {
                                    return tooltipItems[0].xLabel;

                                },
                                label: function (tooltipItem, data) {
                                    return tooltipItem.yLabel + ' dBuV/m';
                                }
                            }
                        },
                        title: {
                            display: true,
                            text: ''
                        },
                        legend: {display: false},
                        animation: {
                            duration: 0
                        },
                        plugins: {
                            datalabels: {
                                formatter: function (data) {
                                    return (null);
                                }
                            }
                        },
                        scales: {
                        //     yAxes: [{
                        //         scaleLabel: {
                        //             display: true,
                        //             labelString: 'dBuV/m'
                        //         },
                        //     }],
                        //     xAxes: [{
                        //         type: 'linear',
                        //         ticks: {
                        //             autoSkip: true,
                        //             maxTicksLimit: 20,
                        //             callback: function (value, index, values) {
                        //                 return formatHertz(value);
                        //             }
                        //         }
                        //     }]
                        }
                    };
                }
            },
        };
    }

    static get observers() {
        return [
            '_configurationChanged(data.*, options.*)',
            //'_configurationObjectChanged(data, options)',
        ];
    }

    _configurationChanged(dataRecord, optionsRecord) {
        console.debug('graph configuration changed', dataRecord, optionsRecord);
        if (dataRecord.base.labels && dataRecord.base.datasets) {
            this.hasData = true;
        } else {
            this.hasData = false;
        }
        if (this.hasData && this.isAttached) {
            this._queue();
        }
    }

    _configurationObjectChanged(data, options) {
        console.debug('graph configuration changed', data, options);
        if (data && options) {
            this.hasData = true;
        } else {
            this.hasData = false;
        }
        if (this.hasData && this.isAttached) {
            this._queue();
        }
    }
});
