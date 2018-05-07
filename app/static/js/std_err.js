class StdErrWidget {

    constructor(socket) {
        this.socket = socket;

    }

    init() {
        let t = this;

        this.socket.on('std_err', function (data) {
            let event = new CustomEvent("current_meas_state_changed", { compose: true, bubbles: true, detail: {
                job_running: false
            }});
            dispatchEvent(event);

            alert(data.message);
            console.debug(JSON.stringify(data.traceback));
        });
    }
}