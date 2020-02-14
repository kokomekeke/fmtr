<template>
    <div>
        <el-drawer
                :visible.sync="drawer"
                :withHeader="false"
                :show-close="false"
                size="25%"
        >
            <services-widget/>
        </el-drawer>
    </div>
</template>

<script>
    import ServicesWidget from '../views/HomeView/ServicesWidget/index.vue';

    export default {
        name: "Drawer",
        components: {ServicesWidget},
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