import { LitElement, html, css } from 'lit-element';

import '@polymer/paper-progress/paper-progress.js';
import { cardStyles } from "../common/shared-styles.js";

class FmeterServicesWidget extends LitElement {
  static get properties() {
    return {
      data: { type: Object }
    };
  }

  constructor() {
    super();

    this.URL = '/api/services-status';
    this.TIMEOUT = 2000;  // ms
    this.data = {
      cleanup_service: {
        running_job: '',
        number_of_pending_jobs: 0
      }
    };

    this.pollServer();
  }

  pollServer() {
    window.axios.get(this.URL).then(response => {

      this.data = response.data;

      setTimeout(this.pollServer.bind(this), this.TIMEOUT);
    }).catch( error => console.debug(error) );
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
                <h3 class="card-header">Folyamatok</h3>
                
                <div class="flex-inline">
                
                
                    <div class="flex-grow">
                      <div class="pd-10">
                        <label>Takarítás</label>
                        <div>
                            <ul>
                                <li>
                                    <strong>Aktív feladat: </strong>
                                    ${this.data.cleanup_service.running_job}
                                </li>
                                <li>
                                    <strong>Várakozó feladatok: </strong>
                                    ${this.data.cleanup_service.number_of_pending_jobs} db
                                </li>
                            </ul>
                        </div>
                      </div>              
                    </div>
                </div>      
            </div>
    `;
  }

}

customElements.define('fmeter-services-widget', FmeterServicesWidget);
