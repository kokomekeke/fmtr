<template>
    <div>
        <h4 slot="title" class="sgx-blue-dotmatrix-title">{{ _('Event log') }}</h4>
        <el-row type="flex" class="action-row" justify="space-between">
            <el-col :span="6">
                <date-time-range-picker v-model="interval" class="pdb-15"/>
            </el-col>
            <el-col :span="6">
                <el-button-group class="float-right">
                    <!--
                    <el-button size="small" type="primary" icon="el-icon-setting"/>-->
                    <el-button
                        @click="exportEventLog"
                        size="small"
                        type="primary"
                        icon="el-icon-download"
                    />
                    <!--
                    <el-button @click="truncateDialog = true" size="small" type="danger" icon="el-icon-delete"/>
                    <el-dialog
                            :title="_('This action flushes EventLog!')"
                            :visible.sync="truncateDialog"
                            width="30%"
                            center
                            :show-close="false"
                    >
                      <span slot="footer" class="dialog-footer">
                        <el-button @click="truncateDialog = false">Cancel</el-button>
                        <el-button
                                icon="el-icon-delete"
                                type="danger"
                                @click="truncateDialog = false"
                        >{{_('truncate')}}</el-button>
                      </span>
                    </el-dialog>
                    -->
                    
                </el-button-group>
            </el-col>
        </el-row>

        <el-row type="flex" :gutter="25">
            <el-col :span="4">
                <event-type-filter
                        v-model="selectedEventTypes"
                        @change="fetchEventLog"
                />
            </el-col>
            <el-col :span="10">
                <el-pagination
                        class="pagination"
                        background
                        small
                        @size-change="fetchEventLog"
                        @current-change="fetchEventLog"
                        :current-page.sync="page"
                        :page-size.sync="perPage"
                        layout="prev, pager, next, jumper"
                        :total="totalCount"
                />
                <el-table
                        ref="singleTable"
                        :data="events"
                        highlight-current-row
                        @current-change="handleCurrentChange"
                        size="mini"
                        :show-header="false"
                >

                    <el-table-column>
                        <template slot-scope="scope">
                            <event-log-type-icon :type="scope.row.type"/>
                            <span class="type-text">{{ _(scope.row.typeAsText) }}</span>
                        </template>
                    </el-table-column>

                    <el-table-column>
                        <template slot-scope="scope">
                            <span class="timestamp">{{scope.row.timestamp}}</span>
                        </template>
                    </el-table-column>

                    <el-table-column>
                        <template slot-scope="scope">
                            <span>{{scope.row.message}}</span>
                        </template>
                    </el-table-column>

                </el-table>
            </el-col>

            <el-col :span="10">
                <el-card v-if="selected" shadow="hover">
                    <h3>
                        {{selected.timestamp}}
                        <dev-drawer><pre>{{selected}}</pre></dev-drawer>
                    </h3>
                    <p>{{_(selected.typeAsText)}}</p>
                    <p>{{ selected.equipment.name }}</p>
                    <p>{{ selected.measure.name }}</p>
                    <traceback
                        v-if="selected.exception_traceback"
                        :event="selected"
                    />

                    <strong>{{ _('message') }}: </strong>
                    <div class="messages">{{ selected.message }}</div>

                    <el-input
                            type="textarea"
                            :autosize="{ minRows: 2, maxRows: 4}"
                            v-model="selected.newMessage"
                    ></el-input>
                    <el-button
                            size="mini"
                            class="margin-top margin-bottom float-right"
                            type="primary"
                            icon="fas el-icon-fa-edit"
                            @click="addMessage(selected)"
                    >{{_('note')}}</el-button>
                </el-card>
            </el-col>

        </el-row>
    </div>
</template>

