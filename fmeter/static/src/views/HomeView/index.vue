<template>
    <el-row :gutter="10">
        <el-col :span="6" v-if="!$storage">
            <el-row class="mb">
                <el-card shadow="never">
                    <p class="sgx-blue-header-text" slot="header">{{ _('devices') }}</p>
                    <devices-widget/>
                </el-card>
            </el-row>
            <el-row>
                <el-card shadow="never">
                    <p class="sgx-blue-header-text" slot="header">{{ _('instruments') }}</p>
                    <instruments-widget/>
                </el-card>
            </el-row>
        </el-col>
        <el-col :span="9" v-if="!$storage">
            <queue-widget :key="id" :queue-id="id" class="mb" v-for="id in queueIds"/>
        </el-col>
        <el-col :span="9">
            <el-row class="mb">
                <services-widget/>
            </el-row>
            <el-row>
                <el-card shadow="never">
                    <p slot="header" class="sgx-blue-header-text">{{ _('host diagnostics') }}</p>
                    <workstation-diagnostics-widget/>
                </el-card>
            </el-row>
        </el-col>
    </el-row>
</template>

<script>
    import QueueWidget from '../../components/QueueWidget.vue';
    import InstrumentsWidget from '../../components/InstrumentsWidget.vue';
    import DevicesWidget from '../../components/DevicesWidget.vue';
    import ServicesWidget from './ServicesWidget/index.vue';
    import WorkstationDiagnosticsWidget from '../../components/WorkstationDiagnosticsWidget.vue';

    export default {
        components: {
            InstrumentsWidget,
            DevicesWidget,
            ServicesWidget,
            QueueWidget,
            WorkstationDiagnosticsWidget
        },
        computed: {
            queueIds: function () {
                return this.$store.state.workstation.queueIds;
            }
        }
    }
</script>

<style scoped>
    .mb {
        margin-bottom: 10px;
    }
</style>