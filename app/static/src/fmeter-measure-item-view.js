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
import '@polymer/iron-collapse/iron-collapse.js';
import '@polymer/iron-icon/iron-icon.js';
import '@polymer/iron-list/iron-list.js';
import '@polymer/iron-pages/iron-pages.js';
import '@polymer/paper-button/paper-button.js';
import '@polymer/paper-checkbox/paper-checkbox.js';
import '@polymer/paper-dialog/paper-dialog.js';
import '@polymer/paper-icon-button/paper-icon-button.js';
import '@polymer/paper-item/paper-icon-item.js';
import '@polymer/paper-tabs/paper-tabs.js';
import './components/moment-js.js';

import './fmeter-measure-configuration-view.js';
import './fmeter-measure-result-index-view.js';

import './common/icons.js';
import './fmeter-pagination.js';
import { sharedStyles } from './common/shared-styles.js';
import {successNotification} from "./common/notifications.js";


class FmeterMeasureItemView extends PolymerElement {

    static get template() {
        return html`
         ${sharedStyles}
         <style>
            :host {
                display: block;
            }

            td, th {
                width: 50%;
            }

            paper-icon-item {
                padding: 0px;
            }

            paper-item-body {
                margin-left: 16px;
                margin-right: 16px;
            }
        </style>
         <iron-ajax
                id="measureRunImmediatelyAjax"
                method="POST"
                handle-as="json"
                content-type="application/json"
                url="/measurements/[[measure.id]]/schedule_now">
            <!--url="[[measureRunImmediatelyEndpoint]][[measure.id]]/">-->
        </iron-ajax>
        <iron-ajax
                id="measureDeleteAjax"
                method="GET"
                handle-as="json"
                content-type="application/json"
                url="[[measureDeleteEndpoint]][[measure.id]]">
        </iron-ajax>

        <paper-dialog id="deleteConfirmModal" modal>
            <h2>Mérés törlés megerősítése</h2>
            <div>
                <p>Biztosan törölni szeretné a "
                    <bold>[[measure.name]]</bold>
                    " mérést, azonosító ([[measure.id]])?
                </p>
            </div>

            <div class="buttons">
                <paper-button raised dialog-dismiss autofocus>Nem</paper-button>
                <paper-button raised dialog-confirm on-tap="onDelete">Igen</paper-button>
            </div>
        </paper-dialog>


        <paper-icon-item id="item">
            <div slot="item-icon" class="layout horizontal center">
                <paper-checkbox checked="[[checked]]" on-tap="onSelectChange" disabled="[[disabled]]"></paper-checkbox>
                <paper-icon-button class="sgx-color" on-tap="onToggle" icon="[[currentIcon]]" disabled="[[disabled]]"></paper-icon-button>


                <!--<input type="checkbox"-->
                <!--class="export-check-box"-->
                <!---->
                <!--disabled-->
                <!--onclick="exp_widget.setCheckBoxState(this)"-->
                <!--hidden="[[!measure.no_runs]]">-->
                <!--<input type="checkbox"-->
                <!--class="export-check-box"-->
                <!--value="{{ measure.id }}"-->
                <!--onclick="exp_widget.setCheckBoxState(this)"-->
                <!--hidden="[[!measure.no_runs]]">-->
            </div>

            <paper-item-body on-tap="onToggle" two-lines class="flex">
                <label title="[[measure.id]]">{{ measure.name }}</label>
                <div class="delete-status" hidden$="[[!deleteStatus]]">
                    <label>[[deleteStatus.message]]</label>
                    <paper-progress
                            value="[[deleteStatus.deleted]]"
                            min="0"
                            step="1"
                            max="[[deleteStatus.runs]]">
                    </paper-progress>
                </div>
            </paper-item-body>

            <a href="[[measurementEditorEndpoint]][[measure.id]]" target="_blank" disabled="[[disabled]]" hidden="[[storage]]">
                <paper-icon-button class="hoverable"
                                   icon="fmeter-icons:settings"
                                   disabled="[[disabled]]"
                                   title="Szerkesztés">
                </paper-icon-button>
            </a>

            <!--TODO: vegig kell vezetni az url parameterkent, hogy url_forral lehessen resolvolni-->
            <a href="/timeseries/[[measure.id]]/" target="_blank">
                <paper-icon-button class="hoverable"
                                   icon="fmeter-icons:access-time"
                                   disabled="[[disabled]]"
                                   title="Idősor">
                </paper-icon-button>
            </a>

            <paper-icon-button class="hoverable"
                               icon="fmeter-icons:play-arrow"
                               on-tap="onRun"
                               hidden="[[storage]]"
                               disabled="[[disabled]]"
                               title="Indítás most">
            </paper-icon-button>

            <!--Indítás most-->
            <!--<paper-button raised class="small" on-tap="onSchedule">-->
            <!--<iron-icon icon="fmeter-icons:schedule" aria-hidden="true"></iron-icon>-->
            <!--<label>Ütemezés</label>-->
            <!--</paper-button>-->

            <paper-icon-button icon="fmeter-icons:delete" on-tap="onConfirmDelete"  disabled="[[disabled]]"
                               title="Törlés"
                               class="btn-danger">
            </paper-icon-button>


        </paper-icon-item>


        <iron-collapse id="contentCollapse" class="collapse" opened="{{opened}}">
            <div id="measure-data-{{ measure.id }}" class="well well-smt">
                <paper-tabs selected="{{selectedTab}}" class="nav nav-tabs nav-justified" role="tablist">
                    <paper-tab>Paraméterek</paper-tab>
                    <paper-tab>Eredmények</paper-tab>
                    <paper-tab>Ütemezés</paper-tab>
                </paper-tabs>
                <iron-pages selected="[[selectedTab]]">
                    <fmeter-measure-configuration-view
                            opened="[[opened]]"
                            measure-id="[[measure.id]]"
                            measure-configuration-endpoint="[[measureConfigurationEndpoint]]">
                    </fmeter-measure-configuration-view>

                    <fmeter-measure-result-index-view
                            id="resultList"
                            begin-timestamp="[[beginTimestamp]]"
                            end-timestamp="[[endTimestamp]]"
                            opened="[[opened]]"
                            measure="[[measure]]"
                            measure-run-delete-endpoint="[[measureRunDeleteEndpoint]]"
                            measure-run-detail-endpoint="[[measureRunDetailEndpoint]]"
                            measure-run-index-endpoint="[[measureRunIndexEndpoint]]">
                    </fmeter-measure-result-index-view>


                    <div class="tab-pane schedules" id="scheduling-{{ measure.id }}">
                        <fmeter-pagination
                                id="schedulePaginator"
                                total="[[measure.schedule_count]]"
                                page="{{schedulePage}}"
                                limit="[[schedulePerPage]]"
                                size="2"
                                class="layout self-end">
                        </fmeter-pagination>


                        <table class="table table-striped">
                            <tr>
                                <th>Indítva</th>
                                <th>Befejezve</th>
                                <th>Következő futás</th>
                                <th>Ütemezés típusa</th>
                                <!--<th>Futás típusa</th>-->
                                <!--<th>Aktuális státusz</th>-->
                                <th hidden="{{storage}}" class="text-right" colspan="3">Műveletek</th>
                            </tr>

                            <!--<iron-list items="[[schedules]]" as="schedule">-->
                            <template is="dom-repeat" items="[[schedules]]" as="schedule">
                                <tr id="container">
                                    <td>
                                        <moment-js date="[[schedule.start_date]]" date-format="YYYY-MM-DDTHH:mm:ss"
                                                   format="YYYY/MM/DD, HH:mm:ss"></moment-js>
                                    </td>
                                    <td>
										<template is="dom-if" if="{{!isScheduleInfinite(schedule)}}">
											<moment-js date="[[schedule.end_date]]" date-format="YYYY-MM-DDTHH:mm:ss"
													   format="YYYY/MM/DD, HH:mm:ss"></moment-js>
										</template>
										<template is="dom-if" if="{{isScheduleInfinite(schedule)}}">
											Végtelen
										</template>
                                    </td>
                                    <td>
                                        <moment-js date="[[schedule.next_run_time]]" date-format="YYYY-MM-DDTHH:mm:ss"
                                                   format="YYYY/MM/DD, HH:mm:ss"></moment-js>
                                    </td>
                                    <td>
                                        <label>
											[[schedule.type_translated]]
											<template is="dom-if" if="{{isScheduleRecurring(schedule)}}">
												<br />
												[[schedule.type_meta_text]]
											</template>
										</label>
                                    </td>
                                    <!--<td></td>-->
                                    <!--<td></td>-->
                                    <td hidden="[[storage]]" class="layout center">
                                        <span class="label label-info">[[schedule.id]]</span>
                                    </td>
									<!-- #1075 #FIXME: Mivel nem működik ki lett véve
									<td class="layout center">
										<paper-icon-button icon="fmeter-icons:settings"></paper-icon-button>
									</td>
									-->
                                    <td hidden="[[storage]]" class="layout center">
                                        <paper-icon-button icon="fmeter-icons:delete"
                                                           class="btn-danger"
                                                           on-tap="onOpenScheduleDelete"
                                        ></paper-icon-button>
                                        <paper-dialog id="deleteScheduleConfirmModal" modal>
                                            <h2>Mérési ütemezés törlésének megerősítése</h2>
                                            <div>
                                                <p>Biztosan törölni szeretné a mérési ütemezést, azonosító ([[schedule.id]])?</p>
                                            </div>

                                            <div class="buttons">
                                                <paper-button raised dialog-dismiss autofocus>Nem</paper-button>
                                                <paper-button raised dialog-confirm on-tap="onConfirmScheduleDelete">Igen</paper-button>
                                            </div>
                                        </paper-dialog>


                                        <iron-ajax
                                                id="deleteScheduleAjax"
                                                method="DELETE"
                                                url="[[measureScheduleDeleteEndpoint]][[schedule.id]]"
                                                loading="{{scheduleDeleteLoading}}">
                                        </iron-ajax>
                                    </td>
                                </tr>
                            </template>
                        </table>
                        <!--</iron-list>-->
                        <iron-ajax
                                id="scheduleIndexAjax"
                                url="[[measureScheduleIndexEndpoint]][[measure.id]]/"
                                last-response="{{schedules}}"
                                params="[[scheduleIndexParams]]"
                                auto="[[opened]]">
                        </iron-ajax>
                    </div>

                </iron-pages>

            </div>
        </iron-collapse>
    `;
    }

