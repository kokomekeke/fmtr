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
import '@polymer/paper-input/paper-input.js';
import '@polymer/paper-checkbox/paper-checkbox.js';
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


class FmeterMeasureDetailView extends PolymerElement {

    static get template() {
        return html`
         ${sharedStyles}
         <style>
         :host {
                display: block;
                @apply --layout-vertical;

                padding: 19px;
                margin-bottom: 20px;
                border-radius: 4px;

            }

            #head {

            }

            paper-item {
                height: 20px;
                border-bottom: 1px solid #e3e3e3;
                --paper-item: {
                    cursor: pointer;
                }
            }

            paper-item:hover {
                background-color: rgba(119, 119, 119, 0.1);
            }

            .sidebar {
                width: 250px;
                padding: 5px;
            }

            .segments-list {
                height: 450px
            }
        </style>
        <iron-ajax
                id="resultsAjax"
                url="/api/data/results/[[selectedSegment.result_id]]"
                loading="{{resultsLoading}}"
                last-response="{{measureResults}}"
                auto="[[selectedSegment]]">
        </iron-ajax>

        <iron-ajax
                id="segmentsAjax"
                url="/api/data/segments/run/[[runId]]/"
                loading="{{resultsLoading}}"
                params="[[segmentsAjaxParams]]"
                last-response="{{segments}}"
                auto="[[runId]]">
        </iron-ajax>



        <!--<div class="">-->
        <div class="layout horizontal">
            <!--<div class="col-sm-9">-->
            <!--<div class="panel panel-default">-->

            <!--</div>-->
            <!--</div>-->


            <div class$="[[viewLayout]] flex">

                    <div class="layout horizontal center" id="head">
                            <div>
                                <slot name="header"></slot>
                            </div>
                            <div class="flex"></div>

                            <!--<paper-button class="small">Letöltés képként</paper-button>-->

                            <div>
                                <slot name="back"></slot>
                            </div>

                            <div hidden="[[!resultsLoading]]">
                                <div class="layout-load">
                                    <paper-spinner active="[[resultsLoading]]" hidden="[[!resultsLoading]]"></paper-spinner>
                                    <label hidden="[[!resultsLoading]]">Eredmények betöltése ...</label>
                                </div>
                            </div>

                            <!--<paper-icon-button icon="[[viewIcon]]" on-tap="changeView"></paper-icon-button>-->
                    </div>

                    <slot id="graphContent" name="content"></slot>

                <div class="layout horizontal">
                    <div class="slim-card flex">
                        <div class="card-header">Eredmények</div>
                        <div hidden="[[!measureResults.additional_calculation]]" class="flex">
                            <table class="table table-striped table-hover">
                                <template is="dom-repeat" items="[[measureResults.additional_calculation]]">
                                    <tr>
                                        <th>[[item.label]]</th>
                                        <td>[[item.value]]</td>
                                    </tr>
                                </template>
                            </table>
                        </div>
                    </div>
                    
                    <div hidden=[[parametersHidden]] class="slim-card flex">
                        <div class="card-header">
                            Paraméterek
                        </div>
                        <div class="flex">
                            <table class="table table-striped table-hover">
                                <template is="dom-repeat" items="[[measureRunConfig]]" as="cfg">
                                    <template is="dom-if" if="{{isParameterPresent(cfg.value)}}">
                                        <tr>
                                            <template is="dom-if" if="{{!isParameterComplex(cfg.value)}}">
                                                <th>[[cfg.label]]:</th>
                                                <td>[[cfg.value]]</td>
                                            </template>
                                            <template is="dom-if" if="{{isParameterComplex(cfg.value)}}">
                                                <th>[[cfg.value.name]]:</th>
                                                <td>[[cfg.value.value]]</td>
                                            </template>
                                        </tr>
                                    </template>
                                </template>
                            </table>
                        </div>
                    </div>
                        <!--
                        <paper-tabs selected="{{selectedTab}}">
                                <paper-tab>Eredmények</paper-tab>
                                <paper-tab>Mérés beállítások</paper-tab>
                        </paper-tabs>
                        -->
                </div>
            </div>

            <!--<div class="self-start">-->
            <!--<div>-->
                <!--<form id="exportForm" method="post" class="panel panel-default"
                      action="{{ url_for('measurements.measurements.export', equipment_slug = measure.equipment.slug, run_id = measure_run.id, to_zip = 'ZIP') }}">-->
                    <!--<div class="panel-heading">-->
                        <!--<paper-input-->
                                <!--label="[[prefixLabel]]-ablak"-->
                                <!--name="value_window"-->
                                <!--value="{{valueWindow}}"-->
                                <!--type="number"-->
                                <!--auto-validate-->
                                <!--invalid="{{invalidValueWindow}}"-->
                                <!--required>-->
                            <!--<label slot="suffix">[[unit]]</label>-->
                        <!--</paper-input>-->

                        <!--<fmeter-datetime-picker-element-->
                                <!--label="Ettől"-->
                                <!--date="{{beginTimestamp}}">-->
                        <!--</fmeter-datetime-picker-element>-->

                        <!--<fmeter-datetime-picker-element-->
                                <!--label="Eddig"-->
                                <!--date="{{endTimestamp}}">-->
                        <!--</fmeter-datetime-picker-element>-->


                        <!--<div>-->
                            <!--<paper-checkbox>Zip</paper-checkbox>-->
                        <!--</div>-->

                        <!--<div>-->
                            <!--&lt;!&ndash;<paper-button id="buttonExport">Exportál</paper-button>&ndash;&gt;-->
                            <!--<paper-button id="buttonFilter">Szűrés</paper-button>-->
                        <!--</div>-->
                    <!--</div>-->

                <!--</form>-->





                <!--<div hidden="[[measureResults]]">-->
                <div class="card alert alert-warning" hidden="[[segments.items.length]]">
                    <i class="glyphicon glyphicon-warning-sign"></i> Még nincsen mérési eredmény.
                </div>

                <div hidden="[[!segments.items.length]]" class="sidebar">
                    <div class="slim-card">
                        <div class="card-header">
                            Mérések
                        </div>
                        <fmeter-pagination
                                id="measureResultPaginator"
                                total="[[segments.total_count]]"
                                page="{{page}}"
                                limit="[[perPage]]"
                                size="0"
                                class="layout self-end">
                        </fmeter-pagination>
                        <div class="scrollbox sgx-scrollbar segments-list">
                            <iron-list items="[[segments.items]]" as="segment" selected-item="{{selectedSegment}}"
                                    selection-enabled>
                                <template>
                                    <paper-item>
                                        <paper-item-body class="flex">
                                            <moment-js
                                                    title="[[segment.result_id]]"
                                                    date="[[segment.timestamp]]"
                                                    date-format="YYYY-MM-DDTHH:mm:ss.SSSSSS"
                                                    format="YYYY/MM/DD, HH:mm:ss.SS">
                                            </moment-js>
                                        </paper-item-body>
                                    </paper-item>
                                </template>
                            </iron-list>
                        </div>
                    </div>
                </div>
                <!--</div>-->
            </div>


        </div>
        <!--</div>-->
    `;
    }

