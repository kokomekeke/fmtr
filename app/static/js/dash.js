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
            //TODO use adaptive, automacally generate


            ethGpibStatus: {
                0: document.getElementById('status_1'),
                1: document.getElementById('status_2'),
                2: document.getElementById('status_3'),
                3: document.getElementById('status_4'),
                4: document.getElementById('status_5'),
                5: document.getElementById('status_6'),
                6: document.getElementById('status_7'),
                7: document.getElementById('status_8'),
                8: document.getElementById('status_9'),
                9: document.getElementById('status_10'),
                10: document.getElementById('status_11'),
                11: document.getElementById('status_12')
            }

        }
    }
    
    update() {
        this._fetch(this.endpoints.get_is_working, (data)=>{
            this.setClock(data);
            this.setGPIBStatuses(data);

            /* Do we have a eq table */
            if (this.elements.eqTable != null){
                this.setEqTable(data);
            }

        });
    }

    setClock(data){
        this.elements.date.innerHTML = `<strong>Rendszeridő:</strong> ${data.sys_time}`;
    }

    setGPIBStatuses(data){
        var i=0;
        console.log('data:'+JSON.stringify(data[i][0]['status']));
        while(data[i][0]['eq_name']=!undefined) {
            console.log('current data element:'+JSON.stringify(data[i][1]['eq_slug']));
            this.elements.ethGpibStatus[i].innerHTML = this._renderGPIBStatusTemplate(i, data[i][1]['eq_slug'], data[i][0]['status']);

            i++;
        }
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
        return `<label>
                    STATUS [${id}][${service_name}]: <span class="glyphicon glyphicon-${current.icon} ${current.color} ${current.service}">
                                            ${current.text}
                                    </span>
                </label>`;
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