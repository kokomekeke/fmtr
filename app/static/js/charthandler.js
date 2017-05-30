class ChartHandler {
    constructor (name, element, socket) {
        this.name = name;
        this.element = element;
        this.socket = socket;

        this.initChart();

    }

    initChart () {
        this.chart = c3.generate({
            bindto: this.element
        });
    }

}