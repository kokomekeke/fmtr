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

import {sharedStyles} from "./common/shared-styles.js";


class FmeterMeasureConfigurationView extends PolymerElement {

    static get template() {
        return html`
         ${sharedStyles}
         <style>
            :host {
                display: block;
                @apply --layout-vertical;
            }
        </style>
        <iron-ajax
                id="configurationViewAjax"
                url="[[measureConfigurationEndpoint]][[measureId]]/"
                last-response="{{data}}"
                content-type="text/html"
                handle-as="document"
                auto="[[opened]]">
        </iron-ajax>
        <div hidden="[[data]]">
            <label>Nincsenek beállított paraméterek.</label>
        </div>

        <div id="content" class="layout vertical center">
            <!--CONFIGURATION TEMPLATE CONTENT GOES HERE-->
        </div>
    `;
    }

    static get properties() {
        return {
            measureConfigurationEndpoint: {
                type: String,
                notify: true
            },
            measureId: {
                type: String,
                notify: true
            },
            items: {
                type: String,
                notify: true,
            },
            fields: {
                type: Array,
                notify: true,
            },
            opened: {
                type: Boolean,
                notify: true,
                reflectToAttribute: true
                // value: () => false
            },
        };
    }

    static get observers() {
        return [
            'observeItems(items)',
            'observeOpened(opened)',
        ];
    }

    observeOpened(opened) {
        if (opened) {
            let self = this;
            let request = this.$.configurationViewAjax.generateRequest();

            request.completes.then(function (req) {
                    // succesful request, argument is iron-request element
                    let response = req.response;
                    self.$.content.innerHTML = response.getElementById('configurationTable').outerHTML;
                    console.debug(FmeterMeasureConfigurationView.is, 'set confugration HTML', response);
                }, function (rejected) {
                    // failed request, argument is an object
                    let req = rejected.request;
                    let error = rejected.error;
                    console.warn('measure start failed', error);
                }
            );

        }
    }

    observeItems(items) {
        if (items) {
            this.innerHtml = items;

        }
        //
        // var fields = Object.keys(items).map(function(key){
        //     return items[key];
        // });
        // console.log('set items', fields);
        // this.set('fields', fields);
    }

}

customElements.define('fmeter-measure-configuration-view', FmeterMeasureConfigurationView);
