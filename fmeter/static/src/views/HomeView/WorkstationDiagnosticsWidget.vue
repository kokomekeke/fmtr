<template>
    <el-card v-loading="loading">
        <div slot="header">
            <p class="sgx-blue-header-text">{{ _('host diagnostics') }}</p>
        </div>

        <el-row :gutter="15">
            <el-col :span="10">
                <p>{{_('processor')}} <small>( {{cpu.load_freq}} Ghz )</small></p>
                <el-progress
                        :percentage="cpu.load_percent"
                        :color="customColorMethod"
                ></el-progress>

                <p class="pdt-16">{{_('memory')}} <small>( {{memory.used}} / {{memory.total}} GB )</small></p>
                <el-progress
                        :percentage="memory.percent"
                        :color="customColorMethod"
                ></el-progress>

                <p class="pdt-16">{{_('system')}}</p>
                <div>
                    <ul>
                        <li><strong>OS: </strong>{{os.type}}</li>
                        <li><strong>{{_('version')}}: </strong>{{os.version}}</li>
                        <li><strong>{{_('name')}}: </strong>{{os.name}}</li>
                        <li><strong>{{_('uptime')}}: </strong>{{os.uptime}}</li>
                        <li><strong>{{_('startup')}}: </strong>{{os.running_since}}</li>
                    </ul>
                </div>
                <p class="pdt-16">{{_('database')}} {{_('connections')}} <small>{{db.pool_usage}}</small></p>
            </el-col>
            <el-col :span="14">
                <p>{{_('drives')}}</p>
                <el-row v-for="disk in disks" key="mountpoint">
                    <small>
                        <span>{{disk.device}} ({{disk.fs_type}})</span><br>
                        <span>{{disk.mountpoint}} ( {{disk.used}} / {{disk.total}} )</span>
                    </small>
                    <el-progress
                            :percentage="disk.usage_percent"
                            :color="customColorMethod"
                    ></el-progress>
                </el-row>
            </el-col>
        </el-row>
    </el-card>
</template>

<script>
    import {getWorkstationInfo} from '../../common/api.js';

    export default {
        data() {
            return {
                cpu: {
                    core_count: 0,
                    load_freq: 0,
                    load_percent: 0
                },
                os: {
                    name: "",
                    running_since: "",
                    type: "",
                    uptime: "",
                    version: ""
                },
                db: {
                    pool_usage: "27 / 810",
                },
                memory: {
                    percent: 0.0,
                    total: 0,
                    used: 0
                },
                disks: [],
                loading: false
            }
        },
        mounted() {
            this.loading = true;
            getWorkstationInfo().then(response => {
                this.cpu = response.data.cpu;
                this.memory = response.data.memory;
                this.disks = response.data.disks;
                this.os = response.data.os;
                this.db = response.data.db;
                this.loading = false;
            }).catch(error => console.error(error));

            this.$socketIO.on('host_diagnostics', (payload) => {
                this.cpu = payload.cpu;
                this.memory = payload.memory;
                this.disks = payload.disks;
                this.os = payload.os;
                this.db = payload.db;
            });

            console.log(`[WorkstationDiagnosticsWidget] mounted`);
        },
        methods: {
            customColorMethod(percentage) {
                if (percentage < 30) {
                    return '#67c23a';
                } else if (percentage < 70) {
                    return '#e6a23c';
                } else {
                    return '#e60800';
                }
            }
        }
    }
</script>

<style scoped>
    p {
        text-transform: uppercase;
    }
</style>