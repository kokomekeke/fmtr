<template>
    <el-row v-if="state">
        <el-divider content-position="left">
            <strong>
                {{state.name}}
                <dev-drawer><pre>{{state}}</pre></dev-drawer>
            </strong>
            <el-switch
                v-model="enabled"
                class="switch"
                active-color="#13ce66"
            />
        </el-divider>
        <el-row>
            <el-col :span="6">{{_('delete older than')}}</el-col>
            <el-col :span="18"><quick-edit v-model="deleteOlderThan"/></el-col>
        </el-row>
    </el-row>
</template>

<script>
    import QuickEdit from '../../../components/QuickEdit.vue';

    export default {
        name: 'DbCleanup',
        components: {QuickEdit},
        data() {
            return {
                state: null
            }
        },
        computed: {
            deleteOlderThan: {
                get() {
                    return this.state.delete_older_than;
                },
                set(value) {

                    // Do ajax

                    this.state.deleteOlderThan = value;
                }
            },
            enabled: {
                get() {
                    return this.state.enabled;
                },
                set(value) {
                    this.state.enabled = value;
                }
            }
        },
        mounted() {
            this.$axios.get('/api/services/db_cleanup').then(response => {
                this.state = response.data;
            });
        }
    }
</script>

<style scoped>

</style>