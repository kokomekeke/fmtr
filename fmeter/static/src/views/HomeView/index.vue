<template>
    <el-row :gutter="10">
        <el-col v-if="!$storage" :span="6">
            <el-row class="mb"><devices-widget/></el-row>
            <el-row><instruments-widget/></el-row>
        </el-col>
        <el-col v-if="!$storage" :span="9">
            <queue-widget v-for="id in parsedQueueIds" class="mb" :queue-id="id" :key="id"/>
        </el-col>
        <el-col :span="9">
            <el-row class="mb"><services-widget/></el-row>
            <el-row><workstation-diagnostics-widget/></el-row>
        </el-col>
    </el-row>
</template>

<script>
    import QueueWidget from '../../components/QueueWidget.vue';
    import InstrumentsWidget from './InstrumentsWidget.vue';
    import DevicesWidget from './DevicesWidget.vue';
    import ServicesWidget from './ServicesWidget/index.vue';
    import WorkstationDiagnosticsWidget from './WorkstationDiagnosticsWidget.vue';

    export default {
        components: {
            InstrumentsWidget,
            DevicesWidget,
            ServicesWidget,
            QueueWidget,
            WorkstationDiagnosticsWidget
        },
        props: ['queueIds'],
        data() {
            return {
                parsedQueueIds: JSON.parse(this.queueIds)
            }
        }
    }
</script>

<style scoped>
    .mb {
        margin-bottom: 10px;
    }
</style>