/*
@license
Copyright (c) 2016 The Polymer Project Authors. All rights reserved.
This code may only be used under the BSD style license found at http://polymer.github.io/LICENSE.txt
The complete set of authors may be found at http://polymer.github.io/AUTHORS.txt
The complete set of contributors may be found at http://polymer.github.io/CONTRIBUTORS.txt
Code distributed by Google as part of the polymer project is also
subject to an additional IP rights grant found at http://polymer.github.io/PATENTS.txt
*/

import { PolymerElement, html } from '@polymer/polymer';
import { setPassiveTouchGestures } from '@polymer/polymer/lib/utils/settings.js';
import '@polymer/iron-ajax/iron-ajax.js';
import '@polymer/iron-list/iron-list.js';
import '@polymer/paper-checkbox/paper-checkbox.js';
import '@polymer/paper-input/paper-input.js';
import '@polymer/paper-progress/paper-progress.js';
import '@polymer/paper-spinner/paper-spinner.js';
import '@polymer/iron-icon/iron-icon.js';
import '@polymer/app-storage/app-localstorage/app-localstorage-document.js';

import './fmeter-measure-item-view.js';
import './fmeter-pagination.js';
import './fmeter-marker-view.js';
import './components/fmeter-queue-widget.js';
import './components/fmeter-datetime-picker.js';

import './common/icons.js';
import { sharedStyles } from "./common/shared-styles";



class FmeterMeasureIndexView extends PolymerElement {
  constructor(){
    super();

    /* Gesture events like tap and track generated from touch will not be
       preventable, allowing for better scrolling performance. */
    setPassiveTouchGestures(true);
  }

