class FieldStrengthHPMeasureHandler extends MeasureHandler {
    constructor(name, element, form_element, socket) {
        super(name, element, form_element, socket);
        this.dataset_label = 'Field Strength';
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
    //                     type: 'time',
    //                     ticks: {
    //                         autoSkip: true,
    //                         maxTicksLimit: 20
    //                     }
    //                 }]
    //             }
    //         }
    //     });
    // }

    calibrateChart(data) {
        let now = new Date();

        // TODO szerver oldalról kellene az x tengelyre az időpontok
        let start = new Date(now.getTime() - 2000);
        let end = new Date(start.getTime() + parseInt($('#interval').val())*1000 + 1000);
        this.chart.options.scales.xAxes[0].time.min = start;
        this.chart.options.scales.xAxes[0].time.max = end;
        if (typeof data.min !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.min = data.min;
        }
        if (typeof data.max !== 'undefined') {
            this.chart.options.scales.yAxes[0].ticks.max = data.max;
        }
        this.chart.update();
    }

    // TODO megszűnik majd ha szerverről jönnek az eredmények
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
        // TODO megszűnik majd ha szerverről jönnek az eredmények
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

        $('#results .min').html(formatHertz(min));
        $('#results .max').html(formatHertz(max));
        $('#results .median').html(formatHertz(median));
        $('#results .range').html(formatHertz(range));

    }
}

Object.assign(FieldStrengthHPMeasureHandler.prototype, general_chartable);
Object.assign(FieldStrengthHPMeasureHandler.prototype, hp_initable);