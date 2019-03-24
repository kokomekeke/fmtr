/*
@license
Copyright (c) 2016 The Polymer Project Authors. All rights reserved.
This code may only be used under the BSD style license found at http://polymer.github.io/LICENSE.txt
The complete set of authors may be found at http://polymer.github.io/AUTHORS.txt
The complete set of contributors may be found at http://polymer.github.io/CONTRIBUTORS.txt
Code distributed by Google as part of the polymer project is also
subject to an additional IP rights grant found at http://polymer.github.io/PATENTS.txt
*/

import {PolymerElement, html} from '@polymer/polymer';
import '@polymer/iron-ajax/iron-ajax.js';
import '@polymer/iron-list/iron-list.js';
import '@polymer/paper-dialog/paper-dialog.js';
import '@polymer/paper-button/paper-button.js';
import '@polymer/paper-item/paper-item.js';
import '@polymer/paper-spinner/paper-spinner.js';
import '@polymer/paper-icon-button/paper-icon-button.js';
import '@polymer/paper-tabs/paper-tabs.js';
import '@polymer/paper-tabs/paper-tab.js';
import '@polymer/iron-pages/iron-pages.js';

import './components/moment-js.js';
import './components/fmeter-datetime-picker.js';

import './common/icons.js';
import './fmeter-pagination.js';
import {sharedStyles} from "./common/shared-styles";



class FmeterMeasureResultIndexView extends PolymerElement {

  static get template() {
    return html`
         ${sharedStyles}
         <style>
          :host {
                display: block;
            }

            .results-list {
                max-height: 400px;
                background-color: #f5f5f5;
                /*border: 2px solid #050457;*/
            }

            .results-item {
                color: inherit;
                text-decoration: none;
            }

            .results-list paper-item:hover {
                background-color: rgba(119, 119, 119, 0.1)
            }

            .results-list paper-item paper-icon-button {
                display: none;
            }

            .results-list paper-item:hover paper-icon-button {
                display: block;
            }
        </style>
        <iron-ajax
                id="runIndexAjax"
                url="[[measureRunIndexEndpoint]][[measure.id]]"
                last-response="{{runs}}"
                params="[[runIndexParams]]"
                loading="{{loading}}"
                auto="[[opened]]">
        </iron-ajax>

        <div class="layout horizontal center" hidden="[[loading]]">
            <fmeter-pagination
                    id="paginator"
                    total="[[runs.total_count]]"
                    page="{{page}}"
                    limit="[[perPage]]"
                    size="0"
                    class="layout self-end">
            </fmeter-pagination>
            <div class="flex"></div>
            <span class="badge">[[runs.total_count]] db eredmény</span>
        </div>
        <div class="scrollbox sgx-scrollbar results-list slim-card" hidden="[[loading]]">
            <!--<iron-list items="[[runs]]" as="run">-->

                <template id="runRepeater" is="dom-repeat" items="[[runs.items]]" as="run">
                    <paper-item id="container">
                        <a class="results-item flex" href="[[measureRunDetailEndpoint]][[run.id]]" target="_blank" tabindex="-1">
                            <paper-item-body class="flex" title="[[run.id]]">
                                <moment-js date="[[run.start_at]]"
                                        date-format="YYYY-MM-DDTHH:mm:ss"
                                        format="YYYY/MM/DD, HH:mm:ss">
                                </moment-js>
                            </paper-item-body>
                        </a>

                        <paper-icon-button class="hoverable" icon="fmeter-icons:delete" on-tap="onOpenDeleteRunConfirm">
                        </paper-icon-button>

                        <paper-dialog id="deleteRunConfirmModal" modal>
                            <h2>Eredmény törlés megerősítése</h2>
                            <div>
                                <p>Biztosan törölni szeretné a "
                                    <bold>[[measure.name]]</bold>
                                    <moment-js date="[[run.start_at]]" date-format="YYYY-MM-DDTHH:mm:ss"
                                            format="YYYY/MM/DD, HH:mm:ss"></moment-js>
                                    " mérési eredményt, azonosító ([[run.id]])?
                                </p>
                            </div>

                            <div class="buttons">
                                <paper-button raised dialog-dismiss autofocus>Nem</paper-button>
                                <paper-button raised dialog-confirm on-tap="onConfirmDeleteRun">Igen</paper-button>
                            </div>
                        </paper-dialog>

                        <iron-ajax
                                id="deleteRunAjax"
                                method="DELETE"
                                url="[[measureRunDeleteEndpoint]][[run.id]]"
                                loading="{{runDeleteLoading}}">
                        </iron-ajax>
                    </paper-item>
                </template>

            <div hidden="[[runs.items.length]]">A megadott idősávban jelenleg nincs felvett eredmény.</div>
            <!--</iron-list>-->
        </div>
        <div class="layout-load" hidden="[[!loading]]">
            <paper-spinner active="[[loading]]" hidden="[[!loading]]"></paper-spinner>
            <label hidden="[[!loading]]">Futások betöltése ...</label>
        </div>

    `;
  }

