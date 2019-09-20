import { LitElement, html, css } from 'lit-element';

import '@polymer/paper-toggle-button/paper-toggle-button.js';
import '@polymer/paper-item/paper-item.js';
import '@polymer/paper-item/paper-icon-item.js'
import '@polymer/paper-item/paper-item-body.js';
import '@polymer/paper-tabs/paper-tabs.js';
import '@polymer/paper-tabs/paper-tab.js';
import '@polymer/iron-pages/iron-pages.js';
import '@polymer/paper-progress/paper-progress.js';
import '@polymer/iron-icon/iron-icon.js';
import { cardStyles } from "../common/shared-styles.js";
import { spinnerStyle, sharedStyles } from "../common/shared-styles.js";
import '../common/icons.js';

import '../components/fmeter-modal.js';
import { errorNotification, successNotification } from "../common/notifications";

class FmeterServicesWidget extends LitElement {
  static get properties() {
    return {
      data: { type: Object },
      selectedTab: { type: Number }
    };
  }

  constructor() {
    super();

    this.URL = '/api/services';
    this.TIMEOUT = 2000;  // ms
    this.selectedTab = 0;
    this.data = {
      db_replication: {
        enabled: true,
        working: false,
        measure_run_state: '',
        measure_result_percent: '',
        pool_size: 0,
        state_message: ''
      },
      db_cleanup: {
        enabled: true,
        running_job: '',
        pending_jobs: [],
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
      ${spinnerStyle}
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
      
      .cursor-pointer {
        cursor: pointer;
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
    
    .inline {
      display: inline-block;
    }
    
    .log-messages {
        width: 650px;
        height: 400px;
        background-color: black;
        color: #4caf50;
    }
    
     .cleanup_service_modal {
        width: 620px;
        height 240px;
    };
    
    legend {
        background-color: #050457;
        color: #fff;
        padding: 3px 6px;
    }

    `;
  }

  toggleCleanupService(event){
    fetch(
        `/api/services/db_cleanup/toggle-enabled`,
        {method: 'POST'
    })
      .then(response => response.json())
      .then(json => {
          successNotification(json.msg);
      })
      .catch(error => console.log(error));
  }

  toggleBackupService(event){
    fetch(
        `/api/services/db_replication/toggle-enabled`,
        {method: 'POST'
    })
      .then(response => response.json())
      .then(json => {
          successNotification(json.msg);
      })
      .catch(error => console.log(error));
  }

  render(){
    return html`
            ${sharedStyles}
            <div class="slim-card">
                 <h3 class="card-header">${_('services')}</h3>

                     <paper-icon-item
                        class="cursor-pointer"
                     >
                       <iron-icon
                          icon="fmeter-icons:settings"
                          slot="item-icon"
                          class="spinner"
                          ?hidden=${!this.data.db_cleanup.running_job}
                       ></iron-icon>
                       <paper-item-body
                        @click=${() => this.shadowRoot.getElementById('cleanup_service_modal').show()}
                        two-line
                       >
                         ${this.data.db_cleanup.name}
                         <div secondary>
                            <strong>${_('active')}: </strong>
                            ${this.data.db_cleanup.running_job_name}
                            <strong>${_('pending')}: </strong>
                            ${this.data.db_cleanup.number_of_pending_jobs != 0 ?
                                this.data.db_cleanup.number_of_pending_jobs
                                  :
                            ' - '} ${_('qty')}
                          </div>
                       </paper-item-body>
                       <paper-toggle-button
                              ?disabled=${!window.current_user.is_admin}
                              ?checked=${this.data.db_cleanup.enabled}
                              @click=${this.toggleCleanupService}
                              class="green float-right">
                       </paper-toggle-button>
                       </paper-icon-item>
                                  
                       <fmeter-modal id="cleanup_service_modal">
                              <span slot="title">
                              ${this.data.db_cleanup.name}   
                              <paper-toggle-button
                                  ?disabled=${!window.current_user.is_admin}
                                  ?checked=${this.data.db_cleanup.enabled}
                                  @click=${this.toggleCleanupService}
                                  class="green float-right">
                              </paper-toggle-button>
                              </span>
                              <div slot="content" class="cleanup_service_modal">
                              
                                <ul>
                                    <li>
                                        <strong>${_('active')} ${_('job')}: </strong>
                                        ${this.data.db_cleanup.running_job_name}
                                    </li>
                                    <li>
                                        <strong>${_('pending')} ${_('jobs')}: </strong>
                                        ${this.data.db_cleanup.number_of_pending_jobs} ${_('qty')}
                                        
                                        <ul>
                                            ${this.data.db_cleanup.pending_jobs.map((job => html`
                                              <li>${job}</li>
                                            `))}
                                        </ul>
                                  </li>
                                </ul>   
                                <fieldset>
                                    <legend>${ _('Settings') }</legend>
                                    ${ _('delete older than') } <input type="number">${ _('days') } <button>${ _('Save') }</button>
                                </fieldset>                      
                            </div>
                       </fmeter-modal>

                     ${this.data.db_replication ? html`
                       <paper-icon-item
                        class="cursor-pointer"
                       >
                       <iron-icon 
                        icon="fmeter-icons:settings"
                        slot="item-icon"
                        class="spinner"
                        ?hidden=${!this.data.db_replication.working}
                       ></iron-icon>
                     
                       <paper-item-body 
                         @click=${() => this.shadowRoot.getElementById('backup_service_modal').show()}
                        two-line
                       >
                          ${this.data.db_replication.name}
                          <div secondary>
                            ${this.data.db_replication.measure_result_percent}
                          </div>
                       </paper-item-body>
                       <paper-toggle-button
                          ?disabled=${!window.current_user.is_admin}
                          ?checked=${this.data.db_replication.enabled}
                          @click=${this.toggleBackupService}
                          class="green float-right">
                      </paper-toggle-button>
                     </paper-icon-item>
                     
                     <fmeter-modal id="backup_service_modal">
                          <span slot="title">
                          ${this.data.db_replication.name}
                          <paper-toggle-button
                              ?disabled=${!window.current_user.is_admin}
                              ?checked=${this.data.db_replication.enabled}
                              @click=${this.toggleBackupService}
                              class="green float-right">
                          </paper-toggle-button>
                          </span>
                          <div slot="content">
                            <ul>
                                <li>
                                    Mérés futások: ${this.data.db_replication.measure_run_state}
                                </li>
                                <li>
                                    Mérés eredmények: ${this.data.db_replication.measure_result_percent}
                                </li>
                                <li>
                                    ${this.data.db_replication.state_message}                            
                                </li>
                                <li>
                                  <textarea class="log-messages">${this.data.db_replication.log_messages.map(item => html`[${item.timestamp}]: ${item.message}\n`)}</textarea>
                                </li>
                            </ul>                           
                          </div>
                      </fmeter-modal>
                     `:html``}
                      
            </div>
    `;
  }

}

customElements.define('fmeter-services-widget', FmeterServicesWidget);
