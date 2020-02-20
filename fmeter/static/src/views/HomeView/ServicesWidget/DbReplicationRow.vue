<template>
    <div>
        <el-row class="row">
            <el-col :span="2">
                <i v-if="service.running_job" class="el-icon-s-tools spinner icon"/>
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
                />
            </el-col>
        </el-row>
    </div>
</template>

<script>
    export default {
        computed: {
            isAdmin: function() {
                return this.$store.state.user.isAdmin;
            },
            service: function() {
                return this.$store.state.workstation.services.db_replication;
            }
        }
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