  static get template() {
    return html`
         ${sharedStyles}
         <style>
            :host {
                display: block;
                @apply --layout-horizontal;
            }

            .list-header {
                @apply --layout-horizontal;
                @apply --layout-center;
                margin-top: 16px;
                margin-bottom: 16px;
            }

            paper-checkbox#selectAllCheckbox {
                margin-left: 16px;
            }

            :host div.col-sm-5 {
                margin: 10px;
            }

            div[hidden] {
                display: none;
            }

            div.header-control {
                display: block;
                @apply --layout-horizontal;
            }

            div.header-control paper-checkbox {
                margin: 8px;
            }

            paper-progress {
                width: 100%;
            }

            .content {
                /*margin: 16px;*/
                width: 600px;
            }
           
            .flex-horizontal {
                display: inline-flex;
                flex-grow: 1;
            }
            
            .flex-10 {
                flex-grow: 10;
            }
            
            
            .flex-6 {
                flex-grow: 6;
            }
            
            .log-area {
                height: 250px;
                color: white;
                font-size: 10px;
                border-radius: 7px;
                padding: 10px;
                background-color: black;            
            }
            
            .filter-box {
                padding: 15px;
                overflow: visible;
            }
        </style>
        
        
        <app-localstorage-document key="[[equipment.slug]]-checkbox_states" data="{{selectedMeasures}}">
        </app-localstorage-document>

        <iron-ajax
                url="[[equipmentDetailEndpoint]]"
                last-response="{{equipment}}"
                auto>
        </iron-ajax>
        <iron-ajax
                id="measurementIndexAjax"
                url="[[measurementIndexEndpoint]]"
                params="[[measureIndexParams]]"
                last-response="{{measures}}"
                loading="{{loading}}"
                auto>
        </iron-ajax>
        <iron-ajax
                id="batchExportAjax"
                url="[[batchExportEndpoint]]"
                method="POST"
                content-type="application/json"
                handle-as="blob"
                body="[[exportModel]]">
        </iron-ajax>
        
        <div class="flex-horizontal">
             

            <div class="flex-10">
                <!--<slot name="content"></slot>-->
                <div class="slim-card">
                    <div class="card-header">[[_('running measure')]]</div>
                    <div>
                        <canvas id="chart"
                                width="500"
                                height="300">
                        </canvas>
                    </div>
                </div>
                <fmeter-queue-widget
                    queue-id="[[equipment.que_id]]">
                </fmeter-queue-widget>
                
            </div>
            
            <div class="flex-6">
                <div hidden="[[!measures.length]]" class="layout vertical">
                    <div class="layout vertical">
                        <div class="layout vertical slim-card filter-box">
                            <div class="header-control">
                                <div class="flex" style="position: relative;">

                                    <fmeter-datetime-picker
                                        label="[[_('From')]]"
                                        date="{{beginTimestamp}}">
                                    </fmeter-datetime-picker>

                                    <fmeter-datetime-picker
                                        label="[[_('To')]]"
                                        date="{{endTimestamp}}">
                                    </fmeter-datetime-picker>

                                </div>
                                <div>
                                    <div class="layout horizontal">
                                        <paper-button on-tap="onFilter">[[_('filter')]]</paper-button>
                                        <paper-button on-tap="onExport">[[_('export')]]</paper-button>
                                    </div>
                                    <div class="layout vertical">
                                        <paper-checkbox checked="{{generateImages}}">[[_('generate pictures')]]</paper-checkbox>
                                        <paper-checkbox checked="{{concatMeasures}}">[[_('concat')]]</paper-checkbox>
                                        <paper-checkbox checked="{{filterToFilename}}">[[_('include interval in filename')]]</paper-checkbox>
                                    </div>
                                </div>
                            </div>
                            
                            <!---
                            <div hidden="[[!exporting]]">
                                <label>[[exportStateText]]</label>
                                <paper-progress
                                        value$="[[finishedExportCount]]"
                                        min="0"
                                        step="1"
                                        max$="[[numberOfExports]]">
                                </paper-progress>
                            </div>
                            -->
                            <textarea id="export_log" hidden="[[!exporting]]" class="log-area">
                            [[exportStateText]]
                            </textarea>
                            
                        </div>
                    </div>
                    
                    <div class="layout horizontal center pd-10" hidden="[[loading]]">
                        <paper-input class="flex" value="{{measureSearchText}}">
                            <iron-icon icon="fmeter-icons:search" slot="prefix"></iron-icon>
                        </paper-input>
                        
                        <select class="sgx-select" on-change="perPageChange">
                            <template is="dom-repeat" items="[[measurePerPageOptions]]" as="perPageOption">
                                <option value="{{perPageOption}}">{{perPageOption}}</option>
                            </template>
                        </select>
                    </div>
                    
                    <div class="layout horizontal center" hidden="[[loading]]">
                        <div>
                            <paper-checkbox id="selectAllCheckbox" checked="{{selectAllMeasure}}">Összes kijelölése
                            </paper-checkbox>
                            <span class="badge sgx-bg selectedMeasureCountDisplay">
                                {{selectedMeasures.length}} / {{measures.length}} / [[totalCount]]
                            </span>
                        </div>
                        <div class="flex"></div>
                        <fmeter-pagination
                                id="measurePaginator"
                                total="[[totalCount]]"
                                page="{{page}}"
                                limit="{{measurePerPage}}"
                                size="0"
                                class="layout self-end">
                        </fmeter-pagination>
                    </div>

                    <div class="layout-load" hidden="[[!loading]]">
                        <paper-spinner active="[[loading]]" hidden="[[!loading]]"></paper-spinner>
                        <label hidden="[[!loading]]">Mérések betöltése ...</label>
                    </div>

                    <div hidden="[[loading]]">
                        <!--<iron-list items="[[measures]]" as="measure">-->
                        <!--<template>-->
                        <template is="dom-repeat" items="[[measures.items]]" as="measure">
                            <fmeter-measure-item-view
                                    id="measure-{{ measure.id }}" class="card" data-measure-id="{{ measure.id }}"
                                    class="card"
                                    style="padding-top: 0; padding-bottom: 0;"
                                    measure-run-delete-endpoint="[[measureRunDeleteEndpoint]]"
                                    begin-timestamp="[[beginTimestamp]]"
                                    end-timestamp="[[endTimestamp]]"
                                    selected-measures="{{selectedMeasures}}"
                                    measure-schedule-delete-endpoint="[[measureScheduleDeleteEndpoint]]"
                                    measure-schedule-index-endpoint="[[measureScheduleIndexEndpoint]]"
                                    measurement-editor-endpoint="[[measurementEditorEndpoint]]"
                                    measure-run-detail-endpoint="[[measureRunDetailEndpoint]]"
                                    measure-run-index-endpoint="[[measureRunIndexEndpoint]]"
                                    measure-run-immediately-endpoint="[[measureRunImmediatelyEndpoint]]"
                                    measure-configuration-endpoint="[[measureConfigurationEndpoint]]"
                                    measure-delete-endpoint="[[measureDeleteEndpoint]]"
                                    measure="[[measure]]">
                            </fmeter-measure-item-view>

                        </template>


                        <!--</template>-->
                        <!--</iron-list>-->
                    </div>
                </div>
            </div>
        </div>
    `;
  }
  static get properties() {
                return {
                    _: {
                        value: () => window._
                    },
                    storage: {
                        type: Boolean,
                        value: () => window.storage
                    },
                    measurementIndexEndpoint: {
                        type: String,
                        notify: true
                    },
                    equipmentDetailEndpoint: {
                        type: String,
                        notify: true
                    },
                    batchExportEndpoint: {
                        type: String,
                        notify: true
                    },
                    fakeMeasureConfigurationEndpoint: {
                        type: String,
                        notify: true
                    },
                    measureConfigurationEndpoint: {
                        type: String,
                        notify: true
                    },

                    fakeMeasureRunImmediatelyEndpoint: {
                        type: String,
                        notify: true
                    },
                    measureRunImmediatelyEndpoint: {
                        type: String,
                        notify: true
                    },

                    fakeMeasureDeleteEndpoint: {
                        type: String,
                        notify: true
                    },
                    measureDeleteEndpoint: {
                        type: String,
                        notify: true
                    },

                    fakeMeasureResultIndexEndpoint: {
                        type: String,
                        notify: true
                    },
                    measureRunIndexEndpoint: {
                        type: String,
                        notify: true
                    },

                    fakeMeasureRunDetailEndpoint: {
                        type: String,
                        notify: true
                    },

                    measureRunDetailEndpoint: {
                        type: String,
                        notify: true
                    },

                    fakeMeasurementEditorEndpoint: {
                        type: String,
                        notify: true
                    },


                    measurementEditorEndpoint: {
                        type: String,
                        notify: true
                    },

                    fakeMeasureRunDeleteEndpoint: {
                        type: String,
                        notify: true
                    },


                    measureRunDeleteEndpoint: {
                        type: String,
                        notify: true
                    },
                    fakeMeasureScheduleIndexEndpoint: {
                        type: String,
                        notify: true
                    },


                    measureScheduleIndexEndpoint: {
                        type: String,
                        notify: true
                    },


                    fakeMeasureScheduleDeleteEndpoint: {
                        type: String,
                        notify: true
                    },


                    measureScheduleDeleteEndpoint: {
                        type: String,
                        notify: true
                    },

                    totalCount: {
                        type: Number,
                        notify: true
                    },
                    page: {
                        type: Number,
                        notify: true,
                        value: () => 1,
                    },
                    finishedExportCount: {
                        type: Number,
                        notify: true,
                        value: () => 0,
                    },
                    numberOfExports: {
                        type: Number,
                        notify: true,
                        value: () => 1,
                    },
                    measurePerPage: {
                        type: Number,
                        notify: true,
                        /* FIXME: Erre kell hogy legyen jobb megoldás */
						value: () => FmeterMeasureIndexView.properties.measurePerPageOptions.value[0]
                    },
					measurePerPageOptions: {
						type: Array,
						notify: true,
						value: [10, 20, 50, 100]
					},

                    measureIndexParams: {
                        type: Object,
                        notify: true
                    },

                    selectedMeasures: {
                        type: Array,
                        notify: true,
                        value: () => []
                    },

                    selectAllMeasure: {
                        type: Boolean,
                        notify: true,
                        value: false
                    },
                    generateImages: {
                        type: Boolean,
                        notify: true,
                        value: false
                    },
                    concatMeasures: {
                        type: Boolean,
                        notify: true,
                        value: false
                    },
                    filterToFilename: {
                        type: Boolean,
                        notify: true,
                        value: true
                    },

                    exporting: {
                        type: Boolean,
                        notify: true,
                        value: false
                    },

                    beginTimestamp: {
                        type: String,
                        notify: true,
                        value: () => moment().format('YYYY-MM-DD 00:00:00'),
                    },

                    endTimestamp: {
                        type: String,
                        notify: true,
                        value: () => moment().add("days", 1).format('YYYY-MM-DD 00:00:00'),
                    },

					measureSearchText: {
						type: String,
						notify: true,
						value: () => ""
					},

                    handlerName: {
                        type: String,
                        notify: true
                    },

                    exportStateText: {
                        type: String,
                        value: () => ""
                    }
                };
            }

