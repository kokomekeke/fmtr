const general_chartable = {
    getCanvasContext(selector) {
        return document.getElementById(selector).getContext('2d');
    },
    createChart(context, options){

        options.plugins = options.plugins ? options.plugins : [];

        //setting the background to white
        options.plugins.push({
            beforeDraw: function(chartInstance) {
                var ctx = chartInstance.chart.ctx;
                ctx.fillStyle = "white";
                ctx.fillRect(0, 0, chartInstance.chart.width, chartInstance.chart.height);
            }
        });

        return new Chart(context, options);
    },
};

const base_initiable = {
    initChart(){
        let ctx = this.getCanvasContext(this.element);

        this.chart = this.createChart(ctx, {
            type: 'line',
            data: {
                datasets: [{
                    label: this.dataset_label,
                    fill: false,
                    lineTension: 0,
                    pointRadius: 0,
                    pointBorderWidth: 0,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'transparent',
                    borderColor: 'rgba(0, 76, 153, 0.9)',
                    data: [70, 80],
                }]
            },
            options: {
                tooltips: {
                    intersect: false,
                    enabled: true,
                    mode: 'nearest',
                    callbacks: {
                        title: function (tooltipItems, data) {
                            return formatHertz(tooltipItems[0].xLabel);
                        },
                        label: function (tooltipItem, data) {
                            return tooltipItem.yLabel + ' dBuV/m';
                        }
                    }
                },
                animation: {
                    duration: 0
                },
                scales: {
                    yAxes: [{
                        scaleLabel: {
                            display: true,
                            labelString: 'dBuV/m'
                        },
                    }],
                    xAxes: [{
                        type: 'linear',
                        ticks: {
                            autoSkip: true,
                            maxTicksLimit: 20,
                            callback: function (value, index, values) {
                                return formatHertz(value);
                            }
                        }
                    }]
                }
            }
        });
    }
};

const esmb_initiable = {
    initChart(){
        let ctx = this.getCanvasContext(this.element);

        this.chart = this.createChart(ctx, {
            type: 'line',
            data: {
                datasets: [{
                    label: this.dataset_label,
                    fill: false,
                    lineTension: 0,
                    pointRadius: 0,
                    pointBorderWidth: 0,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'transparent',
                    borderColor: 'rgba(0, 76, 153, 0.9)',
                    data: [70, 80],
                }]
            },
            options: {
                tooltips: {
                    intersect: false,
                    enabled: true,
                    mode: 'nearest',
                    callbacks: {
                        label: function(tooltipItem, data) {
                            return tooltipItem.yLabel + ' dBuV/m';
                        }
                    }
                },
                animation: {
                    duration: 0
                },
                scales: {
                    yAxes: [{
                        scaleLabel: {
                            display: true,
                            labelString: 'dBuV/m'
                        },
                    }],
                    xAxes: [{
                        type: 'time',
                        ticks: {
                            autoSkip: true,
                            maxTicksLimit: 20
                        }
                    }]
                }
            }
        });
    }
};


const gps_initiable = {
    initChart(){
        let ctx = this.getCanvasContext(this.element);

        this.chart = this.createChart(ctx, {
            type: 'line',
            data: {
                datasets: [{
                    label: this.dataset_label,
                    fill: false,
                    lineTension: 0,
                    pointRadius: 0,
                    pointBorderWidth: 0,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'transparent',
                    borderColor: 'rgba(123, 100, 153, 0.9)',
                    data: [70, 80],
                }]
            },
            options: {
                tooltips: {
                    intersect: false,
                    enabled: true,
                    mode: 'nearest',
                    callbacks: {
                        label: function(tooltipItem, data) {
                            return tooltipItem.yLabel + ' dBuV/m';
                        }
                    }
                },
                animation: {
                    duration: 0
                },
                scales: {
                    yAxes: [{
                        scaleLabel: {
                            display: true,
                            labelString: 'dBuV/m'
                        },
                    }],
                    xAxes: [{
                        type: 'time',
                        ticks: {
                            autoSkip: true,
                            maxTicksLimit: 20
                        }
                    }]
                }
            }
        });
    }
};


const esmb_fft_initiable = {
    initChart() {
        let ctx = this.getCanvasContext(this.element);

        this.chart = this.createChart(ctx, {
            data: {
                datasets: [{
                    type: 'line',
                    label: this.dataset_label,
                    fill: false,
                    lineTension: 0,
                    pointRadius: 0,
                    pointBorderWidth: 0,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'transparent',
                    borderColor: 'rgba(0, 76, 153, 0.9)',
                    data: [70, 80],
                }, {
                    type: 'line',
                    label: 'OBW',
                    fill: true,
                    backgroundColor: 'rgba(228, 122, 15, 0.2)',
                    lineTension: 0,
                    pointRadius: 0,
                    pointBorderWidth: 0,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'transparent',
                    borderColor: 'rgba(228, 122, 15, 0.9)',
                    data: [],

                }, {
                    type: 'line',
                    label: 'Interpolált érték',
                    fill: false,
                    lineTension: 0,
                    pointRadius: 5,
                    pointBorderWidth: 0,
                    pointHoverRadius: 5,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'rgba(228, 50, 30, 0.9)',
                    backgroundColor: 'rgba(228, 50, 30, 0.9)',
                    data: [],

                }]
            },
            options: {
                tooltips: {
                    intersect: false,
                    enabled: true,
                    mode: 'nearest',
                    callbacks: {
                        title: function(tooltipItems, data) {
                            return formatHertz(tooltipItems[0].xLabel);
                        },
                        label: function(tooltipItem, data) {
                            return tooltipItem.yLabel + ' dBuV/m';
                        }
                    }

                },
                animation: {
                    duration: 0
                },
                scales: {
                    yAxes: [{
                        scaleLabel: {
                            display: true,
                            labelString: 'dBuV/m'
                        },
                    }],
                    xAxes: [{
                        type: 'linear',
                        ticks: {
                            autoSkip: true,
                            maxTicksLimit: 20,
                            callback: function(value, index, values) {
                                return formatHertz(value);
                            }
                        }
                    }]
                }
            }
        });
    }
};

const hp_initable = {
    initChart() {
        let ctx = this.getCanvasContext(this.element);

        this.chart = this.createChart(ctx, {
            type: 'line',
            data: {
                datasets: [{
                    label: this.dataset_label,
                    fill: false,
                    lineTension: 0,
                    pointRadius: 0,
                    pointBorderWidth: 0,
                    borderWidth: 1,
                    pointBorderColor: 'transparent',
                    pointBackgroundColor: 'transparent',
                    borderColor: 'rgba(0, 76, 153, 0.9)',
                    data: [70, 80],
                }]
            },
            options: {
                tooltips: {
                    intersect: false,
                    enabled: true,
                    mode: 'nearest',
                    callbacks: {
                        label: function(tooltipItem, data) {
                            return tooltipItem.yLabel + ' dBuV/m';
                        }
                    }
                },
                animation: {
                    duration: 0
                },
                scales: {
                    yAxes: [{
                        scaleLabel: {
                            display: true,
                            labelString: 'dBuV/m'
                        },
                    }],
                    xAxes: [{
                        type: 'time',
                        ticks: {
                            autoSkip: true,
                            maxTicksLimit: 20
                        }
                    }]
                }
            }
        });
    }
};