    isParameterPresent(parameter) {
        return parameter !== null;
    }

    isParameterComplex(parameter) {
        return typeof parameter === "object";
    }

    static get properties() {
        return {
            equipmentSlug: {
                type: String,
            },
            parametersHidden: {
                type: Boolean,
                computed: '_computeParametersHidden(equipmentSlug)'
            },
            runId: {
                type: String,
                notify: true
            },
            measureRunConfig: {
                type: Array
            },
            segments: {
                type: Array,
                notify: true,
            },
            valueWindow: {
                type: Number,
                notify: true,
                reflectToAttribute: true,
                value: null
            },
            invalidValueWindow: {
                type: Boolean,
                notify: true,
                value: true
            },
            layout: {
                type: String,
                notify: true,
                reflectToAttribute: true,
                value: () => 'tiles'
            },
            viewLayout: {
                type: String,
                notify: true,
            },
            viewIcon: {
                type: String,
                notify: true,
            },
            unit: {
                type: String,
                notify: true,
            },
            prefixLabel: {
                type: String,
                notify: true,
            },

            measureResults: {
                type: Object,
                notify: true,
            },

            selectedSegment: {
                type: Object,
                notify: true,
            },
            resultsUrl: {
                type: String,
                notify: true
            },

            beginTimestamp: {
                type: String,
                notify: true,
            },

            beginTimestampIso: {
                type: String,
                notify: true,
            },
            endTimestamp: {
                type: String,
                notify: true,
            },
            endTimestampIso: {
                type: String,
                notify: true,
            },
            segmentsAjaxParams: {
                type: Object,
                notify: true
            },
            page: {
                type: Number,
                notify: true,
                value: () => 1
            },
            perPage: {
                type: Number,
                notify: true,
                value: () => 100
            },
            selectedTab: {
                type: Number,
                value: () => 0
            }
        };
    }

