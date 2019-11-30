<template>
    <div>
        <el-timeline v-if="items.length > 0">
            <el-timeline-item v-for="i in items" :key="i.id" :timestamp="i.next_run_time" placement="top">
                <el-card shadow="never">
                    <h3>
                        {{ i.measure_name }} <small>{{ i.equipment_name }}</small>
                    </h3>
                    <p>{{ i.type_translated }} {{ i.type_meta_text }}</p>
                    <p>{{i.start_date}} <i class="fas el-icon-fa-arrow-right"></i> {{i.end_date}}
                        <i v-if="i.type === 'infinite'" class="fas el-icon-fa-infinity"></i></p>
                    <p>{{ _('Length of measure') }}: {{ i.measure_time }} {{ _('seconds') }}</p>
                    <el-tag size="mini" effect="dark">
                        <i class="el-icon-user-solid"></i> {{ i.creator.username }}
                    </el-tag>
                    <small>{{ i.created_at }}</small>
                </el-card>
            </el-timeline-item>
        </el-timeline>
        <div v-else><p>{{_('no upcoming schedules')}}</p></div>
    </div>
</template>

<script>
    export default {
        name: "Col",
        props: ['queueId', 'windowSize'],
        data() {
            return {
                items: [],
                page: 0,
                totalCount: 0
            }
        },
        methods: {
            calculateIcon(type) {
                if (type === 'infinite') return "fas el-icon-fa-infinity";
                return "";
            }
        },
        watch: {
            windowSize: function (newValue) {
                this.$axios.get(`/api/queues/${this.queueId}/schedules?window_size=${newValue}`)
                .then(response => {
                    this.items = response.data.items;
                    this.page = response.data.page;
                    this.totalCount = response.data.total_count;
                })
                .catch(error => console.log(error));
            }
        }
    }
</script>

<style scoped>

</style>