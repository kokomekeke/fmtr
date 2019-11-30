<template>
    <div>
        <el-drawer
                :visible.sync="drawer"
                :withHeader="false"
                :show-close="false"
                direction="btt"
                size="75%"
        >
            <el-tabs stretch class="pd-10">
                <el-tab-pane :label="_('Schedules')">
                    <schedules-view/>
                </el-tab-pane>
                <el-tab-pane :label="_('Event log')">
                    <event-log-view/>
                </el-tab-pane>
                <el-tab-pane :label="`${_('Services')}`">
                    <el-row :gutter="15">
                        <el-col :span="12" class="pd-10">
                            <devices-widget/>
                        </el-col>
                        <el-col :span="12" class="pd-10">
                            <instruments-widget/>
                        </el-col>
                    </el-row>
                </el-tab-pane>
                <el-tab-pane :label="`${_('Diagnostics')}`">
                    <el-row :gutter="15">
                        <el-col :span="24/3" class="pd-10">
                            <devices-widget/>
                        </el-col>
                        <el-col :span="24/3" class="pd-10">
                            <instruments-widget/>
                        </el-col>
                        <el-col :span="24/3" class="pd-10">
                            <workstation-widget/>
                        </el-col>
                    </el-row>
                </el-tab-pane>
            </el-tabs>
        </el-drawer>
    </div>
</template>

<script>
    import EventLogView from './../views/EventLogView/index.vue';
    import SchedulesView from './../views/SchedulesView/index.vue';
    import DevicesWidget from './DevicesWidget.vue';
    import InstrumentsWidget from './InstrumentsWidget.vue';
    import WorkstationWidget from './WorkstationDiagnosticsWidget.vue';

    export default {
        name: "Drawer",
        components: {EventLogView, SchedulesView, DevicesWidget, InstrumentsWidget, WorkstationWidget},
        computed: {
            drawer: {
                get() {
                    return this.$store.state.layout.drawer;
                },
                set(value) {
                    this.$store.commit('SET_DRAWER', value);
                }
            }
        }
    }
</script>

<style scoped>

</style>