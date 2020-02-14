<template>
    <el-card>
        <span slot="header" class="sgx-blue-header-text">{{_('services')}}</span>
        <el-row>
            <el-col :span="12"><db-cleanup/></el-col>
            <el-col :span="12"><db-replication/></el-col>
        </el-row>
    </el-card>
</template>

<script>
    import DbCleanup from './DbCleanup.vue';
    import DbReplication from './DbReplication.vue';
    export default {
        name: "Services",
        components: {DbReplication, DbCleanup}
    }
</script>

<style scoped>

</style>