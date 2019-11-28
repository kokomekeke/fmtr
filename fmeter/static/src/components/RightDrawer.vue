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
                    <schedules-view></schedules-view>
                </el-tab-pane>
                <el-tab-pane :label="_('Event log')">
                    <event-log-view></event-log-view>
                </el-tab-pane>
            </el-tabs>
        </el-drawer>
    </div>
</template>

<script>
    import EventLogView from './../views/EventLogView/index.vue';
    import SchedulesView from './../views/SchedulesView.vue';

    export default {
        name: "RightDrawer",
        components: {EventLogView, SchedulesView},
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