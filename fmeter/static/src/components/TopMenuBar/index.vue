<template>
    <el-row id="menu-row">
        <el-col :span="3">
            <div class="fmeter-logo sgx-font">
                <a class="fmeter-text" href="/#/dashboard">FMeter</a>
                <div>{{ workstation.name }}</div>
            </div>
        </el-col>
        <el-col :span="17">
            <el-menu mode="horizontal">
                <el-menu-item class="nav-text" @click="nav('/schedules')">{{_('Schedules')}}</el-menu-item>
                <el-submenu index="2">
                    <template slot="title">
                        <span class="nav-text">{{_('Measures')}}</span>
                    </template>
                    <el-menu-item v-for="item in workstation.equipments"
                                  :key="item.id"
                                  @click="nav(`/#/measurements/${item.slug}`)"
                    >{{item.name}}
                    </el-menu-item>
                </el-submenu>
                <el-menu-item class="nav-text" @click="openEventLogView">{{_('Event log')}}</el-menu-item>
                <el-menu-item class="nav-text" @click="openSettingsView">{{_('Settings')}}</el-menu-item>
                <el-menu-item class="nav-text" @click="logout">
                    {{_('Logout')}}<small>( {{ username }} )</small>
                </el-menu-item>
            </el-menu>
        </el-col>
        <el-col :span="1">
            <logged-in-users class="float-right"/>
        </el-col>
        <el-col :span="3">
            <system-clock class="float-right"/>
        </el-col>

        <!--Floating views-->
        <event-log-view ref="eventLogView"/>
        <settings-view ref="settingsView"/>
    </el-row>
</template>

<script>
    import {mapState} from 'vuex';

    import SystemClock from '../SystemClock.vue';
    import LoggedInUsers from '../LoggedInUsers.vue';
    import EventLogView from '../../views/EventLogView/index.vue';
    import SettingsView from '../../views/SettingsView/index.vue';

    export default {
        name: 'TopMenuBar',
        props: ['workstationName', 'homeUrl'],
        components: {SystemClock, LoggedInUsers, EventLogView, SettingsView},
        computed: {
            ...mapState({
                username: state => state.user.username,
                workstation: state => state.workstation
            })
        },

        data() {
            return {
            }
        },
        methods: {
            nav(url) {
                window.location.href = url;
            },
            openEventLogView() {
                this.$refs.eventLogView.open();
            },
            openSettingsView() {
                this.$refs.settingsView.open();
            },
            logout() {
                window.location.href = '/logout'
            }
        },
        mounted() {
            this.$store.dispatch('getEquipments');
            this.$store.dispatch('getWorkstation');
            this.$store.dispatch('getUser');
        }
    }
</script>

<style scoped>
    #menu-row {
        background-color: white;
        border-bottom: #050457 solid 1px;
    }

    .nav-text {
        text-transform: uppercase;
        color: #777777;
        background-color: transparent;
    }

    .fmeter-logo {
        padding-left: 1.2rem;
    }
</style>