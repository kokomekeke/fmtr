import { LitElement, html, css } from 'lit-element';
import {tableStylesCss} from "../common/shared-styles.js";


class FmeterAntennasView extends LitElement {

    constructor() {
        super();
        this.antennas = [];

        fetch('/api/settings/antennas')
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
        <table class="sgx-table w100">
            <thead>
                <tr>
                    <!--<th>index</th>-->
                    <th>${_("name")}</th>
                    <th>${_("k factor")}</th>
                    <th>${_("assigned equipments")}</th>
                </tr>
            </thead>
            <tbody>
                ${this.antennas.map((row) => html`
    
                    <tr>
                        <td class="center-in-cell" style="width: 220px;">${row.name}</td>
                        <td class="center-in-cell">${row.k_factor}</td>
                        <td class="center-in-cell" style="text-align: left;">
                            <ul>${row.equipments.map((eq) => html`
                                <li>${eq.name}</li>
                            `)}</ul>
                        </td>
                    </tr>
                    
                `)}
            </tbody>
        </table>
         
    `;
  }



}

customElements.define('fmeter-antennas-view', FmeterAntennasView);
