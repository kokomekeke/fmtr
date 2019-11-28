<template>
    <div>
        <h4 slot="title" class="sgx-blue-dotmatrix-title">{{ _('Schedules') }}</h4>
        <el-radio-group
                class="pd-10"
                v-model="schedules.window_size"
                @change="fetchSchedules"
                size="small"
        >
            <el-radio-button label="5">5 {{_('minutes')}}</el-radio-button>
            <el-radio-button label="15">15 {{_('minutes')}}</el-radio-button>
            <el-radio-button label="60">1 {{_('hour')}}</el-radio-button>
            <el-radio-button label="240">4 {{_('hour')}}</el-radio-button>
        </el-radio-group>
        <el-timeline v-if="schedules.items.length > 0">
            <el-timeline-item v-for="i in schedules.items" :key="i.id" :timestamp="i.next_run_time" placement="top">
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
        name: "SchedulesView",
        data() {
            return {

                schedules: {
                    items: [],
                    page: 0,
                    total_count: 0,
                    window_size: 15
                },
            }
        },
        methods: {
            calculateIcon(type) {
                if (type === 'infinite') return "fas el-icon-fa-infinity";
                return "";
            },
            fetchSchedules() {
                fetch(`/api/schedulesV2?window_size=${this.schedules.window_size}`)
                    .then(response => response.json())
                    .then(json => {
                        this.schedules = json;
                    })
                    .catch(error => console.log(error));
            }
        },
        mounted() {
            this.fetchSchedules();
        }
    }
</script>

<style scoped>

</style>