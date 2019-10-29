/**
 @license
 Copyright (c) 2016 The Polymer Project Authors. All rights reserved.
 This code may only be used under the BSD style license found at http://polymer.github.io/LICENSE.txt
 The complete set of authors may be found at http://polymer.github.io/AUTHORS.txt
 The complete set of contributors may be found at http://polymer.github.io/CONTRIBUTORS.txt
 Code distributed by Google as part of the polymer project is also
 subject to an additional IP rights grant found at http://polymer.github.io/PATENTS.txt
 **/

import { PolymerElement, html } from '@polymer/polymer';
import '@polymer/paper-item/paper-item.js';
import '@polymer/paper-item/paper-icon-item.js'
import '@polymer/paper-icon-button/paper-icon-button.js'
import '@polymer/paper-toggle-button/paper-toggle-button.js';
import '@polymer/paper-dialog/paper-dialog.js'
import '@polymer/paper-item/paper-item-body.js';
import '@polymer/iron-icon/iron-icon.js';

import '../common/icons.js';
import { killQueueJob,
         getQueueAutomaticJobsState,
         pauseOrResumeSchedulesInQueue } from '../common/api.js'
import { sharedStyles } from "../common/shared-styles.js";
import { successNotification, warningNotification } from "../common/notifications";

class FmeterQueueWidget extends PolymerElement {
    static get properties() {
        return {
            queueId: {
                type: Number,
                notify: true,
                observer: '_queueIdObserver'
            },
            canHide: {
                type: Boolean,
                value: () => false
            },
            runningJob: {
                type: Object,
                value: () => null
            },
            pendingJobs: {
                type: Array,
                value: () => []
            },
            dialogMessage: {
                type: String
            },
            isHidden: {
                type: Boolean,
                computed: '_computeIsHidden(pendingJobs, runningJob, canHide)'
            },
            isAdmin: {
                type: Boolean,
                value: () => window.current_user.is_admin
            },
            _: {
                value: () => window._
            },
            automaticJobs: {
                type: Boolean,
                // value: true
            }
        }
    }

    _computeIsHidden(pending, running, canHide) {
        return !running && pending.length === 0 && canHide;
    }

    _queueIdObserver() {
        console.debug(`QueueId set to ${this.get('queueId')}, starting socket communication`);

        getQueueAutomaticJobsState(this.get('queueId')).then(response => {

            this.set('automaticJobs', response.data.automatic_jobs);

        }).catch(error => console.error(error));

        this.initSocketConnection();
    }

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
            .pending-color {
                color: #00b0ff;
            }

            .running-color {
                color: #5cb85c;
            }

            .flat-table {
                background-color: #f8f8f8;
                width: 100%;
                margin-bottom: 0px;
                border-collapse:collapse;
                border: none;
                        border-radius: 3px;
                       -webkit-border-radius: 3px;
                       -moz-border-radius: 3px;
            }
            .flat-table td {
                box-shadow: inset 0 -1px rgba(255,255,255,0.25),
                            inset 0 1px rgba(0,0,0,0.25);
            }
            .flat-table th {
                background-color: #ffffff;
                border-top: 0;
                font-weight: normal;
                -webkit-font-smoothing: antialiased;
                color: #050505;
                text-shadow: 0 0 1px rgba(0,0,0,0.1);
                font-size: 12px;
            }
            .flat-table td {
                color: #000000;
                padding: 0.5em 0.5em 0.5em 0.5em;
                font-size: 13px;
            }
            .flat-table tr {
                -webkit-transition: background 0.3s, box-shadow 0.3s;
                -moz-transition: background 0.3s, box-shadow 0.3s;
                transition: background 0.3s, box-shadow 0.3s;
            }

            .stp-btn {
                padding: 0px;
                font-size: 12px;
            }
            
            paper-icon-button {
                padding-top: 0;
                padding-bottom: 0;
                height: 20px;
            }
            
             paper-toggle-button.green {
              --paper-toggle-button-checked-bar-color:  var(--paper-green-500);
              --paper-toggle-button-checked-button-color:  var(--paper-green-500);
              --paper-toggle-button-checked-ink-color: var(--paper-green-500);
            }
                        
            .icons {
                float: right;
            }

