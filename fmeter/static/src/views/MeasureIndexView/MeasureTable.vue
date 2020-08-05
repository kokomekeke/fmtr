<template>
    <div>
        <el-row :gutter="15">
            <el-col :span="12">
                <el-date-picker
                        v-model="interval"
                        style="width: 100%"
                        type="datetimerange"
                        :picker-options="pickerOptions"
                        range-separator="-"
                        :start-placeholder="_('From')"
                        :end-placeholder="_('To') "
                        size="small"
                        @change="fetchMeasures"
                />
            </el-col>
            <el-col :span="12">
                <el-input
                        class="fw"
                        size="mini"
                        v-model="searchText"
                        prefix-icon="el-icon-search"
                        @input="fetchMeasures"
                />
            </el-col>
        </el-row>
        <el-row :gutter="15" style="padding-top: 15px">
            <el-col :span="1">
                <el-checkbox  @change="onSelectAll" class="checkbox-padding"/>
            </el-col>
            <el-col :span="5">
                <!-- Multiple select actions -->
                <el-dropdown @command="handleDropdown" ref="dropdown">
                    <el-button type="primary" size="mini" :disabled="selectedMeasures.length === 0">
                        {{selectedMeasures.length}} / {{totalCount}} | {{_('actions')}} <i class="el-icon-arrow-down"/>
                    </el-button>
                    <el-dropdown-menu slot="dropdown">
                        <el-dropdown-item
                            command="EXPORT"
                            icon="fas el-icon-fa-file-download"
                        >{{_('export selected')}}</el-dropdown-item>

                        <el-dropdown-item
                            command="DELETE"
                            icon="el-icon-delete"
                        >{{_('delete selected')}}</el-dropdown-item>
                    </el-dropdown-menu>
                </el-dropdown>
                <!--/ Multiple select actions -->
            </el-col>
            <el-col :span="18">
                <el-pagination
                    style="float: right"
                    background
                    small
                    @size-change="fetchMeasures"
                    @current-change="fetchMeasures"
                    :current-page.sync="page"
                    :page-sizes="[1, 5, 10, 15, 25, 50, 100]"
                    :page-size.sync="perPage"
                    layout="sizes, prev, pager, next, jumper"
                    :total="totalCount"
                />
            </el-col>
        </el-row>

        <el-table
                ref="table"
                :data="measures"
                @selection-change="onSelectionChange"
                @row-click="onRowClick"
                :row-class-name="calculateRowClass"
                row-key="id"
                :show-header="false"
                size="mini"
                v-loading="loading"
                style="width: 100%;"
        >
            <el-table-column
                    :reserve-selection="true"
                    type="selection"
                    width="55">
            </el-table-column>

            <el-table-column type="expand" class="expanded-table-col">
                <template slot-scope="s">
                    <el-tabs stretch tab-position="left" class="tabs">
                        <el-tab-pane>
                            <span slot="label">
                                <el-tooltip effect="dark" :content="_('results')" placement="right">
                                    <i class="fas el-icon-fa-list"></i>
                                </el-tooltip>
                            </span>
                            <results-tab
                                :equipment="equipment"
                                :measure-id="s.row.id"
                                :begin="interval[0]"
                                :end="interval[1]"
                            />
                        </el-tab-pane>
                        <el-tab-pane>
                            <span slot="label">
                                <el-tooltip effect="dark" :content="_('schedules')" placement="right">
                                    <i class="el-icon-time"></i>
                                </el-tooltip>
                            </span>
                            <schedules-tab :measure-id="s.row.id"/>
                        </el-tab-pane>
                        <el-tab-pane>
                            <span slot="label">
                                <el-tooltip effect="dark" :content="_('configuration')" placement="right">
                                    <i class="el-icon-s-tools"></i>
                                </el-tooltip>
                            </span>
                            <configuration-tab :measure-id="s.row.id"/>
                        </el-tab-pane>
                    </el-tabs>
                </template>
            </el-table-column>
            <el-table-column width="stretch">
                <template
                    slot-scope="s"
                >{{ s.row.name }}</template>
            </el-table-column>
            <el-table-column align="right" column-key="actions">
                <template slot-scope="s">
                    <el-row
                        :gutter="15"
                        class="no-select"
                    >

                        <i v-if="!storage" @click="openEditPage(s.row.id)" class="el-icon-s-tools icon"></i>
                        <i @click="$refs.timeseriesDialog.open(s.row.id)" class="el-icon-time icon"></i>
                        <i v-if="!storage" @click="onRunMeasure(s.row.id)" class="fas el-icon-fa-play-circle icon"></i>

                        <el-popover
                                placement="top"
                                width="160"
                                v-model="s.row.deletePopUpvisible">
                            <p>{{_('Please confirm the deletion of Measure')}}</p>
                            <div style="text-align: right; margin: 0">
                                <el-button size="mini" type="text" @click="s.row.deletePopUpvisible = false">
                                    {{_('CANCEL')}}
                                </el-button>
                                <el-button type="primary" size="mini"
                                           @click="delete([s.row.id])">{{_('OK')}}
                                </el-button>
                            </div>
                            <i
                                slot="reference"
                                :disabled="s.row.can_be_deleted"
                                class="el-icon-delete-solid icon darkred-color"
                            ></i>
                        </el-popover>

                    </el-row>
                </template>
            </el-table-column>
        </el-table>

        <export-dialog
            ref="exportDialog"
            :equipment="equipment"
            :selected-measures="selectedMeasures"
            :from="interval[0]"
            :to="interval[1]"
        />

        <time-series-dialog
            ref="timeseriesDialog"
        />

    </div>
