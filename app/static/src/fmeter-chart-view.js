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
import { mixinBehaviors } from '@polymer/polymer/lib/legacy/class.js';
import { IronResizableBehavior } from '@polymer/iron-resizable-behavior/iron-resizable-behavior.js';

import '@polymer/paper-dialog/paper-dialog.js';
import '@polymer/paper-input/paper-input.js';

import './common/icons.js';
import { sharedStyles } from "./common/shared-styles";

import './fmeter-marker-view.js';

import { ChartContextMixin } from "./fmeter-chart-context-mixin.js";
import { ChartPropertyMixin } from "./fmeter-chart-property-mixin.js";
import { ChartResizeMixin } from "./fmeter-chart-resize-mixin.js";


class FmeterChartView extends 
ChartContextMixin(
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
            }

            :host > div {
                height: 100%;
            }

            #canvas {
                width: 100%;
                height: 100%;
            }
        </style>
        <script type="text/javascript" src="../node_modules/chart.js/dist/Chart.bundle.js"></script>
        <script type="text/javascript" src="../node_modules/chartjs-plugin-datalabels/dist/chartjs-plugin-datalabels.js"></script>
        
        <iron-ajax
                id="markerGetterAjax"
                method="GET"
                handle-as="json"
                content-type="application/json"
                url="/markers/[[frame.id]]"
                last-response="{{points}}"
                auto="[[frame.id]]">
        </iron-ajax>

        <div class="slim-card">
            <div class="pd-10">
                <fmeter-marker-view id="markers"
                        canvas-id="canvas"
                        slug="[[slug]]"
                        measure-result-id="[[frame.id]]"
                        points="[[points]]">
                </fmeter-marker-view>

                <canvas id="canvas"></canvas>
            </div>
        </div>
    `;
    }

    static get properties() {
        return {
            visualizationId: {
                type: String
            },
            slug: {
                type: String
            },
            resultName: {
                type: String
            },
            handlerName: {
                type: String
            },
            dataKey: {
                type: String
            },
            labelsKey: {
                type: String
            },
            horizontalTitle: {
                type: String
            },
            verticalTitle: {
                type: String
            },
            horizontalUnit: {
                type: String
            },
            verticalUnit: {
                type: String
            },

            frame: {
                type: Object,
                notify: true,
            },
        };
    }

    static get observers() {
        return [
            'observeFrame(frame)',
            'observeMarkers(frame, points)',
        ];
    }

    ready() {
        super.ready();
        this._setType('line');
    }

    connectedCallback() {
        super.connectedCallback();
        visualization.changeOptions(this.options, this);
        // this.$.markers.observePoints(points);
    }

    observeMarkers(frame, points) {
        console.debug('observe markers', points);
        this.$.markers.observePoints(points);
        this.$.markers.render();
    }

    observeFrame(frame) {
        console.debug('observe frame', frame);

        try {

            //visualization.changeOptions(this.options, this);
            visualization.changeData(this.data, frame, this);
            this.set('data.labels', []);

            this.$.markers.render();
        } catch (err) {
            console.warn(err);
        }

        // this.$.markers.render();
    }

}

customElements.define('fmeter-chart-view', FmeterChartView);
