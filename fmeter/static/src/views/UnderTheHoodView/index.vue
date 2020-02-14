<template>
    <div>
        <h4 slot="title" class="sgx-blue-dotmatrix-title">{{ _('Under the hood') }}</h4>
        <el-tabs v-model="activeTab" tab-position="left">
            <el-tab-pane :label="_('database')" name="database">
            </el-tab-pane>
        </el-tabs>
    </div>
</template>

<script>
    import QuickEdit from './../../components/QuickEdit.vue';

    export default {
        components: {QuickEdit},
        data() {
            return {
                activeTab: 'database'
            }
        },
        mounted() {
        }
    }
</script>

<style scoped>

</style>