<template>
    <div class="clock" @click="openRightDrawer">
        <div class="date">{{ date }}</div>
        <div>{{ time }}</div>
    </div>
</template>

<script>
    import moment from 'moment';

    export default {
        data() {
            return {
                timePassedSinceLastSync: 0,
                drawerVisible: false,
            }
        },
        computed: {
            timestamp: function () {
                return this.$store.state.workstation.systemClock;
            },
            time: function () {
                return moment.utc(this.timestamp + this.timePassedSinceLastSync).format('HH:mm:ss');
            },
            date: function () {
                return moment.utc(this.timestamp + this.timePassedSinceLastSync).format('YYYY/MM/DD');
            }
        },
        watch: {
            timestamp: function(value) {
                console.log(`[SystemClock] sync from server ${value}`);
                this.timePassedSinceLastSync = 0;
            }
        },
        methods: {
            openRightDrawer() {
                this.$store.commit('SET_DRAWER', true);
            }
        },
        mounted() {

            setInterval(() => {
                this.timePassedSinceLastSync += 1000;
            }, 1000);
        }
    }
</script>

<style scoped>
    .clock {
        cursor: pointer;
        font-family: 'font-dotmatrix';
        text-align: right;
        font-size: 23px;
        margin-top: 5px;
        color: #050457;
    }

    .date {
        font-size: 12px;
    }

    .pd-10 {
        padding: 10px;
    }

    #modal {
        border-radius: 7px;
    }

    .sgx-blue {
        color: #050457;
    }

    .small-text {
        text-transform: uppercase;
        font-weight: 300;
    }

    .title {
        color: #050457;
        text-transform: uppercase;
        font-weight: 300;
    }

    h3 {
        margin-top: 0;
    }
</style>