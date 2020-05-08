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

            <pre>
                {{service.queue}}
            </pre>
        </el-row>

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