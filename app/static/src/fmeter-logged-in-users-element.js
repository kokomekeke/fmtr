import { LitElement, html, css } from 'lit-element';

class FmeterLoggedInUsersElement extends LitElement {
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

            /* The container <div> - needed to position the dropdown content */
            .dropdown {
              position: relative;
              display: inline-block;
            }

            /* Dropdown Content (Hidden by Default) */
            .dropdown-content {
              display: none;
              position: absolute;
              min-width: 150px;
              z-index: 1;
              margin-left: -40px;
              margin-top: 5px;
              line-height: 1.2rem;
            }

            .dropdown:hover .dropdown-content {display: block;}

            .dropdown-title {
                padding: 2px;
                font-size: 14px;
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
            
            .slim-card {
                border: 1px solid #e3e3e3;
                margin: 5px;
                color: #000000;
                border-radius: 3px;
                background-color: #fff;
                box-shadow: 0 2px 2px 0 rgba(0, 0, 0, 0.14), 0 1px 5px 0 rgba(0, 0, 0, 0.12), 0 3px 1px -2px rgba(0, 0, 0, 0.2);
            }
    `;
  }

  render(){
    return html`
            <div class="dropdown">
                
                <div class="indicator" title="Bejelentkezett felhasználók">
                    <svg>
                        <path d="M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5c-1.66 0-3 1.34-3 3s1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5C6.34 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z"></path>
                    </svg>
                    <span class="num-indicator">${this.loggedInUsers.length}</span>
                </div>
			    
                <div class="dropdown-content">
                    <div class="slim-card">
                        <div class="card-header dropdown-title">Bejelentkezett felhasználók</div>
                        <div class="pd-10">
                          <ul>
                            ${this.loggedInUsers.map(user => html`
                              <li>${user}</li>
                            `)}
                          </ul>
                        </div>
                      </div>
                </div>
                
            </div>
  `;
  }
}

customElements.define('fmeter-logged-in-users-element', FmeterLoggedInUsersElement);
