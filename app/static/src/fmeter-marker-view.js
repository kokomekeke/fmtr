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
import '@polymer/paper-dialog/paper-dialog.js';
import '@polymer/paper-input/paper-input.js';
import '@polymer/iron-icon/iron-icon.js';
import '@polymer/iron-list/iron-list.js';
import '@polymer/paper-item/paper-item.js';
import '@polymer/paper-item/paper-item-body.js'
import '@polymer/paper-icon-button/paper-icon-button.js';

import '@polymer/paper-item/paper-item.js';
import '@polymer/paper-item/paper-icon-item.js'
import '@polymer/paper-item/paper-item-body.js';
import '@polymer/iron-icon/iron-icon.js';

import './common/icons.js';
import { sharedStyles } from "./common/shared-styles";
import { downloadCanvas } from "./common/utils";
import './components/fmeter-modal.js';

class FmeterMarkerView extends PolymerElement {

    static get template() {
        return html`
         ${sharedStyles}
         <style>
           :host {
                display: block;
                @apply --layout-vertical;
            }

            #boxMX {
                display: none;
                background: #333;
                border: 2px solid #ddd;
                float: left;
                position: absolute;
                top: 1%;
                left: 1%;
                z-index: 99999;
                box-shadow: 0px 0px 20px #999;
                -moz-box-shadow: 0px 0px 20px #999;
                -webkit-box-shadow: 0px 0px 20px #999;
                border-radius: 6px 6px 6px 6px;
                -moz-border-radius: 6px;
                -webkit-border-radius: 6px;
                font: 13px Arial, Helvetica, sans-serif;
                padding: 6px 6px 4px;
                width: 100px;
                color: white;
            }

            .float-right {
                float: right;
            }

            #markerDeleteModal {
                width: 850px;
            }

            .small-input {
                --paper-input-container-input: {
                    font-size: 14px;
                }
            }

            .table-marker {
                border: 0;
                border-collapse: collapse;
            }

            .table-marker > thead > tr > th,
            .table-marker > tbody > tr > th,
            .table-marker > tfoot > tr > th,
            .table-marker > thead > tr > td,
            .table-marker > tbody > tr > td,
            .table-marker > tfoot > tr > td {
                border: 1px solid #ddd;
            }

            .table-marker > thead > tr > th,
            .table-marker > thead > tr > td {
                color: #050457;
                border-bottom: 2px solid #050457;
            }
            
            .table-marker tr:first-child th {
                border-top: 0;
            }
            
            .table-marker tr:last-child td {
                border-bottom: 0;
            }
            
            .table-marker tr td:first-child,
            .table-marker tr th:first-child {
                border-left: 0;
            }
            
            .table-marker tr td:last-child,
            .table-marker tr th:last-child {
                border-right: 0;
            }

            .center-in-cell {
                text-align: center;
                vertical-align: middle;
            }
            
            .margin-top {
                margin-top: 20px;
            }
        </style>
        <iron-ajax
                id="markerAjax"
                method="POST"
                handle-as="json"
                content-type="application/json"
                url="/markers/[[measureResultId]]"
                body="[[points]]">
        </iron-ajax>


        <fmeter-modal id="markerAddConfirmModal">
            <h2 slot="title">Marker hozzáadása</h2>
            <span slot="content">
                <div>
                    <!--<p>Biztosan hozzá szeretné adni a markert?</p>-->
                    <div>
                        <paper-input id="markerText" label="Cimke" value="{{selectedMarker.text}}"
                                     type="text"></paper-input>
                        <paper-input label="[[titleX]]" value="{{selectedMarker.title}}" type="text"></paper-input>
                        <paper-input label="[[titleY]]" value="{{selectedMarker.label}}" type="text"></paper-input>
                    </div>
                </div>
    
                <div class="buttons">
                    <paper-button on-click="onDismissMarker">Elvetés</paper-button>
                    <paper-button class="bg-green" raised on-click="onAddMarker">Hozzáadás</paper-button>
                </div>
            </span>
            
        </fmeter-modal>

        <fmeter-modal id="markerDeleteModal">
                <h2 slot="title">Markerek szerkesztése</h2>
                <span slot="content">
                    <table class="table-marker w100">
                        <thead>
                            <tr>
                                <th>index</th>
                                <th>Hely</th>
                                <th>Érték</th>
                                <th>Megjegyzés</th>
                                <th>
                                    <paper-icon-button class="red-color float-right"
                                                       on-tap="onDeleteAll"
                                                       icon="fmeter-icons:delete">
                                    </paper-icon-button>
                                </th>
                            </tr>
                        </thead>
                        <tbody>
                            <template is="dom-repeat" items="[[points]]">
    
                                <tr>
                                    <td class="center-in-cell" style="width: 50px;">[[_plusOne(index)]]</td>
                                    <td class="center-in-cell" style="width: 220px;">[[item.title]]</td>
                                    <td class="center-in-cell" style="width: 220px;">[[item.label]]</td>
                                    <td class="pd-5">
                                        <paper-input  no-label-float class="small-input" value="{{item.text}}">
                                        </paper-input>
                                    </td>
                                    <td style="width: 10px;">
                                        <div class="float-right">
    
                                            <paper-icon-button slot="suffix"
                                                               on-tap="onDelete"
                                                               class="hoverable"
                                                               icon="fmeter-icons:delete">
                                            </paper-icon-button>
                                        </div>
                                    </td>
                                </tr>
    
                            </template>
                        </tbody>
                    </table>
                        
                    <paper-button on-tap="_saveMarkers" class="bg-green hoverable float-right margin-top">
                        <iron-icon icon="fmeter-icons:save"></iron-icon>
                        Mentés
                    </paper-button>
                    
                </span>
        </fmeter-modal>

        <div>
            <paper-icon-button on-tap="downloadCanvasAsImage" class="hoverable float-right" icon="fmeter-icons:file-download">
            </paper-icon-button>
            <paper-icon-button on-tap="openMarkerDeleteModal" class="hoverable float-right" icon="fmeter-icons:comment">
            </paper-icon-button>
        </div>

    `;
    }

