<template>
    <div>
        <h4 slot="title" class="sgx-blue-dotmatrix-title">{{ _('Schedules') }}</h4>

        <date-time-range-picker v-model="interval" class="pdb-15"/>
        <el-pagination
            style="float: right"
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
        <el-row type="flex" :gutter="15">
            <el-col :span="6">
                <event-type-filter v-model="selectedEventTypes" @change="fetchEventLog"/>
                <pre>{{selectedEventTypes}}</pre>
            </el-col>
            <el-col>
                <el-table
                    ref="table"
                    :data="schedules"
                    :row-class-name="tableRowClassName"
                    :highlight-current-row="false"
                    height="450"
                    size="mini"
                    style="width: 100%"
                    @row-click="onRowClick"
                >
                    <el-table-column type="expand">
                        <template slot-scope="s">
                            <pre>
                                {{s.row}}
                            </pre>
                        </template>
                    </el-table-column>
                    <el-table-column
                        :label="_('measure name')"
                        prop="timestamp"
                    />
                    <el-table-column
                        :label="_('measure time')"
                        prop="timestamp"
                    />
                    <el-table-column
                        :label="_('start time')"
                        prop="timestamp"
                    />
                    <el-table-column
                        :label="_('end time')"
                        prop="timestamp"
                    />
                    <el-table-column
                        :label="_('run type')"
                        prop="message"
                    />
                    <el-table-column
                        :label="_('actions')"
                        prop="message"
                    >
                        <template slot-scope="scope">
                           <pause-resume-button
                                @click="onPauseResumeButton(scope.row)"
                                v-model="scope.row.status"
                           />

                            <el-popconfirm
                                    :title="_('Are you sure to delete this?')"
                                    @onConfirm="onDelete(scope.row.id)"
                                    :confirm-button-text="_('OK')"
                                    :cancel-button-text="_('CANCEL')"
                            >
                                <el-button
                                    slot="reference"
                                    type="danger"
                                    icon="el-icon-delete"
                                    circle
                                    size="mini"
                                />
                            </el-popconfirm>
                        </template>
                    </el-table-column>
                </el-table>
            </el-col>
        </el-row>

    </div>
</template>

<script>
    import DateTimeRangePicker from '../../components/DateTimeRangePicker.vue';
    import PauseResumeButton from '../../components/PauseResumeButton.vue';
    import moment from 'moment';

    import {today, tommorow} from '../../common/date-time-range-picker-shortcuts.js';
    import EventTypeFilter from '../EventLogView/EventTypeFilter.vue';

    export default {
        components: {
            EventTypeFilter,
            DateTimeRangePicker,
            PauseResumeButton
        },
        data() {
            return {
                visible: false,
                interval: [today, tommorow],
                page: 1,
                perPage: 15,
                totalCount: 0,
                selectedEventTypes: [],
                schedules: [],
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
                        this.schedules = response.data.items;
                        this.perPage = response.data.perPage;
                        this.totalCount = response.data.totalCount;
                }).catch(error => console.log(error));

            },

            onDelete(id) {
				// Call API
                this.$axios.delete(`/schedule/${id}`).then(response => {
                    this.$message({
                        type: 'success',
                        message: response.data.message
                    });
                    this.reset();
                }).catch(error => console.error(error));

			},
			onPauseResumeButton(schedule) {
				this.$axios.get(`/api/schedules/${schedule.id}/${schedule.status ? 'resume' : 'pause'}`).then(response => {
				    schedule.status = response.data.status;
					this.$message({
						type: 'success',
						message: response.data.message
					});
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

<style>
    .pdb-15 {
        padding-bottom: 15px;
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
</style>