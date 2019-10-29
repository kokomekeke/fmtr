import { LitElement, html, css } from 'lit-element';
import {tableStylesCss} from "../common/shared-styles.js";


class FmeterEquipmentsView extends LitElement {

    constructor() {
        super();
        this.antennas = [];

        fetch('/api/settings/equipments')
            .then(response => response.json())
            .then(json => {
                this.antennas = json;
            })
            .catch(error => console.log(error));
    }

    static get properties() {
        return {
            antennas: { type: Array }
        }
    }

  static get styles() {
    return css`
      ${tableStylesCss}
    
        

    `;
  }

  render() {
    return html`
         
        <h2>${_("antennas")}</h2>

        <table class="sgx-table">
            <thead>
                <tr>
                    <!--<th>index</th>-->
                    <th>${_("measure")}</th>
                    <th>${_("visa adress")}</th>
                    <th>${_("antenna")}</th>
                </tr>
            </thead>
            <tbody>
                ${this.antennas.map((row) => html`
    
                    <tr>
                        <td class="center-in-cell" style="width: 120px;">${row.name}</td>
                        <td class="center-in-cell">${row.visa_addr}</td>
                        <td class="center-in-cell" style="text-align: left;">
                            <ul>${row.antennas.map((a) => html`
                                <li>${a.name}</li>
                            `)}</ul>
                        </td>
                    </tr>
                    
                `)}
            </tbody>
        </table>

    `;
  }



}

customElements.define('fmeter-equipments-view', FmeterEquipmentsView);