    static get properties() {
        return {
            canvasId: {
                type: Object,
                notify: true
            },
            slug: {
                type: Object,
                notify: true
            },
            selectedMarker: {
                type: Object,
                notify: true
            },
            points: {
                type: Array,
                notify: true,
                value: () => []
            },
            dragAndDrop: {
                type: Object,
                value: {
                    active: false,
                    lastSelectedBoxIndex: null,
                    startPosition: {
                        x: 0,
                        y: 0
                    }
                }
            },
            data: {
                type: Object,
                notify: true,
                value: {
                    // index: chartInstance.id,
                    index: null,
                    selected: false,

                    text: null,
                    title: null,
                    label: null,


                    box: {
                        selected: false,
                        x: 0,
                        y: 0,
                        offsetX: 0,
                        offsetY: 0,
                        width: 0,
                        height: 0
                    }
                }
            },
            pointer: {
                type: Object,
                notify: true,
                value: {
                    x: 0,
                    y: 0
                }
            },
            titleX: {
                type: String,
                notify: true
            },
            titleY: {
                type: String,
                notify: true
            },
            measureResultId: {
                type: String,
                notify: true
            },
            measureName: {
                type: String,
                notify: true
            }
        };
    }

    static get observers() {
        return [
            /*'observeInstance(options.scales.xAxes.0.scaleLabel.labelString, instance.options.scales.yAxes.0.scaleLabel.labelString)',*/
            'observeSelected(data)',
            'observePoints(points)',
        ];
    }

    connectedCallback() {
        super.connectedCallback();
    }

    observeInstance(xAxisTitle, yAxisTitle) {
        this.titleX = xAxisTitle;
        this.titleY = yAxisTitle;
    }

    _plusOne(val) {
        return val + 1;
    }

    observeSelected(data) {
        console.debug('observe selected marker', data);
    }

