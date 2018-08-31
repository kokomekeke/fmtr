class AjaxReloader {

    constructor(init_settings) {
        this.elementIdToUpdate = init_settings.elementIdToUpdate;
        this.updateEndPoint = init_settings.updateEndPoint; 
        this.loadOnInit = init_settings.loadOnInit;

        /* Elements */
        this.el = {
            updateTarget: document.getElementById(this.elementIdToUpdate)
        };

        this.spinner_template = `<div class="lead">Betöltés folyamatban...</div>`;
        /* TODO: Ide valami picit fancy-bet, bar lejobb ha meg se jelenik */
        this.error_500_template = `<div class="lead"><strong>500</strong>
                                    -as hiba történt AjaxReload közben</div>`;
    }

    init() {
        if (this.loadOnInit){
            /* Inital request on load */
            this.doRequest();
        }
    }

    doRequest () {
        let beginTimestamp = new Date();
        const t = this;
        const req = new XMLHttpRequest();
        req.open('GET', this.updateEndPoint, true);
        req.onload = function () {
            if ( this.status === 200 ){
                t.el.updateTarget.innerHTML = this.response;
                let end_timestamp = new Date();
                let duration = (endTimestamp.getTime() - beginTimestamp.getTime()) / 1000;
                console.log('ajax-reloader request took', duration, 's');
            } else if ( this.status === 500 ){
                t.el.updateTarget.innerHTML = this.error_500_template;
            }
            console.log('ajax-reload', this.status);
        }
        req.send();
        /* FIXME: csak akkor jelenjen meg ha x sec-nel tovabb tart a request 
        this.spinner();*/
    }

    spinner() {
        this.el.updateTarget.innerHTML = this.spinner_template;
    }
}