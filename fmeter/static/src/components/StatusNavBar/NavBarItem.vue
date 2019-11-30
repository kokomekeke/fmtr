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
                        :icon="equipment.audio ? 'fas el-icon-fa-volume-up':'fas el-icon-fa-volume-mute'"
                        @click="toggleMute"
                ></el-button>
        </td>
    </el-tooltip>
</template>

<script>
    import {toggleAudio} from '../../common/api.js';

    export default {
        props: ['equipment'],
        methods: {
            toggleMute() {
                toggleAudio(this.equipment.slug);
            },
            navigate(slug) {
                window.location.href = `/#/measurements/${slug}`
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
        }
    }
</script>

<style scoped>
    .spinner {
        -webkit-animation-name: spin;
        -webkit-animation-duration: 4000ms;
        -webkit-animation-iteration-count: infinite;
        -webkit-animation-timing-function: linear;
        -moz-animation-name: spin;
        -moz-animation-duration: 4000ms;
        -moz-animation-iteration-count: infinite;
        -moz-animation-timing-function: linear;
        -ms-animation-name: spin;
        -ms-animation-duration: 4000ms;
        -ms-animation-iteration-count: infinite;
        -ms-animation-timing-function: linear;

        animation-name: spin;
        animation-duration: 4000ms;
        animation-iteration-count: infinite;
        animation-timing-function: linear;
    }

    @-moz-keyframes spin {
        from {
            -moz-transform: rotate(0deg);
        }
        to {
            -moz-transform: rotate(360deg);
        }
    }

    @-webkit-keyframes spin {
        from {
            -webkit-transform: rotate(0deg);
        }
        to {
            -webkit-transform: rotate(360deg);
        }
    }

    @keyframes spin {
        from {
            transform: rotate(0deg);
        }
        to {
            transform: rotate(360deg);
        }
    }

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