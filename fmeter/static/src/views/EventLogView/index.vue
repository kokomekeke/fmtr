<template>
    <div>
    <p>
        <h4 slot="title" class="sgx-blue-dotmatrix-title">{{ _('Event log') }}</h4>

        <el-row type="flex" class="action-row" justify="space-between">
            <el-col :span="6">
                <date-time-range-picker v-model="interval" class="pdb-15"/>
            </el-col>
            <el-col :span="6">
                <el-button-group class="float-right">
                    <el-button size="small" type="primary" icon="el-icon-setting"/>
                    <el-button size="small" type="primary" icon="el-icon-download"/>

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

                </el-button-group>
            </el-col>
        </el-row>
        <el-row justify="end" class="pdb-small">
            <el-col>
                <el-pagination
                        class="float-right pagination"
                        background
                        small
                        @size-change="fetchEventLog"
                        @current-change="fetchEventLog"
                        :current-page.sync="page"
                        :page-sizes="[1, 5, 10, 15, 25, 50, 100]"
                        :page-size.sync="perPage"
                        layout="sizes, prev, pager, next, jumper"
                        :total="totalCount"
                />
            </el-col>
        </el-row>
        <el-row type="flex" :gutter="15">
            <el-col :span="4">
                <event-type-filter
                    v-model="selectedEventTypes"
                    @change="fetchEventLog"
                />
            </el-col>
            <el-col>

                <el-collapse>
                  <el-collapse-item
                      v-for="event in events"
                      :name="event.id"
                      :key="event.id"
                  >
                      <template slot="title">
                          <div class="event-row">

                              <el-tag effect="dark" type="primary">
                                <el-checkbox
                                  v-model="event.approved"
                                  size="medium"
                              ></el-checkbox>
                                  {{event.timestamp}}
                                  <event-log-type-icon :type="event.type"/> {{ _(event.typeAsText) }}
                              </el-tag>
                              <el-tag size="medium" v-if="event.measure" type="info">
                                  <strong>Equipment: </strong> {{ event.equipment }}
                              </el-tag>
                              <el-tag size="medium" v-if="event.measure" type="info">
                                  <strong>Measure: </strong> {{ event.measure }}
                              </el-tag>
                          </div>
                      </template>
                      <div class="event-content">
                          <hr>
                          <strong>{{ _('message') }}: </strong>
                          <div class="messages">{{ event.message }}</div>

                            <el-input
                                  type="textarea"
                                  :autosize="{ minRows: 2, maxRows: 4}"
                                  v-model="event.newMessage"
                            ></el-input>
                            <el-button
                                size="mini"
                                class="padding-top float-right"
                                type="primary"
                                icon="fas el-icon-fa-edit"
                                @click="addMessage(event)"
                            >{{_('note')}}</el-button>


                      </div>
                  </el-collapse-item>
                </el-collapse>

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

    export default {
        name: 'EventLogView',
        components: {
            EventLogTypeIcon,
            EventTypeFilter,
            DateTimeRangePicker
        },
        data() {
            return {
                visible: false,
                truncateDialog: false,
                interval: [today, tommorow],
                page: 1,
                perPage: 15,
                totalCount: 0,
                selectedEventTypes: [],
                events: [],
            }
        },
        methods: {
            open() {
                this.visible = true;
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

            fetchEventLog() {

                const from = moment(this.interval[0]).format('YYYY-MM-DD HH:m:s');
                const to = moment(this.interval[1]).format('YYYY-MM-DD HH:m:s');

                this.$axios.get(`/api/event-log`, {
                    params: {
                        page: this.page,
                        perPage: this.perPage,
                        types: JSON.stringify(this.selectedEventTypes),
                        from: from,
                        to: to
                    }
                }).then(response => {
                    this.events = response.data.items;
                    this.perPage = response.data.perPage;
                    this.totalCount = response.data.totalCount;
                }).catch(error => console.log(error));

            },

            addMessage(event) {

                this.$axios.post(`/api/event-log/${event.id}/add-message`, {
                    new_message: event.newMessage
                }).then(response => {
                    // const index = this.events.findIndex(item => item.id === event.id );
                    event.message = response.data.message;
                    event.newMessage = '';
                }).catch(error => console.error(error));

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
    .pdb-small {
        padding-bottom: 1rem;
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

    .event-content {
        padding: 0 1rem 1rem;
    }

    hr {
        margin-top: 0;
        margin-bottom: 0;
    }

    .messages {
        white-space: pre-wrap;
    }
</style>