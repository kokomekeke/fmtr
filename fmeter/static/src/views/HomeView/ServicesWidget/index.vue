<template>
    <el-card :body-style="{padding: '0px'}">
        <p class="sgx-blue-header-text" slot="header">{{ _('services') }}</p>

        <db-cleanup-row v-if="services.db_cleanup" :service="services.db_cleanup"/>
        <db-replication-row v-if="services.db_replication"/>
    </el-card>
</template>

<script>
    import DbCleanupRow from './DbCleanupRow.vue';
    import DbReplicationRow from './DbReplicationRow.vue';

    export default {
        components: {DbReplicationRow, DbCleanupRow},
        computed: {
            services: function () {
                return this.$store.state.workstation.services;
            }
        }
    }
</script>

<style scoped>

</style>