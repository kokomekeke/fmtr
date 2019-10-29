import { LitElement, html, css } from 'lit-element';
import '@polymer/paper-input/paper-input.js';
import '@polymer/paper-button/paper-button.js';
import '../common/icons.js';
import {tableStylesCss} from "../common/shared-styles.js";


class FmeterGlobalVariablesView extends LitElement {

    constructor() {
        super();
        this.globalVariables = [];

        fetch('/api/settings/global_variables')
            .then(response => response.json())
            .then(json => {
                this.globalVariables = json;
            })
            .catch(error => console.log(error));
    }

    static get properties() {
        return {
            globalVariables: { type: Array }
        }
    }

  static get styles() {
    return css`
      ${tableStylesCss}
    `;
  }

  render() {
    return html`
         
        <h2>${_("global variables")}</h2>
        <table class="sgx-table w100">
            <thead>
                <tr>
                    <!--<th>index</th>-->
                    <th>${_("name")}</th>
                    <th>${_("value")}</th>
                </tr>
            </thead>
            <tbody>
                ${this.globalVariables.map((row) => html`
    
                    <tr>
                        <td class="center-in-cell" style="width: 220px;">${row.name}</td>
                        <td class="center-in-cell" style="width: 220px;">${row.value}</td>
                    </tr>
                    
                `)}
            </tbody>
        </table>
         
    `;
  }



}

customElements.define('fmeter-global-variables-view', FmeterGlobalVariablesView);
