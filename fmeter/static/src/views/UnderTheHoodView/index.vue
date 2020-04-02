<template>
    <div>
        <h4 slot="title" class="sgx-blue-dotmatrix-title">{{ _('Under the hood') }}</h4>
        <el-tabs v-model="activeTab" tab-position="left">

            <el-tab-pane :label="_('log files')" name="log_files">
                <log-files-view/>
            </el-tab-pane>

            <el-tab-pane :label="_('database')" name="database">
                <pre>{{db}}</pre>
            </el-tab-pane>

        </el-tabs>
    </div>
</template>

<script>
    import QuickEdit from './../../components/QuickEdit.vue';
    import LogFilesView from './LogFilesView/index.vue';
	import {getWorkstationInfo} from '../../common/api.js';

    export default {
        components: {QuickEdit, LogFilesView},
        data() {
            return {
                activeTab: 'log_files',
                db: {}
            }
        },
        mounted() {

            getWorkstationInfo().then(response => {
                this.db = response.data.db;
            }).catch(error => console.error(error));

        }
    }
</script>

<style scoped>

</style>