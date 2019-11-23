<template>
    <div>
        <el-row class="row">
            <el-col :span="2">
                <i v-if="service.running_job" class="el-icon-s-tools spinner icon"></i>
            </el-col>
            <el-col :span="19" :offset="service.running_job ? 0:2">
                <div @click="dialogVisible = true">
                    <el-row><strong>{{service.name}}</strong></el-row>
                    <el-row>
                        {{_('active')}} {{service.running_job_name}}
                        {{_('pending')}} {{service.number_of_pending_jobs}} {{_('qty')}}
                    </el-row>
                </div>
            </el-col>
            <el-col :span="3">
                <el-switch
                        class="switch"
                        v-model="service.enabled"
                        :disabled="!isAdmin"
                        active-color="#13ce66"
                ></el-switch>
            </el-col>
        </el-row>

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
                            <i class="el-icon-s-tools"></i>
                        </el-tooltip>
                    </span>
                    <el-form>
                    <el-form-item :label="_('delete older than')">
                        <el-input
                            size="mini"
                            type="number"
                            controls-position="right"
                        ><template slot="append">{{_('days')}}</template></el-input>
                    </el-form-item>
                    </el-form>
                    <el-button size="small" type="primary" icon="fas el-icon-fa-save">{{ _('Save')}}</el-button>
                </el-tab-pane>
            </el-tabs>
        </el-dialog>
    </div>
</template>

<script>
    export default {
        props: ['service'],
        data() {
            return {
                isAdmin: window.current_user.is_admin,
                dialogVisible: false
            }
        },
        methods: {}
    }
</script>

<style scoped>
    .row {
        padding-left: 20px;
        padding-right: 20px;
    }

    .row:hover {
        cursor: pointer;
        background-color: #f8f8f8;
    }

    .icon {
        padding: 10px;
        font-size: 1.2em;
    }

    .switch {
        padding-top: 15px;
    }
</style>