<script>
    import DateTimeRangePicker from '../../components/DateTimeRangePicker.vue';
    import moment from "moment";

    import {today, tommorow} from '../../common/date-time-range-picker-shortcuts.js';
    import EventTypeFilter from './EventTypeFilter.vue';
    import EventLogTypeIcon from './EventLogTypeIcon.vue';
    import TimelineLabel from './TimelineLabel.vue';
    import Traceback from './Traceback.vue';
    import {virtualLinkTag} from '../../common/utils.js';

    export default {
        name: 'EventLogView',
        components: {
            TimelineLabel,
            EventLogTypeIcon,
            EventTypeFilter,
            DateTimeRangePicker,
            Traceback
        },
        data() {
            return {
                visible: false,
                truncateDialog: false,
                interval: [today, tommorow],
                page: 1,
                perPage: 14,
                totalCount: 0,
                selectedEventTypes: [],
                events: [],
                selected: null
            }
        },
        computed: {
            exportURL: function () {
                const from = moment(this.interval[0]).format('YYYY-MM-DD HH:m:s');
                const to = moment(this.interval[1]).format('YYYY-MM-DD HH:m:s');
                return `/api/event-log/export?types=${JSON.stringify(this.selectedEventTypes)}&from=${from}&to=${to}`;
            }
        },
        methods: {
            exportEventLog() {
                virtualLinkTag(this.exportURL);
            },

            open() {
                this.visible = true;
            },

            handleCurrentChange(val) {
                this.selected = val;
            },

            onRowClick(row, cell, event) {
                this.$refs.table.toggleRowExpansion(row);
            },

            tableRowClassName({row, rowIndex}) {
                if (row.type === 2000) {
                    return 'error-row';
                } else if (row.type === 2001) {
                    return 'warning-row';
                } else if (rowIndex === 3) {
                    return 'success-row';
                }
                return '';
            },

            async fetchEventLog() {

                const from = moment(this.interval[0]).format('YYYY-MM-DD HH:m:s');
                const to = moment(this.interval[1]).format('YYYY-MM-DD HH:m:s');

                try {
                    const response = await this.$axios.get(`/api/event-log`, {
                        params: {
                            page: this.page,
                            perPage: this.perPage,
                            types: JSON.stringify(this.selectedEventTypes),
                            from: from,
                            to: to
                        }
                    });

                    this.events = response.data.items;
                    this.events.map(event => {
                        event.collapsed = true;
                    });
                    this.perPage = response.data.perPage;
                    this.totalCount = response.data.totalCount;
                } catch (e) {
                    console.error(e);
                }

            },

            async addMessage(event) {
                try {
                    const response = await this.$axios.post(`/api/event-log/${event.id}/add-message`, {
                        new_message: event.newMessage
                    });
                    // const index = this.events.findIndex(item => item.id === event.id );
                    event.message = response.data.message;
                    event.newMessage = '';
                } catch(error) {
                    console.error(error);
                }
            }
        },
        watch: {
            interval: function () {
                this.fetchEventLog();
            }
        },
        mounted() {
            this.fetchEventLog();
        }
    }
</script>

<style scoped>
    .margin-top {
        margin-top: 0.5rem;
    }

    .margin-bottom {
        margin-bottom: 1rem;
    }

    .el-table .error-row {
        background: rgba(139, 0, 0, 0.5);
    }

    .el-table .warning-row {
        background: oldlace;
    }

    .el-table > .success-row {
        background: #f0f9eb;
    }

    .action-row {
        padding-bottom: 1rem;
    }

    .event-row {
        padding-left: 1rem;
    }

    .collapse-content >>> .el-collapse-item__wrap {
        padding: 1.5rem;
        background-color: #FAFAFA;
    }

    hr {
        margin-top: 0;
        margin-bottom: 0;
    }

    .messages {
        white-space: pre-wrap;
    }

    ul {
        list-style: none;
    }

    .timeline {
        height: 650px;
        overflow-y: scroll;
    }

    .timeline >>> .el-timeline-item__wrapper {
        padding-top: 5rem;
    }

    .timeline-header {
        padding: 0.8rem;
    }

    .timestamp {
        padding-left: 1.0rem;
        padding-right: 1.0rem;
        /*font-family: font-dotmatrix, monospace;*/
        color:  #050457;
        font-size: 1.1em;
        font-weight: bold;
    }

    .type-text {
        text-transform: uppercase;
        font-size: 1.0em;
    }

</style>