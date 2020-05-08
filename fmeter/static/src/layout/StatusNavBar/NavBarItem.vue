<template>
    <el-tooltip :disabled="!equipment.running_measure">
        <div slot="content">
            {{equipment.name.code}} {{equipment.name.detail}}<br>{{equipment.running_measure}}
        </div>
        <td :class="color">
                <div @click="navigate(equipment.slug)" class="equipment-name">{{equipment.name.code}}</div>
                <div @click="navigate(equipment.slug)" class="equipment-detail">{{equipment.name.detail}}</div>
                <div @click="navigate(equipment.slug)" class="running-measure-name display-inline">
                    <i v-if="equipment.is_running" class="spinner fas el-icon-fa-cog"></i>
                    {{ equipment.running_measure }}
                </div>
                <el-button
                        type="text"
                        class="display-inline audio-control"
                        :icon="alertsMuted ? 'fas el-icon-fa-volume-mute':'fas el-icon-fa-volume-up'"
                        @click="alertsMuted = !alertsMuted"
                ></el-button>
        </td>
    </el-tooltip>
</template>

<script>
    import {playMeasureOverTone, playMeasureUnderTone} from '../../common/utils.js';

    export default {
        props: ['equipment'],
        data() {
            return {
                alertsMuted: false
            }
        },
        methods: {
            navigate(slug) {
                window.location.href = `/#/measurements/${slug}`
            },
            processAlerts() {

                if (!this.alertsMuted) {
                    if(this.equipment.alert_level === 'over') {
                        playMeasureOverTone();
                    }
                    if(this.equipment.alert_level === 'under') {
                        playMeasureUnderTone();
                    }
                }

                setTimeout(this.processAlerts, 1000);
            }
        },
        computed: {
            color: function() {
                const al = this.equipment.alert_level;

                if (!al) return 'normal';

                if (al.toLowerCase() === 'normal' && this.equipment.is_running) {
                    return 'normalRunning';
                } else {
                    return al;
                }
            }
        },
        mounted() {
            this.processAlerts();
        }
    }
</script>

<style scoped type="scss">
    .normalRunning {
        background-color: #dff0d8;
    }

    .normalRunning:hover {
        background-color: #d0e9c6;
    }

    .under {
        background-color: #fcf8e3;
    }

    .under:hover {
        background-color: #faf2cc;
    }

    .over {
        background-color: #f2dede;
    }

    .over:hover {
        background-color: #ebcccc;
    }

    .equipment-name {
        font-size: 1.1em;
        font-weight: bold;
        text-align: center;
    }

    .equipment-detail {
        font-size: 0.6em;
        font-weight: bold;
        text-align: center;
    }

    .running-measure-name {
        font-size: 0.6em;
    }

    table td {
        width: auto;
        padding: 5px;
        /* border-right: #050457 solid 1px; */
        position: relative;
    }

    td:hover {
        background-color: rgba(127, 127, 127, 0.2);
        cursor: pointer;
    }

    .audio-control {
        position: absolute;
        bottom: 1rem;
        right: 1rem;
        color: #050457;
        transition: color 250ms;
    }

    .audio-control:hover {
        color: lightblue;
    }
</style>