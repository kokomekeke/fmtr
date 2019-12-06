<template>
    <el-card>
        <span slot="header" class="sgx-blue-header-text">{{_('services')}}</span>
        <db-cleanup></db-cleanup>
    </el-card>
</template>

<script>
    import DbCleanup from './DbCleanup.vue';
    export default {
        name: "Services",
        components: {DbCleanup}
    }
</script>

<style scoped>

</style>