        </style>
         <div hidden$="[[isHidden]]">
            <div class="queue-widget slim-card">
                <h3 class="card-header">[[_('measure queue')]] <small>( [[queueId]] )</small>
                    <span class="icons">
                        <paper-toggle-button
                            disabled$="[[ !isAdmin ]]"
                            title="Időzített mérések"
                            on-click="handleToggle"
                            class="green"
                            checked="{{automaticJobs}}">
                        </paper-toggle-button>
                            
                        <!--
                        <paper-icon-button icon="fmeter-icons:play-circle-filled"
                                           cmd="resume"
                                           on-click="handleSchedulePauseResume"
                                           title="Időzített mérések engedélyezése"
                        ></paper-icon-button>
                        <paper-icon-button icon="fmeter-icons:pause-circle-filled"
                                           cmd="pause"
                                           on-click="handleSchedulePauseResume"
                                           title="Időzített mérések letiltása"
                        ></paper-icon-button>
                        -->
                    </span>
                </h3>
                <table class="flat-table flat-table-1">
                    <thead>
                    <th>[[_('equipment')]]</th>
                    <th>[[_('measure')]]</th>
                    <th>[[_('type')]]</th>
                    <th>[[_('status')]]</th>
                    <th>[[_('creator')]]</th>
                    <th style="width: 75px;"><!--Leallitas--></th>
                    </thead>
                    <tbody>

                          <tr hidden="{{!runningJob}}">
                            <td><strong>[[runningJob.equipment_name]]</strong></td>
                            <td><strong>[[runningJob.measure_name]]</strong></td>
                            <td>
                                <iron-icon icon="fmeter-icons:[[_computeRunType(runningJob)]]"></iron-icon>
                            </td>
                            <td>
                                <iron-icon class="spinner running-color" icon="fmeter-icons:settings"></iron-icon>
                            </td>
                            <td>[[runningJob.schedule.creator.username]]</td>
                            <td>                                
                                <paper-icon-button icon="fmeter-icons:close"
                                                   on-tap="handleJobKill"
                                                   id="[[runningJob.schedule_id]]"
                                                   title="Leállít"
                                ></paper-icon-button>
                            </td>
                        </tr>

                     <template is="dom-repeat" items="[[pendingJobs]]" as="job">
                          <tr>
                            <td>[[job.equipment_name]]</td>
                            <td>[[job.measure_name]]</td>
                            <td>
                                <iron-icon icon="fmeter-icons:[[_computeRunType(job)]]"></iron-icon>
                            </td>
                            <td>
                                <span class="pending-color">
                                    <iron-icon icon="fmeter-icons:hourglass-empty"></iron-icon>
                                </span>
                            </td>
                            <td>[[job.schedule.creator.username]]</td>
                            <td>
                                <paper-icon-button icon="fmeter-icons:close"
                                                   on-tap="handleJobKill"
                                                   id="[[job.schedule_id]]"
                                                   title="Leállít"
                                ></paper-icon-button>
                            </td>
                        </tr>
                    </template>
                    </tbody>
                </table>
            </div>
        </div>
    `;
    }

    initSocketConnection() {

        window.socketIO.on(`process_queue_${this.get('queueId')}`, (data) => {

            if (data.running_job !== undefined) {
                this.set('runningJob', data.running_job);
            } else {
                this.set('runningJob', null);
            }

            if (data.queue !== undefined) {
                this.set('pendingJobs', data.queue);
            } else {
                this.set('pendingJobs', []);
            }

            if (data.automatic_jobs !== undefined) {
                console.log(data.automatic_jobs);
                this.set('automaticJobs', data.automatic_jobs);
            } else {
                // this.set('automaticJobs', true);
            }

        });

    }

    _computeRunType(job) {
        if (!job) return "";
        return job.run_type == 'immediate' ? 'touch-fmeter' : 'watch-later'
    }

    handleJobKill(event) {
        const queueId = this.get('queueId');
        const scheduleId = event.target.id;


        killQueueJob(queueId, scheduleId).then((response) => {

            if (response.data.msg_class == 'warning') {
                warningNotification(response.data.message);
            } else {
                successNotification(response.data.message);
            }

        }).catch((error) => {

            console.log(error);

        });

    }

    handleToggle() {
        const queueId = this.get('queueId');
        const cmd = this.get('automaticJobs') ? 'resume':'pause';

        pauseOrResumeSchedulesInQueue(queueId, cmd).then(response => {

            successNotification(response.data.message);

        }).catch(error => {
            console.log(error)
        });
    }

}

customElements.define('fmeter-queue-widget', FmeterQueueWidget);
