<template>
    <el-row id="menu-row">
        <el-col :span="3">
            <div class="fmeter-logo sgx-font">
                <a class="fmeter-text" :href="homeUrl">FMeter</a>
                <div>{{ workstationName }}</div>
            </div>
        </el-col>
        <el-col :span="17">
            <el-menu mode="horizontal">
                <el-menu-item class="nav-text" @click="nav('/schedules')">{{_('Schedules')}}</el-menu-item>
                <el-submenu index="2">
                    <template slot="title">
                        <span class="nav-text">{{_('Measures')}}</span>
                    </template>
                    <el-menu-item v-for="item in parsedEquipments"
                                  :key="item.id"
                                  @click="nav(`/measurements/${item.slug}`)"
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
        props: ['workstationName', 'homeUrl', 'equipments'],
        components: {SystemClock, LoggedInUsers, EventLogView, SettingsView},
        computed: {
            ...mapState({
                username: state => state.user.name
            })
        },

        data() {
            return {
                parsedEquipments: JSON.parse(this.equipments),
                activeIndex: '1',
                activeIndex2: '1',
                currentUser: window.current_user
            };
        },
        methods: {
            nav(url) {
                window.location.href = url;
            },
            logout() {
            },
            openEventLogView() {
                this.$refs.eventLogView.open();
            },
            openSettingsView() {
                this.$refs.settingsView.open();
            }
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