import { LitElement, html, css } from 'lit-element';
import '@polymer/paper-dialog/paper-dialog.js'
import '@polymer/paper-button/paper-button.js'

class FmeterStdErrPopup extends LitElement {
  constructor() {
    super();

    this.meassage = '';
    this.traceback = '';

     /* Updating via WebSocket */
    window.socketIO.on('std_err', (data) => {

        dispatchEvent(new CustomEvent("current_meas_state_changed", {
            composed: true,
            bubbles: true,
            detail: {
                job_running: false
            }
        }));

        this.meassage = data.message;

        this.requestUpdate().then(() => this.openModal() );

    });
  }

  static get properties() {
    return {
      message: { type: String },
      traceback: { type: String }
    };
  }

  static get styles() {
    return css`
            .title {
                font-size: 45px;
                font-weight: 300;
            }
            
            .pd-10 {
                padding: 10px;
            }
            
            #modal {
                border-radius: 7px;
            }
            
            .red {
                color: darkred;
            }
            
            .small-text {
                font-weight: 300;
            }
            
            .text-align-center {
                text-align: center;
            }
    `;
  }

  render(){
    return html`
            <paper-dialog id="modal" modal class="pd-10">
               <div class="text-align-center">
                <h1><span class="title red">Hiba történt!</span></h1>
                <p class="small-text">mérés nem képes tovább müködni</p>
               </div>

              
              <div>
                <strong>elkapott hibajelenség: </strong><pre>${this.meassage}</pre>
                <pre>${this.traceback}</pre>
              </div>
                
              <div class="buttons">
                <paper-button class="sgx-blue" dialog-confirm autofocus>bezárás</paper-button>
              </div>
            </paper-dialog>
    `;
  }

  openModal() {
    this.shadowRoot.getElementById('modal').open();
  }
}

customElements.define('fmeter-std-err-popup', FmeterStdErrPopup);