            static get observers() {
                return [
                    'observeFakeMeasureConfigurationEndpoint(fakeMeasureConfigurationEndpoint)',
                    'observeFakeMeasureRunImmediatelyEndpoint(fakeMeasureRunImmediatelyEndpoint)',
                    'observeFakeMeasureDeleteEndpoint(fakeMeasureDeleteEndpoint)',
                    'observeFakeMeasureResultIndexEndpoint(fakeMeasureResultIndexEndpoint)',
                    'observeFakeMeasureRunDetailEndpoint(fakeMeasureRunDetailEndpoint)',
                    'observeFakeMeasurementEditorEndpoint(fakeMeasurementEditorEndpoint)',
                    'observeFakeMeasureScheduleIndexEndpoint(fakeMeasureScheduleIndexEndpoint)',
                    'observeFakeMeasureScheduleDeleteEndpoint(fakeMeasureScheduleDeleteEndpoint)',
                    'observeFakeMeasureRunDeleteEndpoint(fakeMeasureRunDeleteEndpoint)',
                    'observePageChange(page)',
                    'observeSelectAllMeasure(selectAllMeasure)',
					'observeMeasurePerPage(measurePerPage)',
					'observeMeasureSearchText(measureSearchText)',
                    'observeLoading(loading)',
                    'observeEquipment(equipment)'
                ];
            }

