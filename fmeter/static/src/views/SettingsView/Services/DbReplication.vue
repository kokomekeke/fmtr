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
            <el-col :span="6">{{_('replication target')}}</el-col>
            <el-col :span="18"><quick-edit v-model="replicationTarget"/></el-col>
        </el-row>
    </el-row>
</template>

<script>
    import QuickEdit from '../../../components/QuickEdit.vue';
    export default {
        name: 'DbReplication',
        components: {QuickEdit},
        data() {
            return {
                state: null
            }
        },
        computed: {
            replicationTarget: {
                get() {
                    return ''
                },
                set(value) {
                    this.$axios.patch(`/api/services/db_replication/set-dsn`, {
                        newDSN: value
                    }).then(response => {
                        this.$notify.success(response.data.message);
                    }).catch(error => console.error(error));
                }
            }
        },
        mounted() {
            this.$axios.get('/api/services/db_replication').then(response => {
                this.state = response.data;
            }).catch(error => console.error(error));
        }
    }
</script>

<style scoped>

</style>