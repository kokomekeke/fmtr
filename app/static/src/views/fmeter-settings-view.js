import { PolymerElement, html } from '@polymer/polymer';
import '@polymer/paper-item/paper-item.js';
import '@polymer/paper-item/paper-icon-item.js'
import '@polymer/paper-item/paper-item-body.js';
import '@polymer/paper-input/paper-input.js';
import '@polymer/iron-icon/iron-icon.js';

import '../components/fmeter-queue-widget.js';
import '../components/fmeter-workstation-info.js';

import '../common/icons.js';
import { sharedStyles } from "../common/shared-styles";


class FmeterSettingsView extends PolymerElement {

  static get template() {
    return html`
         ${sharedStyles}
         <style>
            :host {
                display: block;
                @apply --layout-horizontal;
                
                width: 800px;
                height: 600px;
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
       
        
    `;
  }

  static get properties() {
    return {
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
  }

}

customElements.define('fmeter-settings-view', FmeterSettingsView);
