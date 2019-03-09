import { LitElement, html, css } from 'lit-element';
import '@polymer/paper-dialog/paper-dialog.js'
import '@polymer/paper-button/paper-button.js'

class FmeterSystemClockElement extends LitElement {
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
            
            .title {
                font-family: 'font-dotmatrix';
                font-size: 45px;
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
    `;
  }

  render(){
    return html`
          <div class="clock" @click="${this.toggleModal}">
              <div class="date">${this.date}</div>
              <div>${this.time}</div>
          </div>
          
            <paper-dialog id="modal" modal class="pd-10">
              <h1>
                <span class="title sgx-blue">FMeter</span>
                <small class="small-text">automatikus mérésvezérlő szoftver</small>
              </h1>
              <div>
                <p><strong>Verzió: </strong>${this.version}</p>
                <p><strong>Utolsó frissítés: </strong>${this.updatedOn}</p>
              </div>
                
              <div class="buttons">
                <paper-button class="sgx-blue" dialog-confirm autofocus>bezárás</paper-button>
              </div>
            </paper-dialog>
    `;
  }

  toggleModal() {
    this.shadowRoot.getElementById('modal').open();
  }
}

customElements.define('fmeter-system-clock-element', FmeterSystemClockElement);
