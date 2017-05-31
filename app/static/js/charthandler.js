class ChartHandler {
    constructor (name, element, socket) {
        this.name = name;
        this.element = element;
        this.socket = socket;

        this.initChart();
        this.initStream();
    }

    initChart() {
        console.log('sdf');
        this.chart = c3.generate({
            bindto: this.element,
            data: {
                json: [],
                keys: {
                    value: ['dbm']
                }
            }
        });
    }

    initStream() {
        let t = this;

        this.socket.on('m_'+this.name, function(data) {
            t.chart.load({
                json: data
            });
        });
    }

}