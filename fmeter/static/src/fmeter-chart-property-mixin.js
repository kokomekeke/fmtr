import { dedupingMixin } from '@polymer/polymer/lib/utils/mixin.js';

const zoomPlugin = {
                                    // Container for pan options
                                    pan: {
                                        // Boolean to enable panning
                                        enabled: true,

                                        // Panning directions. Remove the appropriate direction to disable
                                        // Eg. 'y' would only allow panning in the y direction
                                        mode: 'xy',
                                        rangeMin: {
                                            // Format of min pan range depends on scale type
                                            x: null,
                                            y: null
                                        },
                                        rangeMax: {
                                            // Format of max pan range depends on scale type
                                            x: null,
                                            y: null
                                        },
                                        // Function called once panning is completed
                                        // Useful for dynamic data loading
                                        onPan: null
                                    },

                                    // Container for zoom options
                                    zoom: {
                                        // Boolean to enable zooming
                                        enabled: true,

                                        // Enable drag-to-zoom behavior
                                        drag: false,

                                        // Drag-to-zoom rectangle style can be customized
                                        /* drag: {
                                          	 borderColor: 'rgba(225,225,225,0.3)',
                                             borderWidth: 5,
                                        	 backgroundColor: 'rgb(225,225,225)'
                                        }, */

                                        // Zooming directions. Remove the appropriate direction to disable
                                        // Eg. 'y' would only allow zooming in the y direction
                                        mode: 'xy',

                                        rangeMin: {
                                            // Format of min zoom range depends on scale type
                                            x: null,
                                            y: null
                                        },
                                        rangeMax: {
                                            // Format of max zoom range depends on scale type
                                            x: null,
                                            y: null
                                        },

                                        // Speed of zoom via mouse wheel
                                        // (percentage of zoom on a wheel event)
                                        speed: 0.1,

                                        // Function called once zooming is completed
                                        // Useful for dynamic data loading
                                        onZoom: null
                                    }
                                };

export const ChartPropertyMixin = dedupingMixin((superClass) => class extends superClass {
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
                            },

                            // zoom:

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
