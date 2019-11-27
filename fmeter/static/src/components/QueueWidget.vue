<template>
    <el-card shadow="always" :body-style="{padding: '0px'}">
        <p class="sgx-blue-header-text" slot="header">
            {{ _('measure queue') }} <small>( {{ this.queueId }} )</small>
            <span class="icons">
                    <el-switch
                            v-model="automaticJobs"
                            @change="toggleAutomaticJobs"
                            :disabled="!isAdmin"
                            active-color="#13ce66">
                    </el-switch>
            </span>
        </p>
        <table class="flat-table">
            <thead>
            <th>{{ _('equipment') }}</th>
            <th>{{ _('measure') }}</th>
            <th>{{ _('type') }}</th>
            <th>{{ _('status') }}</th>
            <th>{{ _('creator') }}</th>
            <th style="width: 75px;"><!--Leallitas--></th>
            </thead>
            <tbody>

            <tr v-if="runningJob">
                <td><strong>{{ runningJob.equipment_name }}</strong></td>
                <td><strong>{{ runningJob.measure_name }}</strong></td>
                <td v-if="runningJob.run_type !== 'immediate'">
                    <i class="el-icon-date"></i>
                </td>
                <td v-else>
                    <i class="fas el-icon-fa-hand-pointer"></i>
                </td>
                <td>
                    <i class="spinner running-color fas el-icon-fa-cog"></i>
                </td>
                <td>{{ runningJob.schedule.creator.username }}</td>
                <td>
                    <el-button
                            class="pd-0"
                            type="text"
                            icon="el-icon-close"
                            @click="handleJobKill(runningJob.schedule_id)"
                    ></el-button>
                </td>
            </tr>

            <template v-for="j in pendingJobs">
                <tr>
                    <td>{{ j.equipment_name }}</td>
                    <td>{{ j.measure_name }}</td>
                    <td v-if="j.run_type !== 'immediate'">
                        <i class="el-icon-date"></i>
                    </td>
                    <td v-else>
                        <i class="fas el-icon-fa-hand-pointer"></i>
                    </td>
                    <td>
                        <i class="fas el-icon-fa-hourglass glass-color"></i>
                    </td>
                    <td>{{ j.schedule.creator.username }}</td>
                    <td>
                        <el-button type="text"
                                   class="pd-0"
                                   icon="el-icon-close"
                                   @click="handleJobKill(j.schedule_id)"
                        ></el-button>
                    </td>
                </tr>
            </template>
            </tbody>
        </table>
    </el-card>

</template>

<script>
    import {
        getQueueState,
        killQueueJob,
        pauseOrResumeSchedulesInQueue
    } from '../common/api.js';

    export default {
        props: {
            queueId: Number
        },
        data() {
            return {
                isAdmin: window.current_user.is_admin,
                automaticJobs: true,
                runningJob: null,
                pendingJobs: []
            }
        },
        methods: {
            handleJobKill(scheduleId) {

                killQueueJob(this.queueId, scheduleId).then((response) => {
                    if (response.data.msg_class === 'warning') {
                        this.$notify.warning(response.data.message);
                    } else {
                        this.$notify.success(response.data.message);
                    }
                }).catch((error) => console.error(error));

            },
            toggleAutomaticJobs() {

                pauseOrResumeSchedulesInQueue(
                    this.queueId,
                    this.automaticJobs ? 'resume' : 'pause'
                ).then(response => {
                    this.$notify.success(response.data.message);
                }).catch(error => console.error(error));

            }
        },
        watch: {
            queueId: function (newValue) {
                getQueueState(newValue).then(response => {
                    this.automaticJobs = response.data.automatic_jobs;
                    this.runningJob = response.data.running_job;
                    this.pendingJobs = response.data.pending_jobs;
                }).catch(error => console.error(error));
                this.$socketIO.on(`process_queue_${newValue}`, (pl) => {

                    if (pl.running_job !== undefined) {
                        this.runningJob = pl.running_job;
                    } else {
                        this.runningJob = null;
                    }

                    if (pl.pending_jobs !== undefined) {
                        this.pendingJobs = pl.pending_jobs;
                    } else {
                        this.pendingJobs = [];
                    }

                    if (pl.automatic_jobs !== undefined) {
                        this.automaticJobs = pl.automatic_jobs;
                    } else {
                        // this.set('automaticJobs', true);
                    }

                });
                console.log(`[QueueWidget${newValue}] attached!`);
            }
        }
    }
</script>

<style scoped>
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

    .flat-table {
        background-color: #f8f8f8;
        width: 100%;
        margin-bottom: 0px;
        border-collapse: collapse;
        border: none;
        border-radius: 3px;
        -webkit-border-radius: 3px;
        -moz-border-radius: 3px;
    }

    .flat-table th {
        background-color: #ffffff;
        border-top: 0;
        font-weight: normal;
        -webkit-font-smoothing: antialiased;
        color: #050505;
        text-shadow: 0 0 1px rgba(0, 0, 0, 0.1);
        font-size: 12px;
        padding: 3px;
        text-align: center;
    }

    .flat-table td {
        box-shadow: inset 0 -1px rgba(255, 255, 255, 0.25),
        inset 0 1px rgba(0, 0, 0, 0.25);
        color: #000000;
        padding: 0.5em 0.5em 0.5em 0.5em;
        font-size: 13px;
        text-align: center;
    }

    .flat-table tr {
        -webkit-transition: background 0.3s, box-shadow 0.3s;
        -moz-transition: background 0.3s, box-shadow 0.3s;
        transition: background 0.3s, box-shadow 0.3s;
    }

    .icons {
        float: right;
    }

    .glass-color {
        color: #00b0ff;
    }

    .running-color {
        color: #5cb85c;
    }
</style>