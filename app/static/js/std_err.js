class StdErrWidget {

    constructor(socket) {
        this.socket = socket;

    }

    init() {
        let t = this;

        this.socket.on('std_err', function (data) {
            alert(data.message);
            console.debug(JSON.stringify(data.traceback));
        });
    }
}