            observeEquipment(equipment) {
                /* Attaching realtime chart handler */

                /* TODO: avoid using eval for Class lookup ( from  string ) */
                this.MeasureHandler = getClass(this.get('handlerName'));

                this.measureHandler = new this.MeasureHandler(this.get('equipment.slug'),
                                                              this.shadowRoot.getElementById('chart'),
                                                              null,
                                                              null,
                                                              window.socketIO);

                this.measureHandler.init();
            }

            connectedCallback() {
                super.connectedCallback();
                this.addEventListener('measure-refresh', this.onMeasureRefresh, {passive: true});




                let self = this;
                window.socketIO.on('export_state', (payload) => {
                    console.debug('on export-state', payload);

                    if (payload.finished) {
                        this.set('finishedExportCount', self.get('finishedExportCount') + 1);
                    }

                    if (payload.text_log) {

                        let textarea = this.shadowRoot.getElementById('export_log');
                        textarea.scrollTop = textarea.scrollHeight;

                        if (payload.timestamp) {
                            this.set('exportStateText',
                                this.get('exportStateText') + `${payload.timestamp}: ${payload.text_log}\n`
                            )
                        } else {
                            this.set('exportStateText',
                                this.get('exportStateText') + `\n\t${payload.text_log}\n\n`
                            )
                        }


                    }

                    if (payload.num_of_runs !== undefined) {
                        this.set('finishedExportCount', 0);
                        this.set('numberOfExports', payload.num_of_runs);
                    }
                });
            }

            observeFakeMeasureConfigurationEndpoint(fakeMeasureConfigurationEndpoint) {
                let measureConfigurationEndpoint = fakeMeasureConfigurationEndpoint.replace('0/', '');
                this.set('measureConfigurationEndpoint', measureConfigurationEndpoint);
                console.log('fake urp processed:', fakeMeasureConfigurationEndpoint, '->', measureConfigurationEndpoint);
            }

            observeFakeMeasureRunImmediatelyEndpoint(fakeMeasureRunImmediatelyEndpoint) {
                let measureRunImmediatelyEndpoint = fakeMeasureRunImmediatelyEndpoint.replace('0/', '');
                this.set('measureRunImmediatelyEndpoint', measureRunImmediatelyEndpoint);
                console.log('fake urp processed:', fakeMeasureRunImmediatelyEndpoint, '->', measureRunImmediatelyEndpoint);
            }

            observeFakeMeasureDeleteEndpoint(fakeMeasureDeleteEndpoint) {
                let measureDeleteEndpoint = fakeMeasureDeleteEndpoint.replace('0', '');
                this.set('measureDeleteEndpoint', measureDeleteEndpoint);
                console.log('fake urp processed:', fakeMeasureDeleteEndpoint, '->', measureDeleteEndpoint);
            }

            observeFakeMeasureResultIndexEndpoint(fakeMeasureResultIndexEndpoint) {
                let measureResultIndexEndpoint = fakeMeasureResultIndexEndpoint.replace('0/', '');
                this.set('measureRunIndexEndpoint', measureResultIndexEndpoint);
                console.log('fake urp processed:', fakeMeasureResultIndexEndpoint, '->', measureResultIndexEndpoint);
            }

            observeFakeMeasureRunDetailEndpoint(fakeMeasureRunDetailEndpoint) {
                let measureRunDetailEndpoint = fakeMeasureRunDetailEndpoint.replace('0', '');
                this.set('measureRunDetailEndpoint', measureRunDetailEndpoint);
                console.log('fake urp processed:', fakeMeasureRunDetailEndpoint, '->', measureRunDetailEndpoint);
            }


            observeFakeMeasurementEditorEndpoint(fakeMeasurementEditorEndpoint) {
                let measurementEditorEndpoint = fakeMeasurementEditorEndpoint.replace('0', '');
                this.set('measurementEditorEndpoint', measurementEditorEndpoint);
                console.log('fake urp processed:', fakeMeasurementEditorEndpoint, '->', measurementEditorEndpoint);
            }


