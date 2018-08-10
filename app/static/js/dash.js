class DashWidget {

    constructor(setup) {
        this.updateInterval = setup.updateInterval * 1000; // s --> ms

        this.elements = {};

        this.endpoints = {
            get_is_working: '/get_is_working',
            get_version: '/get_version'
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
            eqTable: document.getElementById('eq_table'),
            date: document.getElementById('date'),
            version: document.getElementById('version'),
            ethGpibStatus: {
                1: document.getElementById('eth_gpib_status_1'),
                2: document.getElementById('eth_gpib_status_2')
            }
        }
    }
    
    update() {
        this._fetch(this.endpoints.get_is_working, (data)=>{
            this.setClock(data);
            this.setGPIBStatuses(data);

            /* Are we on the homepage? */
            if (this.elements.eqTable != null){
                this.setEqTable(data);
            }
        });
    }

    setClock(data){
        this.elements.date.innerHTML = `<strong>Rendszeridő:</strong> ${data.sys_time}`;
    }

    setGPIBStatuses(data){
        this.elements.ethGpibStatus[1].innerHTML = this._renderGPIBStatusTemplate(1, data.eth_gpib_status_1);
        this.elements.ethGpibStatus[2].innerHTML = this._renderGPIBStatusTemplate(2, data.eth_gpib_status_2);
    }

    setEqTable(data){
        this.elements.eqTable.innerHTML = this._renderEqStateTable(data);
    }

    setVersion(){
        this._fetch(this.endpoints.get_version, (data)=>{
            this.elements.version.innerHTML = 
                `<strong>Verzió:</strong> ${data["version"]}
                    <br>
                <strong>Frissítve:</strong> ${data["time"]}`;
        });
    }

    _renderEqStateTable(data){
        let dict =  data.measure_dict;
        let rows = ``;

        for (let key in dict){
            rows += `<tr class="lead ${dict[key] ? `success` : `` }">
                        <td>${key}</td>
                        <td>
                            ${dict[key] ? 
                                `<i class="glyphicon glyphicon-cog gly-spin"></i>`
                                    :
                                `<i class="glyphicon glyphicon-minus"></i>`
                            }
                        </td>
                     </tr>`;
        }

        return `<table class="table table-condensed">
                    <tbody>
                        ${rows}
                    </tbody>
                </table>`;
    }

    _renderGPIBStatusTemplate(id, stateCode){
        let lookup = {
            0: {
                text: 'nem elérhető',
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
                    ETH GPIB [${id}]: <span class="glyphicon glyphicon-${current.icon} ${current.color}">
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
            // There was a connection error of some sort
        };

        request.send();
    }
}