import { LitElement, html, css } from 'lit-element';
import './fmeter-modal.js';
import '../views/fmeter-upcoming-schedules-view.js';
import '@polymer/paper-dialog/paper-dialog.js';
import '@polymer/paper-button/paper-button.js';

class FmeterSystemClock extends LitElement {
  static get properties() {
    return {
      date: { type: String },
      time: { type: String },
      version: { type: String },
      updatedOn: { type: String }
    };
  }

  constructor() {
    super();
    this.date = 'NaN';
    this.time = 'NaN';
    this.version = 'NaN';
    this.updatedOn = 'NaN';
    this.modalVisible = false;

    /* Updating via WebSocket */
    window.socketIO.on('system_clock', (data) => {
        this.date = data.date;
        this.time = data.time;
    });
  }

  static get styles() {
    return css`
            .clock {
                cursor: pointer;
                font-family: 'font-dotmatrix';
                text-align: right;
                font-size: 23px;
                margin-top: 5px;
                color: #050457;
            }

            .date {
                font-size: 12px;
            }
            
            .pd-10 {
                padding: 10px;
            }
            
            #modal {
                border-radius: 7px;
            }
            
            .sgx-blue {
                color: #050457;
            }
            
            .small-text {
                text-transform: uppercase;
                font-weight: 300;
            }
            
            .title {
              color: #050457;
              text-transform: uppercase;
              font-weight: 300;
            }    
    `;
  }

  render(){
    return html`
          <div class="clock" @click="${this.toggleModal}">
              <div class="date">${this.date}</div>
              <div>${this.time}</div>
          </div>
          <fmeter-modal id="modal">
              <div slot="title">
                <h3 class="title">Közeledő ütemezések <small>( 15 perces ablak )</small></h3>
              </div>
              <span slot="content">
                <fmeter-upcoming-schedules-view></fmeter-upcoming-schedules-view>
              </span>
          </fmeter-modal>
    `;
  }

  toggleModal() {
    this.shadowRoot.getElementById('modal').show()
  }
}

customElements.define('fmeter-system-clock', FmeterSystemClock);