    onAddMarker() {

        let index = this.data.index;
        this.points[index] = Object.assign({}, this.selectedMarker);


        //TODO retrieve all data for markers cp all points to this.points letiable
        console.log('ADD MARKER on index;' + (index));
        console.log('CANVAS ID;' + (this.canvasId));
        //console.log('ALL POINTs;'+(JSON.stringify(this.chartData.datasets[0])));
        //the title and the label value should be modified in points
        let interp_stat = 0;


        if (this.slug == ("field_strength_esmb_fft") || this.slug == ("frequency_ek_fft") || this.slug == ("fft_frequency_corr") || this.slug == ("esmb_fft_frequency_corr")) {
            console.log('INTERPOLATION begin;');
            //TODO obtain somehow the neighbur points_all
            let y1 = (Number(this.chartData.datasets[0].data[index - 2]['y']));
            let y2 = (Number(this.chartData.datasets[0].data[index - 1]['y']));
            let y4 = (Number(this.chartData.datasets[0].data[index + 1]['y']));
            let y5 = (Number(this.chartData.datasets[0].data[index + 2]['y']));
            let y3 = (Number(this.chartData.datasets[0].data[index]['y']));

            let x1 = (Number(this.chartData.datasets[0].data[index - 2]['x']));
            let x2 = (Number(this.chartData.datasets[0].data[index - 1]['x']));
            let x4 = (Number(this.chartData.datasets[0].data[index + 1]['x']));
            let x5 = (Number(this.chartData.datasets[0].data[index + 2]['x']));
            let x3 = (Number(this.chartData.datasets[0].data[index]['x']));
            let rel_freq_error;
            let h = x5 - x4;
            let freq_step = h;
            let left_left_freq = x1;
            let max_freq = x3;

            //y1=-57.484;
            let C0 = Number(y1);
            let C1 = Number(-((25 * y1) - 48 * y2 + 36 * y3 - 16 * y4 + 3 * y5) / (12 * h));
            let C2 = Number((35 * y1 - 104 * y2 + 114 * y3 - 56 * y4 + 11 * y5) / (24 * h * h));
            let C3 = Number(-(5 * y1 - 18 * y2 + 24 * y3 - 14 * y4 + 3 * y5) / (12 * h * h * h));
            let C4 = Number((y1 - 4 * y2 + 6 * y3 - 4 * y4 + y5) / (24 * h * h * h * h));

            console.log('COEFF for polynimal;C0:' + (C0) + ';C1:' + (C1) + ';C2:' + (C2) + ';C3:' + (C3) + ';C4:' + (C4));
            let end_index = 1000;
            let iter_step = (x5 - x4) / ((end_index) - 1);
            let iter_level;

            let seek_freq = left_left_freq;
            let x = seek_freq;
            let seek_level = C0 + C1 * (x - x1) + (C2 * (x - x1) ** 2) + (C3 * (x - x1) ** 3) + (C4 * (x - x1) ** 4);

            let iter_i;
            let interp_left;
            if (y2 >= y4) {

                interp_left = x2;
            } else {
                interp_left = x3;
            }


            //for i in range(0, end, 1):
            for (iter_i = 0; iter_i < end_index; iter_i++) {
                //x = (left_left_freq + (iter_i * iter_step));
                x = (interp_left + (iter_i * iter_step));
                iter_level = C0 + C1 * (x - x1) + (C2 * (x - x1) ** 2) + (C3 * (x - x1) ** 3) + (C4 * (x - x1) ** 4);
                if (iter_i == Number(0)) {
                    seek_level = iter_level;
                } else {
                    if (seek_level <= iter_level) {
                        seek_level = iter_level;
                        seek_freq = x;
                    }
                }
            }

            //TODO only required at the end
            rel_freq_error = Number(seek_freq - max_freq) / Number(freq_step);

            console.log('SEEK FREQ;' + (seek_freq) + 'MAX freq:' + (max_freq) + 'FREQSTEP:' + (freq_step));
            console.log('FREQ diff rel;' + (rel_freq_error));

            //for i in range(0,len(delta_freq_corr_lookup), 1):
            let level_index;
            let level_corr;
            let frequency_lookup_fft = {
                0: 0.50,
                1: 0.48,
                2: 0.47,
                3: 0.45,
                4: 0.43,
                5: 0.41,
                6: 0.40,
                7: 0.38,
                8: 0.36,
                9: 0.35,
                10: 0.33,
                11: 0.31,
                12: 0.29,
                13: 0.28,
                14: 0.26,
                15: 0.24,
                16: 0.23,
                17: 0.21,
                18: 0.19,
                19: 0.18,
                20: 0.16,
                21: 0.14,
                22: 0.13,
                23: 0.11,
                24: 0.1,
                25: 0.08,
                26: 0.06,
                27: 0.05,
                28: 0.03,
                29: 0.02,
                30: 0.0
            };

            let level_lookup_fft = {
                0: 1.42,
                1: 1.33,
                2: 1.23,
                3: 1.14,
                4: 1.05,
                5: 0.97,
                6: 0.89,
                7: 0.81,
                8: 0.74,
                9: 0.67,
                10: 0.61,
                11: 0.55,
                12: 0.49,
                13: 0.43,
                14: 0.38,
                15: 0.33,
                16: 0.29,
                17: 0.25,
                18: 0.21,
                19: 0.18,
                20: 0.14,
                21: 0.12,
                22: 0.09,
                23: 0.07,
                24: 0.05,
                25: 0.04,
                26: 0.02,
                27: 0.01,
                28: 0.01,
                29: 0.00,
                30: 0.00
            };
            //TODO make level correction

            //for (interp_index = index-3; interp_index < index+3; interp_index++) {}
            //console.log('INTERP element num;'+Number(Object.keys(level_lookup_fft).length));
            level_corr = 0;
            let freq_i;
            let freqs; //freqs in input

            if (rel_freq_error >= 0) {
                //for freqs in range(0, len(delta_freq_corr_lookup)-1,1):
                for (freq_i = 0; freq_i < 30; freq_i++) {
                    if (Number(rel_freq_error) <= Number(frequency_lookup_fft[freq_i]) && Number(rel_freq_error) > Number(frequency_lookup_fft[freq_i + 1])) {
                        level_corr = Number(level_lookup_fft[freq_i]);
                    }

                }

            } else {
                //for freqs in range(0, len(delta_freq_corr_lookup) - 1, 1):
                for (freq_i = 0; freq_i < 40; freq_i++) {
                    if (Number(rel_freq_error) >= Number(-frequency_lookup_fft[freq_i]) && Number(rel_freq_error) < Number(-frequency_lookup_fft[freq_i + 1])) {
                        level_corr = Number(level_lookup_fft[freq_i]);
                    }
                }
            }


            console.log('VALUE;' + (level_corr));
            this.points[index].title = `Frekvencia: ${seek_freq.toFixed(3)} Hz`;

            let is_esmb = this.slug == ("field_strength_esmb_fft") || this.slug == ("esmb_fft_frequency_corr");

            let label = is_esmb ? 'Térerősség' : 'Jelszint';
            let unit = is_esmb ? 'dBuV/m' : 'dBuV';
            let value = (Number(this.chartData.datasets[0].data[index]['y']) + level_corr).toFixed(3);

            this.points[index].label = `${label}: ${value} ${unit}`;
        }


        this._saveMarkers();

        this.render();

        // Close the add modal
        this.$.markerAddConfirmModal.hide();
    }

