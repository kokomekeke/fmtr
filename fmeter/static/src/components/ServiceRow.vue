<template>
    <div>
        <el-row class="row">
            <el-col :span="2"><slot name="indicator"><!--indicator--></slot></el-col>
            <el-col :span="19">
                <div @click="rowClick">
                    <el-row><strong>{{service.name}}</strong></el-row>
                    <slot name="row"><!--row body slot--></slot>
                </div>
            </el-col>
            <el-col :span="3">
                <el-switch
                    class="switch"
                    v-model="service.enabled"
                    @change="toggleService"
                    :disabled="!isAdmin"
                    active-color="#13ce66"
                />
            </el-col>
        </el-row>
    </div>
</template>

<script>
    import {toggleService} from '../common/api.js';

    export default {
        props: ['service'],
        computed: {
            isAdmin: function() {
                return this.$store.state.user.isAdmin;
            }
        },
        methods: {
            toggleService() {
                toggleService(this.service.slug).then(response => {
                    // this.$notify.success(response.data.message)
                }).catch(error => console.error(error));
            },

            rowClick() {
                this.$emit('row-click');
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

    .switch {
        padding-top: 15px;
    }
</style>