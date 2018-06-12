class AjaxReloader {

    constructor(init_settings) {
        this.elementIdToUpdate = init_settings.elementIdToUpdate;
        this.updateEndPoint = init_settings.updateEndPoint;

        /* Elements */
        this.el = {
            updateTarget: document.getElementById(this.elementIdToUpdate)
        };

        this.spinner_template = `<div class="lead">Betöltés folyamatban...</div>`;
    }

    init() {
        console.log("RESULT WIDGET INIT");
        this.doRequest();
    }

    doRequest () {
        const t = this;
        const req = new XMLHttpRequest();
        req.open('GET', this.updateEndPoint, true);
        req.onload = function () {
            if ( this.status === 200 ){
                t.el.updateTarget.innerHTML = this.response;
            } else if ( this.status === 500 ){
                t.el.updateTarget.innerHTML = "Szerver nem tudta kiszolgálni ezt a részt :(";
            }
        }
        req.send();
        /* FIXME: csak akkor jelenjen meg ha x sec-nel tovabb tart a request 
        this.spinner();*/
    }

    spinner() {
        this.el.updateTarget.innerHTML = this.spinner_template;
    }
}