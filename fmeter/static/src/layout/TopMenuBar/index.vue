<template>
    <el-row type="flex" justify="space-between" style="background-color: #050457;" class="menu-row">
        <el-col :span="3">
            <div class="fmeter-logo sgx-font">
                <a class="fmeter-text" href="/#/dashboard">FMeter</a>
                <div>{{ workstation.name }}</div>
            </div>
        </el-col>
        <el-col :span="16">
            <el-menu mode="horizontal"
                     :text-color="textColor"
                     :background-color="backgroundColor">

                <el-menu-item
                        class="nav-text"
                        @click="$router.push({ path: '/schedules' })"
                >{{_('Schedules')}}</el-menu-item>

                <el-submenu index="2">
                    <template slot="title">
                        <span class="nav-text">{{_('Measures')}}</span>
                    </template>
                    <el-menu-item v-for="item in workstation.equipments"
                                  :key="item.id"
                                  @click="$router.push({ path: `/measurements/${item.slug}` })"
                    >{{item.name}}asd</el-menu-item>
                </el-submenu>

                <el-menu-item class="nav-text" @click="$router.push({ path: `/event-log` })">{{_('Event log')}}</el-menu-item>
                <el-menu-item class="nav-text" @click="$router.push({ path: '/settings' })">{{_('Settings')}}</el-menu-item>
                <el-menu-item v-if="isDev" class="nav-text" @click="$router.push({ path: '/under-the-hood' })">
                    <i class="white-color fas el-icon-fa-terminal"/>
                </el-menu-item>
                <el-menu-item class="nav-text" @click="logout">
                    {{_('Logout')}}<small>( {{ username }} )</small>
                </el-menu-item>
            </el-menu>
        </el-col>
        <el-col :span="1"><user-guide class="float-right"/></el-col>
        <el-col :span="1"><logged-in-users class="float-right"/></el-col>
        <el-col :span="3"><system-clock class="float-right"/></el-col>

    </el-row>
</template>

<script>
    import {mapState} from 'vuex';

    import SystemClock from './SystemClock.vue';
    import LoggedInUsers from './LoggedInUsers.vue';
    import UserGuide from '../../views/UserGuide.vue';

    export default {
        name: 'TopMenuBar',
        props: ['workstationName', 'homeUrl'],
        components: {UserGuide, SystemClock, LoggedInUsers},
        computed: {
            isDev: function () {
                return this.username == 'sagax'
            },
            ...mapState({
                username: state => state.user.username,
                workstation: state => state.workstation
            })
        },

        data() {
            return {
                textColor: 'white',
                backgroundColor: '#050457'
            }
        },
        methods: {
            nav(url) {
                window.location.href = url;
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

<style type="css" scoped>
    /*
    $main: #050457;
    $text: white;
    */

    /*
    .menu-row {
        background-color: #050457;
        border-bottom: #050457 solid 1px;
    }
    */

    .nav-text {
        text-transform: uppercase;
        color: white;
        background-color: #050457;
    }

    .fmeter-logo {
        color: white;
        padding-left: 1.2rem;
    }

    .fmeter-text {
        color: white;
        font-size: 2.1em;
        font-weight: 500;
        text-decoration: none !important;
    }

    .fmeter-text:hover{
        color: white;
    }

    .el-menu.el-menu--horizontal {
        border-bottom: none;
    }

    .el-menu {
        background-color: transparent;
    }

    .white-color {
        color: white;
    }

</style>