</template>

<script>
    import moment from 'moment';

    import {openInNewTab} from '../../common/utils.js';
    import {
        getMeasures,
        deleteMeasures,
        scheduleMeasureNow
    } from '../../common/api.js';
    import SchedulesTab from './SchedulesTab.vue';
    import ConfigurationTab from './ConfigurationTab.vue';
    import ResultsTab from './ResultsTab.vue';
    import ExportDialog from './ExportDialog.vue';
    import TimeSeriesDialog from '../TimeSeriesView/TimeSeriesDialog.vue';


    export default {
        components: {
            ExportDialog,
            TimeSeriesDialog,
            ResultsTab,
            ConfigurationTab,
            SchedulesTab
        },
        props: ['equipment'],
        data() {
            return {
                getRowKeys(row) {
                    return row.id;
                },
                page: 1,
                perPage: 10,
                totalCount: 0,
                searchText: '',
                selectedMeasures: [],
                measures: [],
                interval: [
                    moment().format('YYYY-MM-DD 00:00:00'),
                    moment().add("days", 1).format('YYYY-MM-DD 00:00:00')
                ],

                loading: false,

                pickerOptions: {
                    firstDayOfWeek: 1,
                    shortcuts: [{
                        text: _('last week'),
                        onClick(picker) {
                            const end = new Date();
                            const start = new Date();
                            start.setTime(start.getTime() - 3600 * 1000 * 24 * 7);
                            picker.$emit('pick', [start, end]);
                        }
                    }, {
                        text: _('last month'),
                        onClick(picker) {
                            const end = new Date();
                            const start = new Date();
                            start.setTime(start.getTime() - 3600 * 1000 * 24 * 30);
                            picker.$emit('pick', [start, end]);
                        }
                    }, {
                        text: _('last 3 months'),
                        onClick(picker) {
                            const end = new Date();
                            const start = new Date();
                            start.setTime(start.getTime() - 3600 * 1000 * 24 * 90);
                            picker.$emit('pick', [start, end]);
                        }
                    }, {
                        text: _('today'),
                        onClick(picker) {
                            picker.$emit('pick', [
                                moment().format('YYYY-MM-DD 00:00:00'),
                                moment().add("days", 1).format('YYYY-MM-DD 00:00:00')
                            ]);
                        }
                    }]
                }
            }
        },
        mounted() {
            this.fetchMeasures();
        },
        watch: {
            equipment(value) { this.fetchMeasures() }
        },
        computed: {
            storage() { return this.$store.state.workstation.isStorage },
            selectedMeasureIds() { return this.selectedMeasures.map(item => item.id) }
        },
        methods: {

            onRowClick(row, cell, event) {
                if (cell.columnKey !== 'actions') this.$refs.table.toggleRowExpansion(row);
            },

            calculateRowClass({row, rowIndex}) {
                if (row.can_be_deleted) return 'row-marked-for-deletion';
                // if (this.selectedMeasures.includes(row.id)) return 'background-color: lightblue;';
                return '';
            },

            openEditPage(measureId) {
                window.location.href = `/measurement/${this.equipment.slug}/edit/${measureId}`;
            },

            onRunMeasure(measureId) {
                scheduleMeasureNow(measureId).then(response => {
                    // this.$notify.success()
                    console.log(`[${this.equipment.slug}] ${measureId} scheduled to run immediately`);
                }).catch(error => console.error(error));
            },

            async fetchMeasures() {

                try {
                    this.loading = true;

                    const response = await getMeasures(
                        this.equipment.slug,
                        this.page,
                        this.perPage,
                        this.searchText
                    );

                    this.measures = response.data.items;
                    this.totalCount = response.data.total_count;
                    this.loading = false;

                } catch (error) {
                    console.error(error);
                }

            },

            onSelectAll() {
                this.$refs.table.toggleAllSelection();
            },

            onSelectionChange(rows) {

                this.selectedMeasures = [];
                if (rows) {
                    rows.forEach(row => {
                        if (row) {
                            this.selectedMeasures.push(row);
                        }
                    });
                }
                console.log(this.selectedMeasures);

            },

            handleDropdown(command) {
                this.$refs.dropdown.hide();

                switch (command) {
                    case 'EXPORT':
                        this.$refs.exportDialog.open();
                        break;
                    case 'DELETE':
                        this.delete(this.selectedMeasureIds);
                        break;
                }
            },

            async delete(measureIds) {

                try {
                    const response = await deleteMeasures(measureIds);
                    this.$notify.success(response.data.message);

                    await this.fetchMeasures();
                } catch (error) {
                    this.$notify.error(error);
                }

            }

        }
    }
</script>

<style>
    .tabs >>> .el-tab-pane {
        margin: 10px;
    }

    .tabs {
        background: #fafafa;
    }

    .checkbox-padding {
        padding-left: 13px;
        padding-top: 5px;
    }

    .icon {
        font-size: 1.6em;
        color: #050457;
        padding-right: 1.2rem;
    }

    .darkred-color {
        color: darkred;
    }

    .icon:hover {
        color: lightblue;
        cursor: pointer;
    }

    .actions-text {
        font-weight: normal;
        color: #606266;
        font-size: 13px;
        line-height: 28px;
        margin-right: 10px;
    }

    .el-table .row-marked-for-deletion {
        background: lightcoral;
        color: darkred;
        font-weight: bold;
    }

</style>