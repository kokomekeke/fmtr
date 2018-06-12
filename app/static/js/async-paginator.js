class AsyncPaginator {

    constructor(init_settings) {
        this.elementIdToUpdate = init_settings.elementIdToUpdate;
        this.updateEndPoint = init_settings.updateEndPoint;

        this.reloader = new AjaxReloader({
            elementIdToUpdate: this.elementIdToUpdate,
            updateEndPoint: this.updateEndPoint,
        })
        this.reloader.init();

        /* Window level event to catch */
        this.event = init_settings.eventToCatch;
    }

    init() {
        console.log("Result Paginator");
    }

    navTo(num) {
        this.reloader.updateEndPoint = this.updateEndPoint + '/' + num;
        this.reloader.doRequest();
    }
}