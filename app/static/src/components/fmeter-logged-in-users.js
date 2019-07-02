import { LitElement, html, css } from 'lit-element';
import './fmeter-modal.js';

class FmeterLoggedInUsers extends LitElement {
  static get properties() {
    return {
      loggedInUsers: { type: Array }
    };
  }

  constructor() {
    super();
    this.loggedInUsers = [];

    window.addEventListener('logged_in_users_updated', (event) => {
        this.loggedInUsers = event.detail.users;
    });

  }

  static get styles() {
    return css`
            :host {
              display: block;
            }
            
            .d-inline-block {
                display: inline-block;
            }
            
			.num-indicator {
				color: #337ab7;
				font-weight: bold;
			}
            
            svg {
              height: 24px;
              width: 24px;
              fill: #050457;
            }
            
            .pd-10 {
                padding: 10px;
            }
            
            .indicator { 
                padding-top: 10px;
            }
            
            .indicator:hover {
                cursor: pointer;
            }
    `;
  }

  openModal() {
    this.shadowRoot.getElementById('modal').show();
  }

  render(){
    return html`
            <div 
                @click="${this.openModal}"
                class="indicator"
                title="Bejelentkezett felhasználók"
            >
                <svg>
                    <path d="M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5c-1.66 0-3 1.34-3 3s1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5C6.34 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z"></path>
                </svg>
                <span class="num-indicator">${this.loggedInUsers.length}</span>
            </div>
            
            <fmeter-modal id="modal">
                <div slot="title">Bejelentkezett felhasználók</div>
                <span slot="content">
                  <ul>
                    ${this.loggedInUsers.map(user => html`
                        <li>${user}</li>
                    `)}
                  </ul>
                </span>
            </fmeter-modal>
`;
  }
}

customElements.define('fmeter-logged-in-users', FmeterLoggedInUsers);
