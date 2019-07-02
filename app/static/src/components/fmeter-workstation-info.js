import { LitElement, html, css } from 'lit-element';
import '@polymer/paper-progress/paper-progress.js';
import { cardStyles } from "../common/shared-styles.js";

class FmeterWorkstationInfo extends LitElement {
  static get properties() {
    return {
      ws: { type: Object }
    };
  }

  constructor() {
    super();

    fetch(`/api/services/system_diagnostics/info`)
      .then(response => response.json())
      .then(json => {

        this.ws = json;

      })
      .catch(error => console.log(error));

    window.socketIO.on('system_diagnostics', (payload) => {
        this.ws = payload;
    });

    this.ws = {
      os: {
        name: '',
        version: '',
        type: '',
        uptime: '',
        running_since: ''
      },
      cpu: {
        load_freq: 0.0,
        load_percent: 0.0
      },
      memory: {
        used: 0.0,
        total: 0.0,
        percent: 0.0
      },
      disks: [],
      db: {
        pool_usage: ''
      }
    };


  }

  static get styles() {
    return css`
      ${cardStyles}
      paper-progress {
        width: 100%;
      }
      
      paper-progress.ok {
        --paper-progress-active-color: green;
      }
      
      paper-progress.danger {
        --paper-progress-active-color: red;
      }
      
      .pd-10 {
        padding: 10px;
      }
      
      label {
        text-transform: uppercase;
      }
      
      .flex-inline {
          display: inline-flex;
          width: 100%
      }
      
      .flex-grow {
          flex-grow: 1;
      }
      
      li {
        font-size: 12px;
      }
      
      ul {
        list-style-type: none;
        padding-inline-start: 10px;
      }
     
    `;
  }

  render(){
    return html`
            <div class="slim-card">
                <h3 class="card-header">Szerver diagnosztika</h3>
                
                <div class="flex-inline">
                
                    <div class="flex-grow">
                    
                      <div class="pd-10">
                        <label>Processzor</label>
                        <div>
                            <ul>
                                <li><strong>Órajel: </strong>${this.ws.cpu.load_freq} Ghz</li>
                                <li><strong>Magok száma: </strong>${this.ws.cpu.core_count}</li>
                                <li><strong>Terhelés: </strong>${this.ws.cpu.load_percent} %</li>
                            </ul>
                            <paper-progress
                                      class="${this.ws.load_percent > 65 ? 'danger':'ok'}"
                                      .value=${this.ws.cpu.load_percent}
                                      min="0"
                                      step="0.1"
                                      max="100">
                            </paper-progress>
                        </div>
                      </div>
                      
                      <div class="pd-10">
                        <label>Memória</label>
                        <div>
                            <ul>
                                <li>${this.ws.memory.used} GB / ${this.ws.memory.total} GB ( ${this.ws.memory.percent} % )</li>
                            </ul>
                            <paper-progress
                                      class="${this.ws.memory.percent > 65 ? 'danger':'ok'}"
                                      .value=${this.ws.memory.percent}
                                      min="0"
                                      step="0.1"
                                      max="100">
                            </paper-progress>
                        </div>
                      </div>
                      
                    </div>
                    
                    <div class="flex-grow">
                      <div class="pd-10">
                         <label>Rendszer</label>
                          <div>
                              <ul>
                                  <li><strong>OS: </strong>${this.ws.os.type}</li>
                                  <li><strong>Verzió: </strong>${this.ws.os.version}</li>
                                  <li><strong>Név: </strong>${this.ws.os.name}</li>
                                  <li><strong>UpTime: </strong>${this.ws.os.uptime}</li>
                                  <li><strong>Indítás: </strong>${this.ws.os.running_since}</li>
                              </ul>
                          </div>
                      </div>
                      <div class="pd-10">
                         <label>Adatbázis</label>
                          <div>
                              <ul>
                                  <li><strong>Kapcsolatok: </strong>${this.ws.db.pool_usage}</li>
                              </ul>
                          </div>
                      </div>
                    </div>
                    
                </div>

                    
                    
                          
                    <div class="pd-10">
                      <label>Meghajtók</label>
                      <div>
                      ${this.ws.disks.map(disk => {
                            return html`
                              <div><strong>Eszköz: </strong> ${disk.device} (${disk.fs_type})</div>
                             <ul>                           
                              <li><strong>"${disk.mountpoint}"</strong> meghatjó</li>
                              <li>${disk.used} / ${disk.total} ( ${disk.usage_percent} % )</li>
                             </ul>
  
                             <paper-progress
                                    class="${disk.usage_percent > 65 ? 'danger':'ok'}"
                                    .value=${disk.usage_percent}
                                    min="0"
                                    step="0.1"
                                    max="100">
                            </paper-progress>
                      `})}
                      </div>
                    </div>
                    
            </div>
    `;
  }

}

customElements.define('fmeter-workstation-info', FmeterWorkstationInfo);
