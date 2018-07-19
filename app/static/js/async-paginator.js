/* TODO: igazabol kellene egy subclass a result pane-s paginalasnak,
        es ebben maradhatnanak azok a dolgok ami tisztan paginalashoz tartozik...
        ide meg visszaterek. */
class AsyncPaginator {

    constructor(init_settings) {
        this.elementIdToUpdate = init_settings.elementIdToUpdate;
        this.updateEndPoint = init_settings.updateEndPoint;
        this.from_time = init_settings.from_time ;
        this.to_time = init_settings.to_time ;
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
        let t = this;

        /* Listen for FILTER BUTTON event */
        window.addEventListener("filtered", function (e) {
            t.from_time = e.detail.from;
            t.to_time = e.detail.to;
            t.setData();
            t.reloader.doRequest();
        });

        /* Listen for MEASURMENT FINISHED event */
        /*
        window.addEventListener("updateResultsEvent", function (e) {
            t.reloader.doRequest();
        });
        */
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