<template>
    <el-drawer
            :visible.sync="drawer"
            :withHeader="false"
            :show-close="false"
            size="25%"
            id="drawer"
    >
        <event-log-list/>
        <services-widget/>
    </el-drawer>
</template>

<script>
    import ServicesWidget from '../../views/HomeView/ServicesWidget/index.vue';
    import EventLogList from './EventLogList.vue';

    export default {
        name: "Drawer",
        components: {ServicesWidget, EventLogList},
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
    #drawer * {
        padding-bottom: 1rem;
    }
</style>