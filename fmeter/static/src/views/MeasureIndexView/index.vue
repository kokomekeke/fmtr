<template>
    <div v-if="equipment" v-loading.fullscreen.lock="loading">
        <el-row>
            <el-col :span="22"><h3 class="measure-title">{{equipment.name}}</h3></el-col>
            <el-col :span="2">
                <el-button
                        v-if="hasRightToCreateMeasure"
                        @click="onNewMeasure"
                        type="primary"
                        size="small"
                        icon="el-icon-plus"
                >{{_('New measure')}}
                </el-button>
            </el-col>
        </el-row>
        <el-row :gutter="10">
            <el-col v-if="!storage" :span="10">
                <el-card ref="chartCard" shadow="always">
                    <p class="sgx-blue-header-text" slot="header">{{_('running measure') }}</p>
                    <canvas
                            ref="chart"
                            width="500"
                            height="300">
                    </canvas>
                </el-card>
                <div class="pd-top-10">
                    <queue-widget :queue-id="equipment.que_id"/>
                </div>
            </el-col>
            <el-col :span="storage ? 24:14">
                <measure-table ref="measureTable" :equipment="equipment"/>
            </el-col>
        </el-row>
    </div>
</template>

<script>
    import DateTimeRangePicker from '../../components/DateTimeRangePicker.vue';
    import QueueWidget from '../../components/QueueWidget.vue';
    import MeasureTable from './MeasureTable.vue';

    import moment from 'moment';
    import {openInNewTab} from '../../common/utils.js';

    export default {
        name: 'MeasureIndexView',
        components: {
            DateTimeRangePicker,
            QueueWidget,
            MeasureTable
        },
        mounted() {
            this.setEquipment(this.$route.params.slug);
        },
        data() {
            return {
                equipment: null,
                loading: false
            }
        },
        computed: {
            storage: function() {
                return this.$store.state.workstation.isStorage;
            },
            hasRightToCreateMeasure: function () {
                /*
                 TODO: current_user.has_role(role='administrator') or current_user.has_equipment_permission(equipment_id=equipment.id) if not storage
                */
                return !this.$storage
            }
        },
        methods: {
            setEquipment(slug) {
                this.loading = true;
                this.$axios.get(`/${slug}/api/equipment`).then(response => {

                    this.equipment = response.data;
                    document.title = `${this.equipment.name} — FMeter`;

                    this.handlerName = response.data.handlerName;

                    if (!this.storage) {

                        /* fethcing the visualization def file under static according to the current eq */
                        let script = document.createElement('script');
                        script.onload = this.createMeasureHandler.bind(this);
                        script.async = true;
                        script.src = `/static/js/measurements/${slug}.js`;
                        document.head.appendChild(script);
                    }

                    this.loading = false;
                }).catch(error => console.error(error));
            },
            createMeasureHandler() {

                if (this.measureHandler) {
                    this.measureHandler.chart.destroy();
                    delete this.MeasureHandler;
                    delete this.measureHandler;
                }

                this.MeasureHandler = getClass(this.handlerName);
                this.measureHandler = new this.MeasureHandler(
                    this.equipment.slug,
                    this.$refs.chart,
                    null,
                    null,
                    this.$socketIO
                );
                this.measureHandler.init();
            },
            onNewMeasure() {
                openInNewTab(`/measurement/${this.equipment.slug}/create`);
            }
        },

        beforeRouteUpdate(to, from, next) {
            this.setEquipment(to.params.slug);
            next();

        }
    }
</script>

<style scoped>
    .if {
        display: inline-flex;
    }

    .fw {
        width: 100%
    }

    .datepicker {
        width: 70%
    }

    .btns {
        width: 20%
    }

    .pd-top-10 {
        padding-top: 10px;
    }

    .mg-5 {
        margin: 5px;
    }
</style>