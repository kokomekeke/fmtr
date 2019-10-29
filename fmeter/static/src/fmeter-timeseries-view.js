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
import '@polymer/iron-ajax/iron-ajax.js';
import '@polymer/paper-checkbox/paper-checkbox.js';
import '@polymer/paper-input/paper-input.js';
import '@polymer/paper-button/paper-button.js';
import '@polymer/paper-progress/paper-progress.js';
import '@polymer/paper-spinner/paper-spinner.js';
import '@polymer/iron-icon/iron-icon.js';

import './fmeter-measure-item-view.js';
import './fmeter-pagination.js';
import './fmeter-marker-view.js';
import './components/fmeter-datetime-picker.js';
import './components/fmeter-datetime-range-slider.js';

import './common/icons.js';
import { sharedStyles } from "./common/shared-styles";
import { ChartContextMixin } from "./fmeter-chart-context-mixin";
import { ChartPropertyMixin } from "./fmeter-chart-property-mixin";
import { ChartResizeMixin } from "./fmeter-chart-resize-mixin";
import { mixinBehaviors } from "@polymer/polymer/lib/legacy/class";
import { IronResizableBehavior } from "@polymer/iron-resizable-behavior";
import { downloadCanvas } from "./common/utils";


class FmeterTimeseriesView extends ChartContextMixin(
    ChartPropertyMixin(
        ChartResizeMixin(
            mixinBehaviors([IronResizableBehavior], PolymerElement)
        )
    )
) {
  static get template() {
      return html`
         ${sharedStyles}
         <style>
            :host {
                display: inline-block;
                position: relative;
                width: 100%;
                @apply: --layout-vertical;
            }

            :host > div {
                height: 100%;
            }

            #canvas {
                width: 100%;
                height: 100%;
            }
         </style>
         <!--
         <iron-ajax
                id="timeseriesAjax"
                method="POST"
                handle-as="json"
                content-type="application/json"
                url="/api/timeseries/[[measureId]]/"
                loading="{{loading}}"
                body="[[timeseriesParams]]"
                last-response="{{data.datasets}}"
                auto="[[timeseriesParams]]">
        </iron-ajax>
        -->
        
        <!-- Kell ez ide? nem használjuk sehol -->
        <!--
        <iron-ajax
                id="inputAjax"
                method="GET"
                handle-as="json"
                content-type="application/json"
                url="/api/additional_calculations/"
                last-response="{{inputs}}"
                auto>
        </iron-ajax>
        -->
        <!--
        <fmeter-datetime-range-slider
            min="[[sliderRange.from]]"
            max="[[sliderRange.to]]"
            from="{{timeseriesParams.begin}}"
            to="{{timeseriesParams.end}}"
        ></fmeter-datetime-range-slider>
        -->
        <div class="layout horizontal">
            <div class="flex">
                <div class="slim-card">
                    <canvas id="canvas" hidden="[[loading]]"></canvas>
                </div>
            </div>

            <div>
                <div class="layout-load" hidden="[[!loading]]">
                    <paper-spinner active="[[loading]]" hidden="[[!loading]]"></paper-spinner>
                    <label hidden="[[!loading]]">Mérések betöltése ...</label>
                </div>
                <div class="card">
                    
                    
                    <!-- FIXME: Temp solution -->
                    <select hidden="[[!isDuodem]]"
                            id="typeSelect"
                            style="width:100%; font-size: 14px;"
                            value="{{measureDataToDraw::change}}">
                      <!--<option value="max_index">MAX index</option> -->
                      <option value="itu_calc_max">Modulációs teljesítmény [dBr]</option>
                      <option value="max_index">Csúcslöket maximum [kHz]</option>
                      <option value="max_pilot_index">PILOT löket maximum [kHz]</option>
                      <option value="max_rds_index">RDS löket maximum [kHz]</option>
                      <option value="esmb_median">RF median [dBuV]</option>
                      <option value="calc_over">Csúcslöket túllépési arány [Ratio]</option>
                    </select>
                    
                    <select hidden="[[!isEsmbUrh]]"
                            id="typeSelect"
                            style="width:100%; font-size: 14px;"
                            value="{{measureDataToDraw::change}}">
                      <option value="esmb_median"> RF median [dBuV]</option>
                      <option value="offset_freq_avg">Frekvencia eltérés átlag [Hz]</option>
                      <option value="bandw_avg">Sávszélesség átlag [Hz]</option>
                    </select>
                    
                    <select hidden="[[!isSatTandberg]]"
                            id="typeSelect"
                            style="width:100%; font-size: 14px;"
                            value="{{measureDataToDraw::change}}">
                      <option value="signal_level">Bemeneti jelszint [dBm]</option>
                      <option value="cn_ratio">Jel/Zaj viszony [dB]</option>
                      <option value="ebn_margin">Jel/Zaj viszony tartalék [dB]</option>
                      <option value="ber">BER</option>
                    </select>
                    
                    <select hidden="[[!isAgilent]]"
                            id="typeSelect"
                            style="width:100%; font-size: 14px;"
                            value="{{measureDataToDraw::change}}">
                      <option value="obw_val">Elfoglalt sávszélesség</option>
                      <option value="left_freq">OBW alsó határ</option>
                      <option value="right_freq">OBW felső határ</option>
                      <option value="ch_power">Csatorna teljesítmény</option>
                    </select>
                     <!-- FIXME: Temp solution -->
                
                    <fmeter-datetime-picker
                            label="Ettől"
                            date="{{timeseriesParams.begin}}">
                    </fmeter-datetime-picker>
                    <fmeter-datetime-picker
                            label="Eddig"
                            date="{{timeseriesParams.end}}">
                    </fmeter-datetime-picker>



                    <paper-button on-tap="onFilter">Szűrés</paper-button>
                    <paper-button on-tap="onSave">Mentés</paper-button>
                </div>
            </div>

        </div>
    `;
  }

  static get properties() {
                return {
                    // FIXME: Temp solution
                    isDuodem: {
                        type: Boolean,
                        computed: 'computeIsDuodem()'
                    },

                    // FIXME: Temp solution
                    isSatTandberg: {
                        type: Boolean,
                        computed: 'computeIsSatTandberg()'
                    },

                    // FIXME: Temp solution
                    isEsmbUrh: {
                        type: Boolean,
                        computed: 'computeIsEsmbUrh()'
                    },

                    // FIXME: Temp solution
                    isAgilent: {
                        type: Boolean,
                        computed: 'computeIsAgilent()'
                    },

                    equipmentSlug: {
                        type: String,
                        notify: true
                    },

                    measureId: {
                        type: String,
                        notify: true
                    },

                    measureName: {
                        type: String,
                        notify: true
                    },

                    timeseriesParams: {
                        type: Object,
                        notify: true,
                        value: () => {
                            return {
                                begin: null,
                                end: null
                            };
                        }
                    },

                    additionalCalculationLabels: {
                        type: Object,
                        notify: true
                    },

                    measureDataToDraw: {
                        type: String,
                        notify: true
                    },

                    measureUnitName: {
                        type: Object,
                        notify: true
                    },

                    sliderRange: {
                        type: Object,
                        value: () => {
                            return {
                                from: moment().format('YYYY-MM-DD 00:00:00'),
                                to: moment().add(1, "days").format('YYYY-MM-DD 00:00:00')
                            };
                        }
                    }
                };
            }

            static get observers() {
                return [
                    'observeData(data)',
                    'observeDatasets(data.datasets)',
                ];
            }

            ready() {
                super.ready();
                this._setType('line');
            }

            connectedCallback() {
                super.connectedCallback();

                this.set('timeseriesParams.begin', moment().format('YYYY-MM-DD 00:00:00'));
                this.set('timeseriesParams.end', moment().add(1, "days").format('YYYY-MM-DD 00:00:00'));

                this.set('timeseriesParams.keys', [this.get("measureDataToDraw")]);


                /* Configure Chart */
                this.set('options.tooltips.callbacks', {
                    title: function (tooltipItems, data) {
                        return `${tooltipItems[0].xLabel}`;
                    },
                    label: function (tooltipItem, data) {
                        return `${tooltipItem.yLabel.toFixed(2)}`;
                    }
                });


                /*
                this.set('options.scales', {
                    yAxes: [{
                        scaleLabel: {
                            display: true,
                            labelString: this.get("additionalCalculationLabels." + this.get("measureDataToDraw")) + " (" + this.get("measureUnitName") + ")", //TODO fixme, during data selection
                        },
                    }],
                    xAxes: [{
                        type: "time",
                        ticks: {
                            autoSkip: true,
                            maxTicksLimit: 20
                        },
                        time: {
                            displayFormats: {
                                second: "YYYY-MM-DD HH:mm:ss"
                            },
                            unit: "second"
                        }
                    }]
                });
                */
                this.onFilter();
            }

            observeData(data) {
                console.debug('observe data', data);

                this.set('options.scales.xAxes.0.ticks.min', this.timeseriesParams.begin);
                this.set('options.scales.xAxes.0.ticks.max', this.timeseriesParams.end);

                    this.set('data.labels', []);



            }

            // FIXME: Temp solution
            computeIsDuodem() {
                return this.get('equipmentSlug') === 'duodem';
            }

            // FIXME: Temp solution
            computeIsEsmbUrh() {
                return this.get('equipmentSlug') === 'esmb_urh';
            }

            // FIXME: Temp solution
            computeIsAgilent() {
                return this.get('equipmentSlug') === 'urh_band_measure_hp';
            }

            // FIXME: Temp solution
            computeIsSatTandberg() {
                return this.get('equipmentSlug') === 'sat_tandberg';
            }

            observeDatasets(datasets) {
                console.debug('observe data', this.data);
            }

            onFilter() {
                console.log("CURR ts unit:"+this.get("measureUnitName"))


                this.set('options.scales', {
                    yAxes: [{
                        scaleLabel: {
                            display: true,
                            labelString: this.get("additionalCalculationLabels." + this.get("measureDataToDraw")) + " [" + this.get("measureUnitName." + this.get("measureDataToDraw")) + "]",

                            //labelString: this.get("additionalCalculationLabels." + this.get("measureDataToDraw")) + " [" + this.get("measureUnitName") + "]",
                        },
                    }],
                    xAxes: [{
                        type: "time",
                        ticks: {
                            autoSkip: true,
                            maxTicksLimit: 20
                        },
                        time: {
                            displayFormats: {
                                second: "YYYY-MM-DD HH:mm:ss"
                            },
                            unit: "second"
                        }
                    }]
                });

                this.set('loading', true);

                let baseUrl = `/api/time_series/${this.get('measureId')}/${this.get("measureDataToDraw")}`;
                fetch(`${baseUrl}?begin=${this.get('timeseriesParams.begin')}&end=${this.get('timeseriesParams.end')}`)
                    .then(response => response.json())
                    .then(json => {
                            this.set('loading', false);
                            console.debug('filtered data', json);
                            this.set('data.datasets', [json]);

                            this.set('options.scales.xAxes.0.ticks.min', this.timeseriesParams.begin);
                            this.set('options.scales.xAxes.0.ticks.max', this.timeseriesParams.end);

                            this.set('sliderRange.from', this.get('timeseriesParams.begin'));
                            this.set('sliderRange.to', this.get('timeseriesParams.end'));

                            this.set('data.labels', []);

                    }).catch(error => console.log(error));
            }

            onSave() {
                let filename = this.get("measureName") + "-" + this.get("timeseriesParams.begin") + "-" + this.get("timeseriesParams.end") + ".png";
                downloadCanvas(this.$.canvas, false, filename);
                console.debug("Canvas saved as " + filename);
            }

}

customElements.define('fmeter-timeseries-view', FmeterTimeseriesView);
