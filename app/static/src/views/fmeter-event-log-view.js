import { PolymerElement, html } from '@polymer/polymer';
import '@polymer/paper-item/paper-item.js';
import '@polymer/paper-item/paper-icon-item.js'
import '@polymer/paper-item/paper-item-body.js';
import '@polymer/iron-icon/iron-icon.js';

import '../components/fmeter-queue-widget.js';
import '../fmeter-pagination.js';
import '../components/fmeter-workstation-info.js';

import '../common/icons.js';
import { sharedStyles, tableStyles } from "../common/shared-styles";


class FmeterEventLogView extends PolymerElement {

  static get template() {
    return html`
         ${sharedStyles}
         <style>
            :host {
                display: block;
                @apply --layout-vertical;
                width: 800px;
            }
            ${tableStyles}
        </style>
        <select class="sgx-select" on-change="onSelectChange">
            <option value="0">---</option>
            <option value="1000">FMeter indítás</option>
            <option value="1001">FMeter leállítás</option>
            <option value="5000">DB takarítás</option>
        </select>
        <hr>
        <fmeter-pagination
           id="paginator"
           total="[[totalCount]]"
           page="{{page}}"
           limit="[[perPage]]"
           size="0"
           class="layout self-end">
        </fmeter-pagination>
        <table class="sgx-table w100">
        <thead>
            <tr>
                <!--<th>index</th>-->
                <th>Időbélyeg</th>
                <th>Megjegyzés</th>
            </tr>
        </thead>
        <tbody>
            <template is="dom-repeat" items="[[events]]">
                <tr>
                    <!--<td class="center-in-cell" style="width: 50px;">[[index]]</td>-->
                    <td class="center-in-cell" style="width: 220px;">[[item.timestamp]]</td>
                    <td class="center-in-cell" style="width: 220px;">[[item.message]]</td>
                </tr>

            </template>
        </tbody>
    </table>
    <a href="/eventlog">Régi eventlog nézet</a>
    `;
  }

  static get properties() {
    return {
        events: {
            type: Array
        },
        page: {
            type: Number,
            observer: 'loadData',
            value: () => 1
        },
        perPage: {
            type: Number,
            value: () => 15
        },
        totalCount: {
            type: Number,
            value: () => 0
        },
        type: {
            type: Number,
            value: () => 0
        }
    }
  }

  constructor() {
    super();
    this.loadData();
  }

  loadData() {
      fetch(`/api/eventlog/${this.get('page')}?type=${this.get('type')}`)
        .then(response => response.json())
        .then(json => {

            this.set('events', json.items);
            this.set('perPage', json.per_page);
            // this.set('page', json.page);
            this.set('totalCount', json.total_count);
            // setTimeout(this.pollServer.bind(this), this.TIMEOUT);

        })
        .catch(error => console.log(error));
  }

  onSelectChange(event) {
      this.set('type', event.path[0].value);
      this.set('page', 0);
      this.set('totalCount', 0);
      this.loadData();
  }
}

customElements.define('fmeter-event-log-view', FmeterEventLogView);