    static get observers() {
        return [
            '_computeViewIcon(layout)',
            '_computeViewLayout(layout)',
            'observeSelectedSegment(selectedSegment)',
            'observeMeasureResults(measureResults)',
            'observeSegments(segments)',
            'observeBeginTimestamp(beginTimestampIso)',
            'observeEndTimestamp(endTimestampIso)',
            'observePageChange(page)'
        ];
    }

    observePageChange(page) {
        this.set('segmentsAjaxParams', {
            page: this.get('page'),
            per_page: this.get('perPage')
        });
    }

    graphFilter() {
        return node => (node.localName === 'fmeter-chart-view' || node.localName === 'fmeter-map-visualization');
    }

    observeBeginTimestamp(beginTimestampIso) {
        this.set('beginTimestamp', moment(beginTimestampIso, "YYYY-MM-DDTHH:mm:SSSSSS").format('YYYY/MM/DD, HH:mm:ss.SS'));
    }

    observeEndTimestamp(endTimestampIso) {
        this.set('endTimestamp', moment(endTimestampIso, "YYYY-MM-DDTHH:mm:SSSSSS").format('YYYY/MM/DD, HH:mm:ss.SS'));
    }

    connectedCallback() {
        super.connectedCallback();
        /*let self = this;
        this._observer = new Polymer.FlattenedNodesObserver(this.$.graphContent, (info) => {
          this._processNewNodes(info.addedNodes.filter(self.graphFilter()));
          this._processRemovedNodes(info.removedNodes.filter(self.graphFilter()));
        });*/
    }

    disconnectedCallback() {
        super.disconnectedCallback();

        /*this._observer.disconnect();*/

    }

    _computeParametersHidden(equipmentSlug) {
        return equipmentSlug === 'urh_band_measure_hp';
    }

    changeView(event) {
        if (this.layout === 'tiles') {
            this.layout = 'index';
        } else {
            this.layout = 'tiles';
        }

    }

    applyHorizontalSpan(event) {
        this.$.horizontalSpanAjax.generateRequest();
    }

    _computeViewLayout(layout) {
        this.viewLayout = layout === 'index' ? 'layout horizontal wrap' : 'layout vertical';
        console.debug('view-layout changed', this.viewLayout);
    }

    _computeViewIcon(layout) {
        this.viewIcon = layout === 'index' ? 'fmeter-icons:view-module' : 'fmeter-icons:view-agenda';
        console.debug('view-icon changed', this.viewIcon);
    }

    observeSegments(segments) {
        if (segments && segments.items.length > 0) {
            this.set('selectedSegment', segments.items[0]);
        }
    }

    observeSelectedSegment(selectedSegment) {
        if (selectedSegment) {
            console.debug("update graph with selected segment");
        }
    }

    observeMeasureResults(measureResults) {

        if (measureResults) {

            if (this.get('equipmentSlug') === 'urh_band_measure_hp') {

                this.set(
                    'measureResults.additional_calculation',
                    measureResults.additional_calculation.filter(item => item.slug !== 'sweep_time')
                );

            }


            let graphs = this.$.graphContent.assignedNodes().filter(this.graphFilter());
            graphs.forEach((node, index, array) => {
                node.frame = measureResults;
            });


        }
    }

    /* _processNewNodes(nodes) {
         let self = this;
         nodes.forEach((node, index, array) => {
             console.debug('add ------------------');
             node.frame = self.measureResults;
         });
     }
     _processRemovedNodes(nodes) {
         nodes.forEach((currentValue, index, array) => {
             console.debug('remove ------------------');
             //node.frame = null;
         });
     } */
}

customElements.define('fmeter-measure-detail-view', FmeterMeasureDetailView);
