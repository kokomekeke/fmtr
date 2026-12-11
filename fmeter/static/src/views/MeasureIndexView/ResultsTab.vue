<template>
    <div>
        <el-pagination
                :current-page.sync="page"
                :page-sizes="[1, 10, 25, 50]"
                :page-size.sync="perPage"
                :total="totalCount"
                layout="total, sizes, prev, pager, next, jumper"
        ></el-pagination>
        <el-table
                :data="results"
                :show-header="false"
                size="mini"
                v-loading="loading"
        >
            <el-table-column>
                <template slot-scope="s">
                    <div @click="openMeasureRun(s.row.id)">{{formatTimeStamp(s.row.start_at)}}</div>
                </template>
            </el-table-column>
            <el-table-column align="right">
                <template slot-scope="s">
                    <el-button type="danger" icon="el-icon-delete" circle size="mini"></el-button>
                </template>
            </el-table-column>
        </el-table>
    </div>
</template>

<script>
    import {getResults} from '../../common/api.js';
    import moment from "moment";
    import {openInNewTab} from "../../common/utils";

    export default {
        props: ['equipment', 'measureId', 'begin', 'end'],
        data() {
            return {
                page: 1,
                perPage: 10,
                totalCount: 0,
                results: [],
                loading: false
            }
        },
        mounted() {
            if (this.measureId) {
                this.restoreStoredPagination();
            }
            this.fetchResults();

            window.addEventListener('current_meas_state_changed', (event) => {
                this.fetchResults();
                console.log(`[ResultTab${this.measureId}] updating for new results`);
            });
        },
        watch: {
            page(newVal) {
                if (this.measureId) {
                    localStorage.setItem(`resultsTab_page_${this.measureId}`, newVal);
                }
                this.fetchResults();
            },
            perPage(newVal) {
                if (this.measureId) {
                    localStorage.setItem(`resultsTab_perPage_${this.measureId}`, newVal);
                }
                this.fetchResults();
            },
            measureId(newVal) {
                this.restoreStoredPagination();
                this.fetchResults();
            }
        },
        methods: {
            restoreStoredPagination() {
                if (!this.measureId) return;

                const storedPage = localStorage.getItem(`resultsTab_page_${this.measureId}`);
                const storedPerPage = localStorage.getItem(`resultsTab_perPage_${this.measureId}`);

                if (storedPage) this.page = parseInt(storedPage);
                if (storedPerPage) this.perPage = parseInt(storedPerPage);
            },

            openMeasureRun(measureRunId) {
                openInNewTab(`/measurements/${this.equipment.slug}/results/${measureRunId}`);
            },
            formatTimeStamp(str) {
                return moment(str).format('YYYY-MM-DD HH:mm:ss')
            },
            fetchResults() {
                if (!this.measureId) return;

                this.loading = true;
                getResults(
                    this.measureId,
                    this.page,
                    this.perPage,
                    this.formatTimeStamp(this.begin),
                    this.formatTimeStamp(this.end)
                ).then(response => {
                    this.results = response.data.items;
                    this.totalCount = response.data.total_count;
                    this.loading = false;
                }).catch(error => console.error(error));
            }
        }
    }
</script>

<style scoped>

</style>