    onRemoveMarker() {
        let index = this.data.index;
        delete this.points[index];
        this.render();

        this._saveMarkers();
    }

    onDismissMarker() {
        this.$.markerAddConfirmModal.hide();
    }

    _saveMarkers() {
        let request = this.$.markerAjax.generateRequest();
        request.completes.then(
            response => {
                this.set('points', response.response);
                this.set('selectedMarker', null);
                console.log('markers saved points:', this.chartData.datasets[0].data[0]);
                console.log('markers saved, new marker:', this.selectedMarker, this.points);
            },
            error => {
                console.warn('marker saving failed');
            });
    }


    // ---------------------------------
    // convert X to percent
    convertXToPercent(value) {
        return ((100.0 * value) / this.canvas.width);
    }

    convertYToPercent(value) {
        return ((100.0 * value) / this.canvas.height);
    }

    convertPercentToX(value) {
        return ((value * this.canvas.width) / 100.0);
    }

    convertPercentToY(value) {
        return ((value * this.canvas.height) / 100.0);
    }

    pointerIsInBox(box) {
        let boxX = this.convertPercentToX(box.x);
        let boxY = this.convertPercentToY(box.y);
        let pointerX = this.convertPercentToX(this.pointer.x);
        let pointerY = this.convertPercentToY(this.pointer.y);

        return ((pointerX > boxX) && (pointerX < (boxX + box.width)) && (pointerY > boxY) && (pointerY < (boxY + box.height)));
    }

    openMarkerDeleteModal() {
        this.$.markerDeleteModal.show();
    }

    onDeleteAll() {
        this.set('points', []);
        this._saveMarkers();
    }

    onDelete(event) {
        this.splice('points', this.points.indexOf(event.model), 1);
        this._saveMarkers();
    }

    onMouseDownHandler(event) {

        if (this.dragAndDrop.lastSelectedBoxIndex == null) {

            if (this.points[this.data.index] == null) {
                //TODO put set button int
                console.debug('select point for marker', this.data, this);
                this.set('selectedMarker', Object.assign({}, this.data));
                this.$.markerAddConfirmModal.show();
            }
        } else {
            // start "drag and drop"
            this.dragAndDrop.active = true;
            // set "drag and drop" start position

            this.dragAndDrop.startPosition.x = event.layerX;
            this.dragAndDrop.startPosition.y = event.layerY;
        }


        // render markers
        //console.log('RENDER BOX');
        this.render();

    }


