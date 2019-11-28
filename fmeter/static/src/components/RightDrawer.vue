<template>
    <div>
        <el-drawer
                :visible.sync="rightDrawer"
                :with-header="false"
                :show-close="false"
                direction="rtl"
                size="60%"
        >
            <el-tabs stretch class="pd-10">
                <el-tab-pane :label="_('Schedules')">

                    <h4 class="sgx-blue-dotmatrix-title">{{ _('Schedules') }}</h4>
                    <el-row>
                        <el-col :span="6">
                            <schedules-view/>
                        </el-col>
                        <el-col :span="6">
                            <schedules-view/>
                        </el-col>
                        <el-col :span="6">
                            <schedules-view/>
                        </el-col>
                        <el-col :span="6">
                            <schedules-view/>
                        </el-col>
                    </el-row>

                </el-tab-pane>
                <el-tab-pane :label="_('Event log')">
                    <event-log-view/>
                </el-tab-pane>
                <el-tab-pane :label="`${_('devices')} ${_('and')} ${_('instruments')}`">
                    <el-row gutter="15">
                        <el-col :span="12" class="pd-10">
                            <devices-widget/>
                        </el-col>
                        <el-col :span="12" class="pd-10">
                            <instruments-widget/>
                        </el-col>
                    </el-row>
                </el-tab-pane>
            </el-tabs>
        </el-drawer>
    </div>
</template>

<script>
    import EventLogView from './../views/EventLogView/index.vue';
    import SchedulesView from './../views/SchedulesView.vue';
    import DevicesWidget from '../views/HomeView/DevicesWidget.vue';
    import InstrumentsWidget from '../views/HomeView/InstrumentsWidget.vue';

    export default {
        name: "RightDrawer",
        components: {EventLogView, SchedulesView, DevicesWidget, InstrumentsWidget},
        computed: {
            rightDrawer: {
                get() {
                    return this.$store.state.layout.rightDrawer;
                },
                set(value) {
                    this.$store.dispatch('setRightDrawer', value);
                }
            }
        }
    }
</script>

<style scoped>

</style>