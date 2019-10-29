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
// import './common/icons.js';
import { sharedStyles } from "../common/shared-styles";

import './fmeter-map.js';

class FmeterMapVisualization extends PolymerElement {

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
        </style>

        <div class="slim-card">
            <div class="pd-10">
                
                <fmeter-map
                    longitude="[[data.longitude]]"
                    latitude="[[data.latitude]]"
                    markers="[[data.markers]]">    
                </fmeter-map>
                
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

            data: {
                type: Object,
                notify: true,
                value: () => {
                    return {
                     /* 0 Kilométerkő */
                     longitude: Number(47.2953),
                     latitude:  Number(19.0224),
                     markers: []
                    }

                }
            }
        };
    }

    static get observers() {
        return [
            'observeFrame(frame)',
        ];
    }


    connectedCallback() {
        super.connectedCallback();
        // visualization.changeOptions(this.options, this);
    }

    observeFrame(frame) {
        console.debug('observe frame', frame);

        try {

            //visualization.changeOptions(this.options, this);
            visualization.changeData(this.data, frame, this);
            /*this.set('data', {markers: [

                    {
                     longitude: 47.2284,
                     latitude: 18.5264,
                     leafletMarker: null
                    }

                   ]})*/
            console.log(`DATAMARKERS ${JSON.stringify(this.get('data.markers'))}`)
        } catch (err) {
            console.warn(err);
        }

    }

}

customElements.define('fmeter-map-visualization', FmeterMapVisualization);