    // mouse up event handler TODO modify probably not need for TIME domain measures

    onMouseUpHandler(event) {

        if (this.dragAndDrop.lastSelectedBoxIndex != null) {
            let point = this.points[this.dragAndDrop.lastSelectedBoxIndex];

            // finalize "drag and drop"
            point.box.x = this.convertXToPercent(this.convertPercentToX(point.box.x) + point.box.offsetX);
            point.box.offsetX = 0;
            point.box.y = this.convertYToPercent(this.convertPercentToY(point.box.y) + point.box.offsetY);
            point.box.offsetY = 0;

            // stop "drag and drop"
            this.dragAndDrop.active = false;
        }

        // render markers
        this.render();
    }

    // mouse move event handler TODO modify probably not need for TIME domain measures

    onMouseMoveHandler(event) {

        // set pointer position
        this.pointer = {
            x: this.convertXToPercent(event.layerX),
            y: this.convertYToPercent(event.layerY),
        };

        if (this.dragAndDrop.active === true) {
            let point = this.points[this.dragAndDrop.lastSelectedBoxIndex];

            // perform "drag and drop"
            point.box.offsetX = this.convertPercentToX(this.pointer.x) - this.dragAndDrop.startPosition.x;
            point.box.offsetY = this.convertPercentToY(this.pointer.y) - this.dragAndDrop.startPosition.y;
        } else {
            // update point and box selection

            this.dragAndDrop.lastSelectedBoxIndex = null;
            if (this.chartData.datasets[0].data) {
                this.chartData.datasets[0].data.forEach(function (element, index) {
                    this.points.forEach(function (point, pointIndex) {
                        // if (this.points[index] != null) {
                        //     let point = this.points[index];

                        // update point selection
                        point.selected = (this.data.index === point.index);

                        // update box selection
                        point.box.selected = this.pointerIsInBox(point.box);

                        // set last selected box index
                        if (point.box.selected === true) {
                            this.dragAndDrop.lastSelectedBoxIndex = pointIndex;
                        }
                        // }
                    }, this);
                }, this);
            }
        }

        // render markers
        this.render();
    }

    get canvas() {
        let canvas = this.offsetParent.$ ? this.offsetParent.$[this.canvasId] : $('#' + this.canvasId)[0];
        return canvas;
    }

    get chartt() {
        if (this.offsetParent.chart) {
            return this.offsetParent.chart;
        } else {
            return this._chart;
        }
    }

    get chartData() {
        if (this.offsetParent.data) {
            return this.offsetParent.data;
        } else {
            return this.chartt.data;
        }
    }

    get chartTooltips() {
        if (this.offsetParent.options) {
            return this.offsetParent.options.tooltips;
        } else {
            return this.chartt.options.tooltips;
        }
    }

    get context() {
        if (this.offsetParent.ctx) {
            return this.offsetParent.ctx;
        } else {
            return this.canvas.getContext('2d');
        }
    }

    setupAfterTitle(callback) {
        if (this.offsetParent.$) {
            this.offsetParent.set('options.tooltips.callbacks.afterTitle', callback);
        } else {
            this.chartTooltips.callbacks.afterTitle = callback;
        }
    }


