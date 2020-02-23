<template>
    <div>
        <h4 slot="title" class="sgx-blue-dotmatrix-title">{{ _('Under the hood') }}</h4>
        <el-tabs v-model="activeTab" tab-position="left">
            <el-tab-pane :label="_('database')" name="database">
                <pre>{{db}}</pre>
            </el-tab-pane>
        </el-tabs>
    </div>
</template>

<script>
    import QuickEdit from './../../components/QuickEdit.vue';
	import {getWorkstationInfo} from '../../common/api.js';

    export default {
        components: {QuickEdit},
        data() {
            return {
                activeTab: 'database',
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