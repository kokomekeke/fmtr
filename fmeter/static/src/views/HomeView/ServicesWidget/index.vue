<template>
    <el-card :body-style="{padding: '0px'}">
        <p class="sgx-blue-header-text" slot="header">{{ _('services') }}</p>

        <db-cleanup-row v-if="services.db_cleanup" :service="services.db_cleanup"/>
        <export-row v-if="services.export" :service="services.export"/>
    </el-card>
</template>

<script>
    import DbCleanupRow from './DbCleanupRow.vue';
    import ExportRow from './ExportRow.vue';

    export default {
        components: {DbCleanupRow, ExportRow},
        computed: {
            services: function () {
                return this.$store.state.workstation.services;
            }
        }
    }
</script>

<style scoped>

</style>