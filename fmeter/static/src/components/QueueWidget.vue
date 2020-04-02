<template>
    <el-card v-loading="loading" shadow="never" :body-style="{padding: '0px'}">
        <p class="sgx-blue-header-text" slot="header">

            <el-tooltip
                class="item"
                effect="dark"
                placement="bottom-start"
            >
                <el-tag
                    effect="dark"
                    type="primary"
                    size="mini"
                >{{ queueId }}.</el-tag>
                <div slot="content">
                    <template v-for="e in equipments">{{e.name}}<br></template>
                </div>
            </el-tooltip>
            {{ _('measure queue') }}
            <span class="float-right">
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
                <tr>
                    <th>{{ _('equipment') }}</th>
                    <th>{{ _('measure') }}</th>
                    <th>{{ _('type') }}</th>
                    <th>{{ _('status') }}</th>
                    <th>{{ _('creator') }}</th>
                    <th style="width: 75px;"><!--Leallitas--></th>
                </tr>
            </thead>
            <tbody>

            <tr v-if="runningJob">
                <td><strong>{{ runningJob.equipment_name }}</strong></td>
                <td><strong>{{ runningJob.measure_name }}</strong></td>
                <td v-if="runningJob.run_type !== 'immediate'">
                    <i class="el-icon-date"/>
                </td>
                <td v-else><i class="fas el-icon-fa-hand-pointer"/></td>
                <td><i class="spinner running-color fas el-icon-fa-cog"/></td>
                <td>
                    <span v-if="runningJob.schedule.creator">
                        {{ runningJob.schedule.creator.username }}
                    </span>
                </td>
                <td>
                    <el-button
                            class="pd-rm"
                            type="text"
                            icon="el-icon-close"
                            @click="handleJobKill(runningJob.schedule_id)"
                    />
                </td>
            </tr>

            <template v-for="j in pendingJobs">
                <tr>
                    <td>{{ j.equipment_name }}</td>
                    <td>{{ j.measure_name }}</td>
                    <td v-if="j.run_type !== 'immediate'">
                        <i class="el-icon-date"/>
                    </td>
                    <td v-else>
                        <i class="fas el-icon-fa-hand-pointer"/>
                    </td>
                    <td>
                        <i class="fas el-icon-fa-hourglass glass-color"/>
                    </td>
                    <td>
                        <span v-if="j.schedule.creator">
                            {{ j.schedule.creator.username }}
                        </span>
                    </td>
                    <td>
                        <el-button
                                type="text"
                                class="pd-rm"
                                icon="el-icon-close"
                                @click="handleJobKill(j.schedule_id)"
                        />
                    </td>
                </tr>
            </template>
            </tbody>
        </table>
        <div v-if="automaticJobs">
            <el-divider content-position="left">{{_('Schedules')}}
                <el-radio-group
                        class="pd-10 radio-btn-row"
                        v-model="windowSize"
                >
                    <el-radio-button size="mini" label="5">5 {{_('minutes')}}</el-radio-button>
                    <el-radio-button size="mini" label="15">15 {{_('minutes')}}</el-radio-button>
                    <el-radio-button size="mini" label="60">1 {{_('hour')}}</el-radio-button>
                    <el-radio-button size="mini" label="240">4 {{_('hour')}}</el-radio-button>
                </el-radio-group>
            </el-divider>
            <el-timeline :reverse="true" class="pd-mini">
                <el-timeline-item
                        v-for="i in schedules.items"
                        :key="i.id"
                        :timestamp="i.next_run_time"
                        placement="top"
                >
                    <el-card class="tl-item" shadow="never" :body-style="{padding: '4px'}">
                        <div class="tl-header">
                            {{ i.measure_name }} <small>{{ i.equipment_name }}</small>
                        </div>
                        <p>
                            {{i.start_date}} <i class="fas el-icon-fa-arrow-right"/> {{i.end_date}}
                            <i v-if="i.type === 'infinite'" class="fas el-icon-fa-infinity"/>
                        </p>
                        <el-tag size="mini" effect="plain">
                            <i class="el-icon-user-solid"/>
                            <span v-if="i.creator">
                             {{ i.creator.username }}
                            </span>
                            <small>{{ i.created_at }}</small>
                        </el-tag>
                        <el-tag size="mini" effect="plain">
                            <i class="el-icon-timer"/> {{ i.measure_time }} {{ _('seconds') }}
                        </el-tag>
                        <el-tag size="mini" effect="plain">
                            <i v-if="i.type === 'infinite'" class="fas el-icon-fa-infinity"/> {{ i.type_translated }} {{
                            i.type_meta_text }}
                        </el-tag>
                    </el-card>
                </el-timeline-item>
            </el-timeline>
        </div>
        <!--<pre>{{schedules}}</pre>-->
    </el-card>