    isScheduleRecurring(schedule) {
        return schedule.type == "interval" || schedule.type == "infinite";
    }

    isSchedulePeriodic(schedule) {
        return schedule.type == "interval";
    }

    isScheduleInfinite(schedule) {
        return schedule.type == "infinite";
    }

    static get is() {
        return 'fmeter-measure-item-view';
    }

    static get properties() {
        return {
            storage: {
                type: Boolean,
                value: () => window.storage
            },
            measureConfigurationEndpoint: {
                type: String,
                notify: true
            },
            measureRunImmediatelyEndpoint: {
                type: String,
                notify: true
            },
            measureDeleteEndpoint: {
                type: String,
                notify: true
            },
            measureRunIndexEndpoint: {
                type: String,
                notify: true
            },
            measureRunDetailEndpoint: {
                type: String,
                notify: true
            },
            measurementEditorEndpoint: {
                type: String,
                notify: true
            },

            measureRunDeleteEndpoint: {
                type: String,
                notify: true
            },

            measureScheduleDeleteEndpoint: {
                type: String,
                notify: true
            },

            selectedTab: {
                type: Number,
                notify: true,
                value: () => 0
            },
            measure: {
                type: Object,
                notify: true,
            },
            schedulePage: {
                type: Number,
                notify: true,
                value: () => 1
            },
            schedulePerPage: {
                type: Number,
                notify: true,
                value: () => 15
            },
            scheduleIndexParams: {
                type: Object,
                notify: true,
            },
            currentIcon: {
                type: String,
                notify: true,
                value: () => 'fmeter-icons:add-circle'
            },
            opened: {
                type: Boolean,
                notify: true,
                reflectToAttribute: true,
                value: () => false
            },
            checked: {
                type: Boolean,
                notify: true,
                value: () => false
            },
            disabled: {
                type: Boolean,
                notify: true,
                value: () => false
            },

            selectedMeasures: {
                type: Array,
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

            deleteStatus: {
                type: Object,
                notify: true,
                value: () => null
            },
        };
    }


    static get observers() {
        return [
            'observeSchedulePageChange(schedulePage)',
            'observeOpened(opened)',
            'observeChecked(selectedMeasures)',
        ];
    }

    connectedCallback(event) {
        super.connectedCallback();
        let self = this;
        socket.on('measure_delete_state', function (data) {
            if (data.measure_id === self.get('measure.id')) {
                console.debug('on measure-delete-state', data);


                if (data.uncompleted === false) {
                    self.updateStyles({
                        'display': 'none',
                    });
                    self.set('deleteStatus', null);
                } else if (data.uncompleted === true) {
                    self.set('disabled', true);
                    self.updateStyles({
                        'background-color': '#f5f5f5',
                        'border-color': 'red',
                    });
                    self.set('deleteStatus', data);
                }
            }
        });
        //this.$.item.addEventListener('focused-changed', e => { this.onToggle(e) });
    }


    onToggle(event) {
        this.$.contentCollapse.toggle();
    }

    observeChecked(selectedMeasures) {

        let contains = this.get('selectedMeasures') && Array.isArray(this.get('selectedMeasures')) && this.get('selectedMeasures').indexOf(this.get('measure.id')) !== -1;
        this.set('checked', contains);
        console.debug(this.id, contains ? 'select measure' : 'unselect measure', this.get('measure.name'));
    }

    onSelectChange(event) {
        let index = this.get('selectedMeasures').indexOf(this.get('measure.id'));
        let checked = index === -1;
        if (checked) {
            this.push('selectedMeasures', this.get('measure.id'));
        } else {
            this.splice('selectedMeasures', index, 1);
        }

        this.set('checked', checked);

        console.debug('selected measures changed:', this.get('selectedMeasures'));
    }

    observeOpened(opened) {
        this.set('currentIcon', opened ? 'fmeter-icons:add-circle-outline' : 'fmeter-icons:add-circle');
    }

    observeSchedulePageChange(schedulePage) {
        this.set('scheduleIndexParams', {
            page: schedulePage,
            per_page: this.get('schedulePerPage')
        });
    }

    onRun(event) {
        let request = this.$.measureRunImmediatelyAjax.generateRequest();
        request.completes.then(function (req) {
                // succesful request, argument is iron-request element
                let response = req.response;
                console.debug('measure started', response);
            }, function (rejected) {
                // failed request, argument is an object
                let req = rejected.request;
                let error = rejected.error;
                console.warn('measure start failed', error);
            }
        );
    }

    onSchedule(event) {

    }

    onOpenScheduleDelete(event) {
        event.model.root.$.deleteScheduleConfirmModal.open();
    }

    onConfirmScheduleDelete(event) {
        let request = event.model.root.$.deleteScheduleAjax.generateRequest();
        let self = this;
        let container = event.model.root.$.container;
        container.setAttribute('style', 'background-color: #f5f5f5; border: red solid 1px;');
        request.completes.then(function (req) {
                // succesful request, argument is iron-request element
                let response = req.response;
                console.debug('schedule deleted', response);


                container.setAttribute('style', 'background-color: transparent; border: none;');


                self.$.scheduleIndexAjax.generateRequest();

            }, function (rejected) {
                // failed request, argument is an object
                let req = rejected.request;
                let error = rejected.error;
                console.warn('schedule delete failed', error);
            }
        );
    }

    onConfirmDelete(event) {
        this.$.deleteConfirmModal.open();
    }

    onDelete(event) {
        let request = this.$.measureDeleteAjax.generateRequest();
        let self = this;
        request.completes.then(function (req) {
                // succesful request, argument is iron-request element
                let response = req.response;
                successNotification(response.message);
                console.debug('measure deleted', response);
                // self.updateStyles({
                //     'background-color': 'grey',
                // });
                // self.dispatchEvent(new CustomEvent('measure-refresh', {composed: true, bubbles: true}));
            }, function (rejected) {
                // failed request, argument is an object
                let req = rejected.request;
                let error = rejected.error;
                console.warn('measure delete failed', error);
            }
        );
    }

    updateResult() {
        if (this.opened) {
            console.log('update results');
            this.$.resultList.$.runIndexAjax.generateRequest();
        }
    }

}

customElements.define('fmeter-measure-item-view', FmeterMeasureItemView);
