<template>
    <div v-if="equipment" v-loading.fullscreen.lock="loading">
        <el-row type="flex">
            <el-col><h3 class="measure-title">
                {{equipment.name}}
                <dev-drawer>
                    <h4>Equipment model</h4>
                    <pre>{{equipment}}</pre>
                </dev-drawer>
            </h3></el-col>
            <el-col>
                <el-button
                        class="float-right"
                        v-if="hasRightToCreateMeasure"
                        @click="onNewMeasure"
                        type="primary"
                        size="small"
                        icon="el-icon-plus"
                >{{_('New measure')}}</el-button>
            </el-col>
        </el-row>
        <el-row :gutter="10">
            <el-col v-if="!storage" :span="10">
                <chart-card :equipment="equipment"/>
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
    import ChartCard from './ChartCard.vue';
    import MeasureTable from './MeasureTable.vue';
    import UserGuide from '../UserGuide.vue';

    import moment from 'moment';
    import {openInNewTab} from '../../common/utils.js';


    export default {
        name: 'MeasureIndexView',
        components: {
            ChartCard,
            DateTimeRangePicker,
            QueueWidget,
            MeasureTable,
            UserGuide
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
                    this.equipment.handlerName = response.data.handlerName;

                    document.title = `${this.equipment.name} — FMeter`;

                    this.loading = false;
                }).catch(error => console.error(error));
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

    .margin-left-10 {
        margin-left: 10px;
    }

    .mg-5 {
        margin: 5px;
    }
</style>