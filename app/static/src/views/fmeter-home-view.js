import { PolymerElement, html } from '@polymer/polymer';
import '@polymer/paper-item/paper-item.js';
import '@polymer/paper-item/paper-icon-item.js'
import '@polymer/paper-item/paper-item-body.js';
import '@polymer/iron-icon/iron-icon.js';

import '../components/fmeter-queue-widget.js';
import '../components/fmeter-services-widget.js';
import '../components/fmeter-workstation-info.js';

import '../common/icons.js';
import { sharedStyles } from "../common/shared-styles";


class FmeterHomeView extends PolymerElement {

  static get template() {
    return html`
         ${sharedStyles}
         <style>
            :host {
                display: block;
                @apply --layout-horizontal;
            }

            .state-box {
                @apply --layout-horizontal;
                margin-top: 16px;
                margin-bottom: 16px;
                width: 100%
            }

            .error {
                 --iron-icon-fill-color: red;
            } 
            .code {
                 --iron-icon-fill-color: blue;
            }

            .check-circle {
                 --iron-icon-fill-color: green;
            }
            
            .flex-stretch {
                @apply --layout-flex;
            }
            
            .flex-3 {
              @apply --layout-flex-3;
            }
            
            .flex-2 {
               @apply --layout-flex-2;
            }
            
            .flex-5 {
              @apply --layout-flex-5;
            }
            
            .flex-6 {
              @apply --layout-flex-6;
            }
            
            .list-item {
                padding: 7px 5px 5px 7px;
                --paper-item-body-two-line-min-height: 10px;
            }
            
            .font-12 {
                color: black;
                font-size: 11px !important;
            }
        </style>
        <div class="state-box">
            <div class="flex-3">
            
                <div class="slim-card">
                    <h3 class="card-header">[[_('devices')]]</h3>
                    <template role="listbox" id="equipment-info-list" is="dom-repeat" items="[[devices]]" as="device">
                          <paper-icon-item disabled class="list-item">
                            <iron-icon class$="[[_computeStatusIcon(device.state)]]"
                                       icon="fmeter-icons:[[_computeStatusIcon(device.state)]]" slot="item-icon"></iron-icon>
                            <paper-item-body two-line>
                              <div class="font-12">[[device.name]]</div>
                              <div secondary class="font-12"><strong>[[device.type]]: </strong>[[device.address]]</div>
                            </paper-item-body>
                          </paper-icon-item>
                    </template>
                </div>
                
                 <div class="slim-card">
                    <h3 class="card-header">[[_('instruments')]]</h3>
                    <template role="listbox" id="instrument-list" is="dom-repeat" items="[[instruments]]" as="instrument">
                        <paper-icon-item disabled class="list-item">
                          <iron-icon class$="[[_computeStatusIcon(instrument.state)]]"
                                     icon="fmeter-icons:[[_computeStatusIcon(instrument.state)]]" slot="item-icon"></iron-icon>
                          <paper-item-body two-line>
                            <div class="font-12">[[instrument.name]]</div>
                            <div secondary class="font-12"><!--<strong>[[instrument.type]]: </strong>-->[[instrument.visa_addr]]</div>
                          </paper-item-body>
                        </paper-icon-item>
                    </template>
                </div>
                
            </div>
            <div class="flex-6">
                <template is="dom-repeat" items="[[queueIds]]" as="queueId">
                    <fmeter-queue-widget
                        queue-id="[[queueId]]">
                    </fmeter-queue-widget>
                </template>
            </div>
            <div class="flex-5">
                <fmeter-services-widget>
                </fmeter-services-widget>
                <fmeter-workstation-info>
                </fmeter-workstation-info>
            </div>
        </div>
    `;
  }

  static get properties() {
    return {
        _: {
            value: () => window._
        },
        devices: {
            type: Array
        },
        instruments: {
            type: Array
        },
        queueIds: {
            type: Array
        }
    }
  }

  constructor() {
    super();
    window.addEventListener('is_working', (event) => {
        this.set('devices', event.detail.devices);
        this.set('instruments', event.detail.instruments);
    });
  }

    _computeStatusIcon(state) {
      switch(state) {
          case -1: return 'error';  // Error
          case 2: return 'code';  // VISA mode
          case 1: return 'check-circle';  // Everything is fine
          case 0: return 'help';   // If the state is unknown
      }
  }

}

customElements.define('fmeter-home-view', FmeterHomeView);