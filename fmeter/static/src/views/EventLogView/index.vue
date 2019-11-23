<template>
    <div>
        <div class="nav_text" @click="dialogVisible = true">{{ _('Event log') }}</div>
        <el-dialog
                :visible.sync="dialogVisible"
                :append-to-body="true"
                fullscreen
        >
            <h2 slot="title" class="sgx-blue-dotmatrix-title">{{ _('Event log') }}</h2>
            <date-time-range-picker v-model="interval"/>

            <el-table
                    :data="events"
                    :row-class-name="tableRowClassName"
                    :highlight-current-row="false"
                    height="450"
                    size="mini"
                    style="width: 100%">
                <el-table-column type="expand">
                    <template slot-scope="s">
                        <p>{{ s.row.message }}</p>
                        <p>ID: {{ s.row.id }}</p>
                    </template>
                </el-table-column>
                <el-table-column
                        :label="_('timestamp')"
                        prop="timestamp">
                </el-table-column>
                <el-table-column
                        :label="_('type')"
                        width="100">
                    <template slot-scope="s">
                        <i v-if="s.row.type === 1000" class="el-icon-video-play"></i>
                    </template>
                </el-table-column>
                <el-table-column
                        :label="_('type')"
                        prop="type">
                </el-table-column>
                <el-table-column
                        :label="_('message')"
                        prop="message">
                </el-table-column>
            </el-table>
        </el-dialog>
    </div>
</template>

<script>
    import DateTimeRangePicker from '../../components/DateTimeRangePicker.vue';
    import moment from "moment";

    import {today, tommorow} from '../../common/date-time-range-picker-shortcuts.js';

    export default {
        components: {
            DateTimeRangePicker
        },
        data() {
            return {
                interval: [today, tommorow],
                page: 1,
                perPage: 15,
                totalCount: 0,
                events: [],
                dialogVisible: false,
            }
        },
        methods: {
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
                fetch(`/api/eventlog/${this.page}?type=${0}&from=${from}&to=${to}`)
                    .then(response => response.json())
                    .then(json => {

                        this.events = json.items;
                        this.perPage = json.per_page;
                        // this.set('page', json.page);
                        this.totalCount = json.total_count;
                        // setTimeout(this.pollServer.bind(this), this.TIMEOUT);

                    })
                    .catch(error => console.log(error));
            }
        },
        watch: {
            interval: function() {
                this.fetchEventLog();
            }
        },
        mounted() {
            this.fetchEventLog();
        }
    }
</script>

<style>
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