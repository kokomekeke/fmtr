import { LitElement, html, css } from 'lit-element';

import '@polymer/paper-toggle-button/paper-toggle-button.js';
import '@polymer/paper-progress/paper-progress.js';
import { cardStyles } from "../common/shared-styles.js";
import {errorNotification, successNotification} from "../common/notifications";

class FmeterServicesWidget extends LitElement {
  static get properties() {
    return {
      data: { type: Object }
    };
  }

  constructor() {
    super();

    this.URL = '/api/services/status-list';
    this.TIMEOUT = 2000;  // ms

    this.data = {
      cleanup_service: {
        enabled: true,
        running_job: '',
        number_of_pending_jobs: 0
      }
    };

    this.pollServer();
  }

  pollServer() {

    fetch(this.URL)
      .then(response => response.json())
      .then(json => {

        this.data = json;
        setTimeout(this.pollServer.bind(this), this.TIMEOUT);

      })
      .catch(error => console.log(error));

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
       
      .float-right {
        float: right;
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
     
     paper-toggle-button.green {
              --paper-toggle-button-checked-bar-color:  var(--paper-green-500);
              --paper-toggle-button-checked-button-color:  var(--paper-green-500);
              --paper-toggle-button-checked-ink-color: var(--paper-green-500);
    }
    `;
  }

  toggleCleanupService(event){
    fetch(
        `/api/services/cleanup_service/toggle-enabled`,
        {method: 'POST'
    })
      .then(response => response.json())
      .then(json => {
        if (json.successful) {
          successNotification(json.msg);
        } else {
          errorNotification(json.msg);
        }

      })
      .catch(error => console.log(error));
  }

  render(){
    return html`
            <div class="slim-card">
                <h3 class="card-header">Folyamatok</h3>
                
                <div class="flex-inline">
                
                
                    <div class="flex-grow">
                      <div class="pd-10">
                        <label>
                            CleanupService
                            <paper-toggle-button
                                ?disabled=${!window.current_user.is_admin}
                                ?checked=${this.data.cleanup_service.enabled}
                                @click=${this.toggleCleanupService}
                                class="green float-right">
                            </paper-toggle-button>
                            
                          </label>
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
