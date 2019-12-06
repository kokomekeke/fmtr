<template>
    <div>
        <!--
        <el-radio-group
                class="pd-10"
                v-model="windowSize"
                size="small"
        >
            <el-radio-button label="5">5 {{_('minutes')}}</el-radio-button>
            <el-radio-button label="15">15 {{_('minutes')}}</el-radio-button>
            <el-radio-button label="60">1 {{_('hour')}}</el-radio-button>
            <el-radio-button label="240">4 {{_('hour')}}</el-radio-button>
        </el-radio-group>
        <el-row>
            <el-col v-for="queueId in queueIds" :key="queueId" :span="6">
                <ScheduleCol :queue-id="queueId" :window-size="windowSize"/>
            </el-col>
        </el-row>
        -->
        <el-row :gutter="10">
            <el-col v-for="queueId in queueIds" :key="queueId" :span="8">
                <queue-widget :queue-id="queueId"></queue-widget>
            </el-col>
        </el-row>

    </div>
</template>

<script>
    import ScheduleCol from './ScheduleCol.vue';
    import QueueWidget from '../../components/QueueWidget.vue';

    export default {
        name: "SchedulesView",
        components: {QueueWidget, ScheduleCol},
        computed: {
            queueIds: function() {
                return this.$store.state.workstation.queueIds;
            }
        },
        data() {
            return {
                windowSize: 15
            }
        }
    }
</script>

<style scoped>

</style>