  static get properties() {

                return {
                    measureRunIndexEndpoint: {
                        type: String,
                        notify: true
                    },
                    measureRunDetailEndpoint: {
                        type: String,
                        notify: true
                    },
                    measureRunDeleteEndpoint: {
                        type: String,
                        notify: true
                    },
                    measure: {
                        type: Object,
                        notify: true
                    },
                    opened: {
                        type: Boolean,
                        notify: true,
                        reflectToAttribute: true,
                        // value: () => false
                    },
                    page: {
                        type: Number,
                        notify: true,
                        value: 1
                    },
                    perPage: {
                        type: Number,
                        notify: true,
                        value: 50
                    },
                    runIndexParams: {
                        type: Object,
                        notify: true
                    },


                    beginTimestamp: {
                        type: String,
                        notify: true
                    },
                    endTimestamp: {
                        type: String,
                        notify: true
                    },
                };
            }

            static get observers() {
                return [
                    'observePageChange(page)',
                    'observeTimeserie(beginTimestamp, endTimestamp)',
                ];
            }

            observePageChange(page) {
                this.set('runIndexParams', {
                    page: page,
                    per_page: this.get('perPage'),
                    from_str: this.get('beginTimestamp'),
                    to_str: this.get('endTimestamp')
                });
            }

            observeTimeserie(beginTimestamp, endTimestamp) {
                this.set('runIndexParams.from_str', beginTimestamp);
                this.set('runIndexParams.to_str', endTimestamp);
            }



            onOpenDeleteRunConfirm(event) {
                event.model.root.$.deleteRunConfirmModal.open();
            }
            onConfirmDeleteRun(event) {
                let request = event.model.root.$.deleteRunAjax.generateRequest();
                let run = this.get('runs').indexOf(event.model.run);
                let self = this;
                let container = event.model.root.$.container;
                container.updateStyles({
                    'background-color': '#f5f5f5',
                    'border': 'red solid 1px',
                });

                request.completes.then(function (req) {
                        // succesful request, argument is iron-request element
                        let response = req.response;
                        console.debug('run deleted', response);

                        container.updateStyles({
                            'background-color': 'transparent',
                            'border': 'none',
                        });

                        self.$.runIndexAjax.generateRequest();



                        self.$.runRepeater.render();
                        // self.splice('runs', run, 1);
                        // self.dispatchEvent(new CustomEvent('measure-refresh', {composed: true, bubbles: true}));
                    }, function (rejected) {
                        // failed request, argument is an object
                        let req = rejected.request;
                        let error = rejected.error;
                        console.warn('run delete failed', error);
                    }
                );
            }

}

customElements.define('fmeter-measure-result-index-view', FmeterMeasureResultIndexView);
