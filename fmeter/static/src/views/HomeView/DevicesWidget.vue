<template>
    <el-card v-loading="loading">
        <p class="sgx-blue-header-text" slot="header">{{ _('devices') }}</p>
        <el-row v-for="device in devices" :key="device.address">
            <el-col :span="4">
                <!--<el-tag v-if="device.state === -1" effect="dark" size="mini" type="primary">SIM</el-tag>-->
                <status-indicator :status="computeStatus(device.state)" pulse/>
            </el-col>
            <el-col :span="20">
                <el-row><strong>{{ device.name }}</strong></el-row>
                <el-row><small><strong>{{ device.type }}</strong> {{ device.address }}</small></el-row>
            </el-col>
        </el-row>
    </el-card>
</template>

<script>
    import { StatusIndicator } from 'vue-status-indicator';
    import {getDevices} from '../../common/api.js';

    export default {
        components: {
            StatusIndicator
        },
        data() {
            return {
                devices: [],
                loading: false
            }
        },
        mounted() {
            this.loading = true;
            getDevices().then(response => {
                this.devices = response.data;
                this.loading = false;
            }).catch(error => console.error(error));

            this.$socketIO.on('is_working', payload => {
                this.devices = payload.devices;
            });
            console.log('[DevicesWidget] mounted');
        },methods: {
            computeStatus(state) {
                if (state === 1) return 'positive';
                if (state === -1) return 'negative';
            }
        }

    }
</script>

<style scoped>

</style>