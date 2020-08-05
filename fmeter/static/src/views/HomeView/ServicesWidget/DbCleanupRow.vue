<template>
    <div>
        <service-row :service="service">

        <span slot="indicator">
            <i v-if="service.running_job" class="el-icon-s-tools spinner icon"/>
            <i v-else class="el-icon-"/>
        </span>

            <div slot="row">
                <el-row>
                    {{_('active')}} {{service.running_job_name}}
                    <el-tooltip id="indicator" placement="bottom" trigger="hover">
                        <div slot="content">
                            <template v-if="service.pending_jobs.length === 0">Nincs aktív feladat</template>
                            <template v-else v-for="job in service.pending_jobs">{{ job }}<br></template>
                        </div>
                        <span>{{_('pending')}} {{service.number_of_pending_jobs}} {{_('qty')}}</span>
                    </el-tooltip>
                </el-row>
            </div>

        </service-row>
        <el-dialog
            :title="service.name"
            :visible.sync="dialogVisible"
        >
            <el-tabs tab-position="left" style="height: 200px;">
                <el-tab-pane>
                    <span slot="label">
                        <el-tooltip effect="dark" :content="_('state')" placement="right">
                            <i class="el-icon-info"></i>
                        </el-tooltip>
                    </span>
                    <ul>
                        <li>
                            <strong>{{_('active')}} {{_('job')}} </strong>
                            {{service.running_job_name}}
                        </li>
                        <li>
                            <strong>{{_('pending')}} {{_('jobs')}}: </strong>
                            {{service.number_of_pending_jobs}} {{_('qty')}}

                            <ul>
                                <li v-for="job in service.pending_jobs">{{job}}</li>
                            </ul>
                        </li>
                    </ul>
                </el-tab-pane>
                <el-tab-pane>
                    <span slot="label">
                        <el-tooltip effect="dark" :content="_('Settings')" placement="right">
                            <i class="el-icon-s-tools"/>
                        </el-tooltip>
                    </span>
                    <el-form>
                        <el-form-item :label="_('delete older than')">
                            <el-input
                                    size="mini"
                                    type="number"
                                    controls-position="right"
                            >
                                <template slot="append">{{_('days')}}</template>
                            </el-input>
                        </el-form-item>
                    </el-form>
                    <el-button size="small" type="primary" icon="fas el-icon-fa-save">{{ _('Save')}}</el-button>
                </el-tab-pane>
            </el-tabs>
        </el-dialog>
    </div>
</template>


<script>
    import {toggleService} from '../../../common/api.js';
    import ServiceRow from '../../../components/ServiceRow.vue';

    export default {
        components: {ServiceRow},
        data() {
            return {
                dialogVisible: false
            }
        },
        computed: {
            isAdmin: function () {
                return this.$store.state.user.isAdmin;
            },
            service: function () {
                return this.$store.state.workstation.services.db_cleanup;
            }
        },
        methods: {
            toggleService() {
                toggleService(this.service.slug).then(response => {
                    this.$notify.success(response.data.message)
                }).catch(error => console.error(error));
            }
        }
    }
</script>

<style scoped>

    .icon {
        padding: 10px;
        font-size: 1.2em;
    }

</style>
