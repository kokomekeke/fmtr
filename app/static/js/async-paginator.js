/* TODO: igazabol kellene egy subclass a result pane-s paginalasnak,
        es ebben maradhatnanak azok a dolgok ami tisztan paginalashoz tartozik...
        ide meg visszaterek. */
class AsyncPaginator {

    constructor(initSettings) {
        this.measureId = initSettings.measureId;
        this.elementIdToUpdate = initSettings.elementIdToUpdate;
        this.updateEndPoint = initSettings.updateEndPoint;
        this.from_time = initSettings.from_time ;
        this.to_time = initSettings.to_time ;
        this.current_page = 1; /* Request first page by default */

        /* AJAX relaoder to update result pane div async */
        this.reloader = new AjaxReloader({
            elementIdToUpdate: this.elementIdToUpdate,
            updateEndPoint: this.updateEndPoint,
            loadOnInit: false
        })
        this.reloader.init();
    }

    init() {
        let self = this;

        /* Listen for FILTER BUTTON event */
        window.addEventListener("filtered", function (e) {
            console.debug('handle "filtered" event', e);
            self.from_time = e.detail.from;
            self.to_time = e.detail.to;
            self.setData();
            self.reloader.doRequest();
        });

        /* Listen for  MEASURE FINISHED */
        window.addEventListener("MEASURE_FINISHED", function (e) {
            if (e.detail.measure_id === self.measureId) {
                console.log("[AsyncPaginator] - updateing results for " + e.detail.measure_id);
                self.reloader.doRequest();
            }
        });

    }

    
    /* This method called onclick of the PAGINATOR buttons */
    navTo(pageNum) {
        this.current_page = pageNum;
        this.setData();

        /* TODO: Csak JSON-ot fogadni effective-b lenne,
         de igy nem kell ujra implementalni paginalas logikat. */
        this.reloader.doRequest();
    }


    setData () {
        if (this.from_time !== "None" && this.to_time !== "None"){
            this.setQueryData({
                active_result_page: this.current_page,
                from_str: this.from_time,
                to_str: this.to_time
            });
        } else {
            this.setQueryData({
                active_result_page: this.current_page
            });
        }
    }

    setQueryData(data) {
        let ret = [];
        for (let d in data)
          ret.push(encodeURIComponent(d) + '=' + encodeURIComponent(data[d]));
        this.reloader.updateEndPoint = this.updateEndPoint + "?" + ret.join('&');
     }

}