class DashWidget {

    constructor(setup) {
        this.updateInterval = setup.updateInterval * 1000; // s --> ms

        this.elements = {};

        this.endpoints = {
            measurements: '/measurements/',
            get_is_working: '/get_is_working',
            get_version: '/get_version'
        }

        this.alert_levelClassLookup = {
            '': 'success',
            'normal': 'success',
            'over': 'danger',
            'under': 'warning'
        }


        /* ----[ Init when all DOM el. are available ]---- */
        addEventListener('DOMContentLoaded', this.init.bind(this));
    }

    init() {
        this.getElements();
        this.setVersion();

        /* Inital load */
        this.update();

        /* Ajax call to get is working with interval */
        setInterval(this.update.bind(this), this.updateInterval)
    }

    getElements(){
        this.elements = {
            eqTable: document.getElementById('eq_state_table'),
            date: document.getElementById('date'),
            version: document.getElementById('version'),
            /* TODO: use adaptive, automacally generate whole js into 'statuses' variable
             *  ?????????????? mit jelent ebben a context-ben a "adaptive"?
             */


            ethGpibStatus: {
                0: document.getElementById('statuses')
                }

        }
    }
    
    update() {
        this._fetch(this.endpoints.get_is_working, (data)=>{
            this.setClock(data);

            /* Do we have #statuses */
            if (document.querySelector('#statuses') != null)
            {
                this.setGPIBStatuses(data);
            }

            /* Do we have a eq table */
            if (this.elements.eqTable != null){
                this.setEqTable(data);
            }

        });
    }

    setClock(data){
        this.elements.date.innerHTML = `<strong>Rendszeridő:</strong> ${data['sys_statuses'][0][2]['value']}`;
    }

    setGPIBStatuses(data){
        let i=0;
        let current_template;
        const current_length=data['inst_statuses'].length;

        /* FIXME: ez itt igazán érdkesen néz ki, de most nem nyulok hozza */
        while(i<Number(current_length)) {

            if(i==Number(0)){
                current_template = (this._renderGPIBStatusTemplate(i, data['inst_statuses'][i][1]['eq_slug'], data['inst_statuses'][i][0]['status']));

            }
            else {
                current_template = current_template + (this._renderGPIBStatusTemplate(i, data['inst_statuses'][i][1]['eq_slug'], data['inst_statuses'][i][0]['status']));
            }
            i=Number(i)+Number(1);

        }
        this.elements.ethGpibStatus[0].innerHTML=(current_template); /* TODO: whole status json */


    }

    setEqTable(data){
        let dict =  data.measure_dict;

        for (let key in dict){
            this._setCellColor(dict[key]);
            this._setIcon(dict[key]);
        }

    }

    setVersion(){
        this._fetch(this.endpoints.get_version, (data)=>{
            this.elements.version.innerHTML = 
                `<strong>Verzió:</strong> ${data["version"]}
                    <br>
                <strong>Frissítve:</strong> ${data["time"]}`;
        });
    }

    _setCellColor(i){
        let color = i.state ? `statetable_col ${this.alert_levelClassLookup[i.alert_level]}` : `statetable_col`;
        document.getElementById(`state_cell_${i.slug}`).className = color;
    }

    _setIcon(i){
        let icon = i.state ? `glyphicon glyphicon-cog gly-spin` : `glyphicon glyphicon-minus`;
        document.getElementById(`state_indicator_${i.slug}`).className = icon;
    }

    _renderGPIBStatusTemplate(id,service_name,  stateCode){
        let lookup = {
            0: {
                text: '   nem',
                icon: 'transfer',
                color: 'text-danger'
            },
            1: {
                text: 'elérhető',
                icon: 'transfer',
                color: 'text-success'
            },
            3: {
                text: 'VISA',
                icon: 'play-circle',
                color: 'text-info'
            }
        }
        let current = lookup[stateCode];
        return `<div class="row">
                    STATUS [${id}][${service_name}]: <span class="glyphicon glyphicon-${current.icon} ${current.color} ${current.service}">
                                            ${current.text}
                                    </span>
                </div>`;
    }

    _fetch(endpoint, callback){
        const request = new XMLHttpRequest();

        request.open('GET', endpoint, true);

        request.onload = () => {
            if (request.status >= 200 && request.status < 400) {
                callback(JSON.parse(request.responseText));
            } else {
                console.log('ERROR DURING REQUEST...');
            }
        };

        request.onerror = () => {
            console.log('ERROR DURING REQUEST...');
        };

        request.send();
    }
}