</template>

<script>
    import {
        getQueueState,
        killQueueJob,
        pauseOrResumeSchedulesInQueue,
        getSchedulesByQueueId
    } from '../common/api.js';
    import {playMeasureStartedTone} from '../common/utils.js';

    export default {
        props: {
            queueId: Number
        },
        data() {
            return {
                equipments: [],
                popover: false,
                isAdmin: window.current_user.is_admin,
                loading: false,
                automaticJobs: true,
                runningJob: null,
                pendingJobs: [],
                windowSize: 5,
                schedules: {
                    items: [],
                    totalCount: 0,
                    page: 0
                }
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

                pauseOrResumeSchedulesInQueue(this.queueId).then(response => {
                    this.$notify.success(response.data.message);
                }).catch(error => console.error(error));

            },
            onSocketMessage(p) {
                if (p.running_job !== undefined) {
                    this.runningJob = p.running_job;
                } else {
                    this.runningJob = null;
                }

                if (p.pending_jobs !== undefined) {
                    this.pendingJobs = p.pending_jobs;
                } else {
                    this.pendingJobs = [];
                }

                if (p.automatic_jobs !== undefined) {
                    this.automaticJobs = p.automatic_jobs;
                }
            }
        },
        watch: {
            runningJob: function(newValue, oldValue) {
                if (oldValue == null && newValue) {
                    playMeasureStartedTone();
                }
            },
            queueId: {
                handler(newValue, OldValue) {
                    /* Unsubscribe from previous QueueId then attach to the new */
                    this.$socketIO.off(`process_queue_${OldValue}`, this.onSocketMessage);
                    this.$socketIO.on(`process_queue_${newValue}`, this.onSocketMessage);

                    this.loading = true;
                    getQueueState(newValue).then(response => {
                        this.equipments = response.data.equipments;
                        this.automaticJobs = response.data.automatic_jobs;
                        this.runningJob = response.data.running_job;
                        this.pendingJobs = response.data.pending_jobs;
                        this.loading = false;
                    }).catch(error => console.error(error));

                    getSchedulesByQueueId(newValue, this.windowSize).then(response => {
                        this.schedules.items = response.data.items;
                        this.schedules.page = response.data.page;
                        this.schedules.totalCount = response.data.total_count;
                    }).catch(error => console.log(error));


                    console.log(`[QueueWidget${newValue}] attached!`);
                },
                immediate: true
            },
            windowSize: function () {
                getSchedulesByQueueId(this.queueId, this.windowSize).then(response => {
                    this.schedules.items = response.data.items;
                    this.schedules.page = response.data.page;
                    this.schedules.totalCount = response.data.total_count;
                }).catch(error => console.log(error));
            }

        }
    }
</script>

<style scoped type="scss">

    .glass-color { color: #00b0ff; }
    .running-color { color: rgb(19, 206, 102); }

    .radio-btn-row ::v-deep .el-radio-button__inner {
        padding-top: 2px !important;
        padding-bottom: 2px !important;
    }

</style>