            observeFakeMeasureScheduleIndexEndpoint(fakeMeasureScheduleIndexEndpoint) {
                let measureScheduleIndexEndpoint = fakeMeasureScheduleIndexEndpoint.replace('0/', '');
                this.set('measureScheduleIndexEndpoint', measureScheduleIndexEndpoint);
                console.log('fake urp processed:', fakeMeasureScheduleIndexEndpoint, '->', measureScheduleIndexEndpoint);
            }

            observeFakeMeasureRunDeleteEndpoint(fakeMeasureRunDeleteEndpoint) {
                let measureRunDeleteEndpoint = fakeMeasureRunDeleteEndpoint.replace('0', '');
                this.set('measureRunDeleteEndpoint', measureRunDeleteEndpoint);
                console.log('fake urp processed:', fakeMeasureRunDeleteEndpoint, '->', measureRunDeleteEndpoint);
            }
            observeFakeMeasureScheduleDeleteEndpoint(fakeMeasureScheduleDeleteEndpoint) {
                let measureScheduleDeleteEndpoint = fakeMeasureScheduleDeleteEndpoint.replace('0', '');
                this.set('measureScheduleDeleteEndpoint', measureScheduleDeleteEndpoint);
                console.log('fake urp processed:', fakeMeasureScheduleDeleteEndpoint, '->', measureScheduleDeleteEndpoint);
            }


            onMeasureRefresh(event) {
                this.$.measurementIndexAjax.generateRequest();
            }

            observePageChange(page) {
                this.set('measureIndexParams', {
                    page: page,
                    per_page: this.get('measurePerPage'),
					search_text: this.get("measureSearchText")
                });
                this.setAllMeasuresSelectedStatus(false);
            }

            setAllMeasuresSelectedStatus(selected) {
                let selectedMeasures = [];
                if (selected) this.get('measures').forEach(item => selectedMeasures.push(item.id), this);
                this.set('selectedMeasures', selectedMeasures);
                this.set("selectAllMeasure", selected)
                console.debug('selected measures changed:', this.get('selectedMeasures'));
            }

            observeSelectAllMeasure(selectAllMeasure) {
                this.setAllMeasuresSelectedStatus(selectAllMeasure);
            }

			observeMeasurePerPage(measurePerPage) {
				this.set("measureIndexParams.per_page", measurePerPage);
			}

			observeMeasureSearchText(measureSearchText) {
				this.set("measureIndexParams.search_text", measureSearchText);
				this.setAllMeasuresSelectedStatus(false);
			}

            onFilter(event) {
                this.set('measureIndexParams.from_str', this.get('beginTimestamp'));
                this.set('measureIndexParams.to_str', this.get('endTimestamp'));
                this.setAllMeasuresSelectedStatus(false);
            }

            onExport(event) {
                if (this.get('selectedMeasures').length === 0) {
                    alert("Kérlek válassz ki legalább egy mérést az exportáláshoz!");
                    return;
                }

                this.set('exporting', true);

                let self = this;

                let model = {
                    from_str: this.get('beginTimestamp'),
                    to_str: this.get('endTimestamp'),
                    generate_images: this.get('generateImages'),
                    concat_measures: this.get('concatMeasures'),
                    filter_to_filename: this.get('filterToFilename'),
                    checkbox_states: this.get('selectedMeasures'),
                };

                this.set('exportModel', model);

                let request = this.$.batchExportAjax.generateRequest();

                request.completes.then(function (req) {
                        // succesful request, argument is iron-request element
                        let response = req.response;
                        console.debug(FmeterMeasureIndexView.is, 'started export', response);



                        let aTag = document.createElement('a');
                        let url = window.URL.createObjectURL(response);
                        alert(url);

                        aTag.href = url;
                        aTag.download = request.xhr.getResponseHeader('content-disposition').split(';')[1].split('=')[1];
                        aTag.click();

                        window.URL.revokeObjectURL(url);
                    }, function (rejected) {
                        // failed request, argument is an object
                        let req = rejected.request;
                        let error = rejected.error;
                        console.warn(FmeterMeasureIndexView.is, 'export start failed', error);
                    }
                );
            }

            observeLoading(loading) {
                if (!loading) {
                    this.setAllMeasuresSelectedStatus(true);
                    this.setAllMeasuresSelectedStatus(false);
                }
            }

            updateResults() {
                this.shadowRoot.querySelectorAll('fmeter-measure-item-view').forEach((element) => {
                    element.updateResult();
                });
            }

			perPageChange(e) {
				this.set("measurePerPage", e.path[0].value);
				this.setAllMeasuresSelectedStatus(false);
			}
}

customElements.define('fmeter-measure-index-view', FmeterMeasureIndexView);
