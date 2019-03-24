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
import '@polymer/paper-icon-button/paper-icon-button.js';

import '@polymer/iron-ajax/iron-ajax.js'
import '@polymer/iron-icon/iron-icon.js'

import '../common/icons.js';
import { sharedStyles } from "../common/shared-styles";


class FmeterStatusNavBar extends PolymerElement {

    static get template() {
        return html`
         ${sharedStyles}
         <style>
            .spinner {
                -webkit-animation-name: spin;
                -webkit-animation-duration: 4000ms;
                -webkit-animation-iteration-count: infinite;
                -webkit-animation-timing-function: linear;
                -moz-animation-name: spin;
                -moz-animation-duration: 4000ms;
                -moz-animation-iteration-count: infinite;
                -moz-animation-timing-function: linear;
                -ms-animation-name: spin;
                -ms-animation-duration: 4000ms;
                -ms-animation-iteration-count: infinite;
                -ms-animation-timing-function: linear;

                animation-name: spin;
                animation-duration: 4000ms;
                animation-iteration-count: infinite;
                animation-timing-function: linear;
            }

            @-moz-keyframes spin {
                from {
                    -moz-transform: rotate(0deg);
                }
                to {
                    -moz-transform: rotate(360deg);
                }
            }

            @-webkit-keyframes spin {
                from {
                    -webkit-transform: rotate(0deg);
                }
                to {
                    -webkit-transform: rotate(360deg);
                }
            }

            @keyframes spin {
                from {
                    transform: rotate(0deg);
                }
                to {
                    transform: rotate(360deg);
                }
            }

            table {
                border-collapse: collapse;
                border: 1px solid #ddd;
                margin-bottom: 10px;
                height: 65px;
                width: 100%;
            }

            .normalRunning {
                background-color: #dff0d8;
            }

            .normalRunning:hover {
                background-color: #d0e9c6;
            }

            .under {
                background-color: #fcf8e3;
            }

            .under:hover {
                background-color: #faf2cc;
            }

            .over {
                background-color: #f2dede;
            }

            .over:hover {
                background-color: #ebcccc;
            }

            .equipment-name {
                font-size: 14px;
                font-weight: bold;
                text-align: center;
            }

            .equipment-detail {
                font-size: 9px;
                font-weight: bold;
                text-align: center;
            }

            .running-measure-name {
                font-size: 9px;
            }

            table td {
                width: auto;
                padding: 5px;
                /*border-right: #050457 solid 1px;*/
				position: relative;
            }

            td:hover {
                background-color: rgba(127, 127, 127, 0.2);
                cursor: pointer;
            }

            iron-icon {
                padding: 3px;
                --iron-icon-height: 15px;
                --iron-icon-width: 15px;
            }

			.audio-control {
				position: absolute;
				bottom: -2px;
				right: 0;
				color: #050457;
				transition: color 250ms;
			}
			.audio-control:hover {
				color: #337ab7;
			}

            table {
                margin-top: -20px;
            }
         </style>
         <table>
			<iron-ajax
					id="measureAlertAjax"
					method="GET"
					handle-as="json"
					content-type="application/json"
					url="/api/audio-toggle/">
			</iron-ajax>
            <template id="bar" is="dom-repeat" items="[[equipmentStates]]" as="eq">
                    <td title="[[eq.name.code]] [[eq.name.detail]]: [[eq.running_measure]]">
                        <div class$="[[_computeColor(eq.alert_level, eq.is_running)]]">
                            <div on-tap="navigate" class="equipment-name">[[eq.name.code]]</div>
                            <div on-tap="navigate" class="equipment-detail">[[eq.name.detail]]</div>
                            <div on-tap="navigate" class="running-measure-name">
                                <iron-icon icon="fmeter-icons:settings" class="spinner"
                                   hidden$="[[!eq.is_running]]">
                                </iron-icon>
                                [[eq.running_measure]]
						    </div>
						    <paper-icon-button class="audio-control" on-tap="mute" icon="{{getIconFromAlertStatus(eq.audio)}}"></paper-icon-button>
                        </div>
                    </td>
            </template>
         </table>
    `;
    }

    static get properties() {
        return {
            equipmentStates: {
                type: Array
            }
        };
    }

    connectedCallback() {
        super.connectedCallback();
        window.addEventListener('equipments_updated', (event) => {
            this.set('equipmentStates', event.detail.equipments);
        });
    }

    _computeColor(alert_level, is_running) {
        if (!alert_level) return 'normal';

        if (alert_level.toLowerCase() == 'normal' && is_running) return 'normalRunning';
        return alert_level;
    }

    navigate(event) {
        window.location.href = `/measurements/${this.get('equipmentStates')[event.model.index].slug}`;
    }

    getIconFromAlertStatus(status) {
        if (status) return "fmeter-icons:volume-up";
        return "fmeter-icons:volume-mute";
    }

    mute(event) {
        let current_url = this.$.measureAlertAjax.url;
        let url = current_url.substring(0, current_url.lastIndexOf("/") + 1)
        this.$.measureAlertAjax.url = url + this.get('equipmentStates')[event.model.index].slug;
        let request = this.$.measureAlertAjax.generateRequest();
        let _this = this;
        request.completes.then(
            function (req) {
            },
            function (rejected) {
            }
        );
    }
}

customElements.define('fmeter-status-nav-bar', FmeterStatusNavBar);
