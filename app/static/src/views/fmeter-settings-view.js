import { LitElement, html, css } from 'lit-element';
import '@polymer/iron-pages/iron-pages.js';

/* Views */
import './fmeter-password-modify-view.js';
import './fmeter-global-variables-view.js';
import './fmeter-antennas-view.js';



class FmeterSettingsView extends LitElement {
    constructor() {
        super();
        this.selected = 1;
    }

    static get properties() {
        return {
            selected: { type: Number }
        };
    }

    static get styles() {
        return css`
            :host {
                display: flex;
                width: 800px;
                height: 600px;
            }
            
            .nav {
                flex-basis: auto;
                padding: 10px;
                border-right: 1px solid #050457;
            }
           
            
            .content {
              padding: 10px;
              flex-grow: 2;
            }
            
            
            ul {
              list-style-type: none;
              margin: 0;
              padding: 0;
              width: 200px;
              background-color: #f1f1f1;
            }
            
            li {
              display: block;
              color: #000;
              padding: 8px 16px;
              text-decoration: none;
            }
            
            /* Change the link color on hover */
            li:hover {
              background-color: #555;
              color: white;
            }
            
        `
    }
  render() {
    return html`
        <ul class="nav">
            <li @click=${() => this.selected = 0}>${_("antennas")}</li>
            <li @click=${() => this.selected = 1}>${_("instruments")}</li>
            <li @click=${() => this.selected = 1}>${_("global variables")}</li>
            <li @click=${() => this.selected = 2}>${_("modify password")}</li>
        </ul>
        <iron-pages selected="${this.selected}" class="content">
            <fmeter-antennas-view
            ></fmeter-antennas-view>
                 
            <fmeter-global-variables-view
            ></fmeter-global-variables-view>
        
            <fmeter-password-modify-view
            ></fmeter-password-modify-view>
        </iron-pages>

    `;
  }
}

customElements.define('fmeter-settings-view', FmeterSettingsView);