    // initialize
    observePoints(points) {


        let instance = this.instance;
        let self = this;
        // register plugin afterDatasetsDraw handler
        Chart.plugins.register({
            afterDatasetsDraw: function (chart, easing) {
                // render markers
                self.render(chart);
            }
        });


        // create marker toolbar
        //let toolbar = "<div class=\"panel-heading text-right\";>" +
        //    "<div id=\"marker\" style=\"display: inline; margin: 0px 10px 0px 0px;\">Marker szöveg<input id=\"text\" type=\"text\" style=\"width: 140px; margin-left: 10px;\" value></div>" +
        //    "<a href=\"#\" class=\"btn btn-primary btn-xs chart-exporter\" target=\"_blank\">Letöltés képként</a>" +
        //    "</div>";
        //$("#" + this.instance.canvas.id).parent().prepend(toolbar);

        // add "download as picture" button handler
        //$(".chart-exporter").click(function (event) {
        //    let image = this.instance.toBase64Image('image/jpeg', 1.0);
        //    $(this).attr({
        //        download: (this.activeResult != null) ? this.activeResult.title : 'download'
        //    });
        //    event.originalEvent.currentTarget.href = image;
        //});

        // add mouse down event handler
        this.canvas.addEventListener("dblclick", (e) => {
            this.chartt.resetZoom();
        });

        this.canvas.addEventListener("mousedown", (e) => {
            if (e.ctrlKey) {
                try {
                    self.onMouseDownHandler(e);
                } catch (ex) {
                    console.warn(ex);
                }
            }
        }, false);
        // add mouse up event handler
        this.canvas.addEventListener("mouseup", (e) => {
            try {
                self.onMouseUpHandler(e);
            } catch (ex) {
                console.warn(ex);
            }
        }, false);

        // add mouse move event handler
        /*
        this.canvas.addEventListener("mousemove", (e) => {
            try {
                self.onMouseMoveHandler(e);
            } catch (ex) {
                console.warn(ex);
            }
        }, false);
        */

        // add tooltips after title handler
        this.setupAfterTitle(function (tooltipItems, data) {
            let text = (self.points[tooltipItems[0].index] && self.points[tooltipItems[0].index].text) || '';


            let title = self.chartTooltips.callbacks.title(tooltipItems, data);
            let label = self.chartTooltips.callbacks.label(tooltipItems[0], data);
            //TODO make a function from box
            //TODO the validation box should be extended with validation buttons
            //TODO OR use css validation box append to js ctx

            let ctx = self.context;

            let width = 0;
            let value = 0;

            ctx.save();


            ctx.font = "14px Arial";
            //this put the marker box into the ui
            value = ctx.measureText(text).width;
            if (value > width) {
                width = value;
            }

            ctx.font = "12px Arial";

            value = ctx.measureText(title).width;
            if (value > width) {
                width = value;
            }
            value = ctx.measureText(label).width;
            if (value > width) {
                width = value;
            }
            width = width + 8;

            ctx.restore();

            // measure height of marker box
            let height = 2 * (14 + 6) + 8;
            if (text.length !== 0) {
                height = height + (14 + 2 + 14);
            }
            console.debug('set marker box to', width, height, text);

            // set data
            //console.log('drawing marker box///////////////'+JSON.stringify(tooltipItems[0]));
            self.set('data', {

                index: tooltipItems[0].index,
                //TODO putting here the set and cancel button
                text: text,
                title: title,
                label: label,

                box: {
                    x: self.convertXToPercent(tooltipItems[0].x + 10),
                    y: self.convertYToPercent(tooltipItems[0].y - 10),
                    offsetX: 0,
                    offsetY: 0,
                    width: width,
                    height: height
                }
            });

        });

        this.render();
    }

    // render markers all available data curves simultaneously
    render() {

        let self = this;
        if (this.chartt && this.points) {

            this.points.forEach((point, index) => {
                let element = this.chartt.getDatasetMeta(0).data[point.index];
                let ctx = self.context;

                let marker = element.tooltipPosition()

                /* Drawing the red circle */
                ctx.beginPath();
                ctx.arc(marker.x,
                    marker.y,
                    2.5,
                    0,
                    2 * Math.PI,
                    false);
                ctx.fillStyle = 'red';
                ctx.fill();

                /* Draw box */
                ctx.fillStyle = 'black';
                ctx.fillRect(marker.x - 10, marker.y - 30, 20, 10);

                ctx.beginPath();
                ctx.moveTo(marker.x - 10, marker.y - 20);
                ctx.lineTo(marker.x + 10, marker.y - 20);
                ctx.lineTo(marker.x - 0, marker.y - 0);
                ctx.fill();

                /* Draw the number */
                ctx.fillStyle = 'white';
                ctx.font = "14px Tahoma";
                ctx.fillText(index + 1, marker.x - 2.5, marker.y - 25);

                ctx.restore();
            }, this);

        }

    }

    assembleLabelForY(point) {
        return point.label;
    }


    assembleLabelForX(point) {
        return point.title;
    }

    downloadCanvasAsImage() {
        let filename = this.get("measureName") + " - " + moment().format("YYYY-MM-DD HH:mm:ss");
        downloadCanvas(this.canvas, false, filename);
        console.debug("Canvas saved as " + filename);
    }
}

customElements.define('fmeter-marker-view', FmeterMarkerView);
