import { LitElement, html, css } from 'lit-element';
import './fmeter-modal.js';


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
            
            pre {
                background-color: black;
                color: white;
                padding: 10px;
                border-radius: 7px;
            }
    `;
  }

  render(){
    return html`
            <fmeter-modal class="pd-10">
               <div slot="title" class="text-align-center">
                <h1><span class="title red">Hiba történt!</span></h1>
                <p class="small-text">mérés nem képes tovább müködni</p>
               </div>

              
              <div slot="content">
                <strong>elkapott hibajelenség: </strong>
                
                <pre>${this.meassage}</pre>
                ${this.traceback ?
                    html`<pre>${this.traceback}</pre>`
                    :
                    html``
                }
                <slot name="error_reporting_contact"></slot>
              </div>
                
              <div class="buttons">
                <paper-button class="sgx-blue" dialog-confirm autofocus>bezárás</paper-button>
              </div>
            </fmeter-modal>
    `;
  }

  openModal() {
    this.shadowRoot.querySelector('fmeter-modal').show();
  }
}

customElements.define('fmeter-std-err-popup', FmeterStdErrPopup);
