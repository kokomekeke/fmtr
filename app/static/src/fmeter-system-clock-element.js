import { LitElement, html, css } from 'lit-element';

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
                color: #050457;
                font-family: 'font-dotmatrix';
                font-size: 45px;
            }
       
            
            /*modal*/
            .modal-window {
              position: fixed;
              background-color: rgba(0, 0, 0, 0.7);
              top: 0;
              right: 0;
              bottom: 0;
              left: 0;
              z-index: 999;
              /*transition: all 0.3s;*/
            }

            .modal-window > div {
              width: 650px;
              position: absolute;
              top: 50%;
              left: 50%;
              -webkit-transform: translate(-50%, -50%);
                      transform: translate(-50%, -50%);
              padding: 2em;
              background: #ffffff;
              color: #333333;
            }

            .modal-close {
              color: #aaa;
              cursor: pointer;
            }
            .modal-close:hover {
              color: #000;
            }
    `;
  }

  render(){
    return html`
          <div class="clock" @click="${this.toggleModal}">
              <div class="date">${this.date}</div>
              <div>${this.time}</div>
          </div>

          ${this.modalVisible ? html`
          <div id="open-modal" class="modal-window">
              <div>
                <h1><span class="title">FMeter</span><small>automatikus mérésvezérlő szoftver</small></h1>

                <div>
                    <p><strong>Verzió: </strong>${this.version}</p>
                    <p><strong>Utolsó frissítés: </strong>${this.updatedOn}</p>
                    
                </div>
                
                <div @click="${this.toggleModal}">
                  <h3 class="modal-close">BEZÁRÁS</h3>
                <div>
              </div>
          </div>`
          :html``}
        
    `;
  }

  toggleModal() {
    this.modalVisible = !this.modalVisible;
  }
}

customElements.define('fmeter-system-clock-element', FmeterSystemClockElement);
