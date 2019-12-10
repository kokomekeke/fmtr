<template>
    <el-dialog
            :visible.sync="visible"
            :before-close="exit"
    >
        <el-steps :active="step">
            <el-step icon="fas el-icon-fa-sliders-h"></el-step>
            <el-step icon="fas el-icon-fa-file-export"></el-step>
        </el-steps>

        <div v-if="step === 1"><!--[ export parameters ]-->

            <el-divider
                    class="uppercase"
                    content-position="left"
            >{{_('selected interval')}}
            </el-divider>
            <p class="center">{{from}} - {{to}}</p>

            <el-row :gutter="15">
                <el-col :span="12">
                    <el-divider
                        class="uppercase"
                        content-position="left"
                    >{{_('selected measures')}}</el-divider>

                    <ul class="list">
                        <li v-for="r in selectedMeasures">{{r.name}}</li>
                    </ul>

                </el-col>
                <el-col :span="12">
                    <el-divider
                        class="uppercase"
                        content-position="left"
                    >{{_('parameters')}}</el-divider>

                    <el-checkbox
                            v-model="parameters.pictures"
                            class="fw" :label="_('generate pictures')"
                    ></el-checkbox>
                    <br>
                    <el-checkbox
                            v-model="parameters.concat"
                            class="fw" :label="_('concat')"
                    ></el-checkbox>
                    <br>
                    <el-checkbox
                            v-model="parameters.includeIntervalInFilename"
                            class="fw" :label="_('include interval in filename')"
                    ></el-checkbox>

                </el-col>
            </el-row>


            <div slot="footer" class="dialog-footer pdt-16">
                <!--<el-button @click="visible = false">{{_('cancel')}}</el-button>-->
                <el-button type="primary" @click="onExport">{{_('export')}}</el-button>
            </div>
        </div>

        <div v-if="step === 2"><!--[ export feedback ]-->
            <el-row class="pdt-16">
                <el-col :span="10">

                    <el-divider
                            class="uppercase"
                            content-position="left"
                    >{{_('workstation diagnostics')}}
                    </el-divider>

                    <div>
                        <p>{{_('processor')}}</p>
                        <el-progress
                                :percentage="cpu.load_percent"
                                :color="customColorMethod"
                        ></el-progress>
                        <p>{{_('memory')}} <small>( {{memory.used}} / {{memory.total}} GB )</small></p>
                        <el-progress
                                :percentage="memory.percent"
                                :color="customColorMethod"
                        ></el-progress>
                    </div>

                    <div v-if="downloadProgress">
                        <el-divider
                                class="uppercase"
                                content-position="left"
                        >{{_('download progress')}}
                        </el-divider>
                        <p>{{downloadProgress.loaded.toFixed(2)}} / {{downloadProgress.total.toFixed(2)}} mb</p>
                        <el-progress
                                :percentage="downloadProgress.percent"
                                color="green"
                        ></el-progress>
                        <a v-if="file" :href="file.url" :download="file.name">{{file.name}}</a>
                    </div>

                </el-col>
                <el-col :span="14">
                    <div class="log-box" ref="log">
                        <template v-for="r in log"><span class="ts">{{r.timeStamp}}</span> {{r.textLog}}<br></template>
                    </div>
                </el-col>
            </el-row>


        </div>

    </el-dialog>
</template>

<script>
    import {formatDateTime} from "../../common/utils";

    export default {
        props: ['equipment', 'selectedMeasures', 'from', 'to'],
        data() {
            return {
                visible: false,
                step: 1,
                finishedExportCount: 0,
                log: [],
                downloadProgress: null,
                file: null,
                parameters: {
                    pictures: false,
                    concat: false,
                    includeIntervalInFilename: true
                },
                cpu: {
                    load_percent: 0
                },
                memory: {
                    percent: 0,
                    total: 0,
                    used: 0
                },
                exporting: false
            }
        },
        mounted() {

            this.$socketIO.on('export_state', payload => {
                console.debug('[ExportDialog]', payload);

                if (payload.finished) this.finishedExportCount += 1;
                if (payload.text_log && payload.timestamp) {
                    this.log.push({
                        timeStamp: payload.timestamp,
                        textLog: payload.text_log
                    });
                    this.$refs.log.scrollTop = this.$refs.log.scrollHeight;
                }
            });

            this.$socketIO.on('host_diagnostics', payload => {
                this.cpu = payload.cpu;
                this.memory = payload.memory;
            });
            
        },
        watch: {
            equipment: {
                handler(nV) {

                    this.parameters = {
                        pictures: false,
                        concat: false,
                        includeIntervalInFilename: true
                    };

                    if(nV.slug === 'narda') this.parameters.concat = true;

                },
                immediate: true,
            }
        },
        computed: {
            selectedMeasureIds: function () {
                let ret = [];
                this.selectedMeasures.map(item => {
                    ret.push(item.id);
                });
                return ret;
            }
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
            },
            open() {
                this.visible = true;
            },
            exit() {
                if(this.exporting) {
                    alert("Export nem szakítható meg!");
                    return
                }

                this.visible = false;
                this.step = 1;
                this.file = null;
                this.finishedExportCount = 0;
                this.log = [];
                this.downloadProgress = null;

                console.log(`[ExportDialog] reset`)
            },
            onExport() {
                this.step = 2;
                this.exporting = true;
                this.$axios.post(`/measurements/${this.equipment.slug}/export_batch`, {
                    from_str: formatDateTime(this.from),
                    to_str: formatDateTime(this.to),
                    generate_images: this.parameters.pictures,
                    concat_measures: this.parameters.concat,
                    filter_to_filename: this.includeIntervalInFilename,
                    checkbox_states: this.selectedMeasureIds,
                }, {
                    responseType: 'blob',
                    onDownloadProgress: e => {
                        this.downloadProgress = {
                            percent: Math.floor((e.loaded * 100) / e.total),
                            loaded: e.loaded / 1000000,
                            total: e.total / 1000000
                        }
                    }
                }).then(response => {
                    this.exporting = false;
                    this.file = {
                        url: window.URL.createObjectURL(new Blob([response.data])),
                        name: response.headers['content-disposition'].split(';')[1].split('=')[1]
                    };

                    /* This 'hack' is used to forward the downloaded blob to the users browser */
                    const aTag = document.createElement('a');
                    aTag.setAttribute('href', this.file.url);
                    aTag.setAttribute('download', this.file.name);
                    document.body.appendChild(aTag);
                    aTag.click();
                    aTag.remove();

                }).catch(error => console.error(error));

            }
        }
    }
</script>

<style scoped type="scss">
    .log-box {
        margin: 15px;
        padding: 15px;
        border-radius: 6px;
        background: black;
        overflow-y: scroll;
        height: 400px;
        color: white;
    }

    .list {
        overflow-y: scroll;
        height: 270px;
        list-style: none;
    }

    .ts {
        color: green;
    }

    .uppercase {
        text-transform: uppercase;
    }

    .center {
        text-align: center;
    }
</style>