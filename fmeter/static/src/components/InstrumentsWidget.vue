<template>
    <div>
        <el-row v-loading="loading" v-for="instrument in instruments" :key="instrument.address">
            <el-col :span="4">
                <el-tag v-if="instrument.state === 2" effect="dark" size="mini" type="primary">SIM</el-tag>
                <status-indicator
                    v-else
                    :status="computeStatus(instrument.state)"
                    :pulse="instrument.state === -1
                "/>
            </el-col>
            <el-col :span="20">
                <el-row><strong>{{ instrument.name }}</strong></el-row>
                <el-row><small><!--<strong>{{ instrument.type }}</strong>-->{{ instrument.visa_addr }}</small></el-row>
            </el-col>
        </el-row>
    </div>
</template>

<script>
    import {getInstruments} from '../common/api.js';
    import { StatusIndicator } from 'vue-status-indicator';

    export default {
        components: {StatusIndicator},
        data() {
            return {
                instruments: [],
                loading: false
            }
        },
        mounted() {
            this.loading = true;
            getInstruments().then(response => {
                this.instruments = response.data;
                this.loading = false;
            }).catch(error => console.error(error));


            this.$socketIO.on('is_working', payload => {
                this.instruments = payload.instruments;
            });
            console.log('[InstrumentsWidget] mounted');
        },
        methods: {
            computeStatus(state) {
                if (state === 1) return 'positive';
                if (state === -1) return 'negative';
            }
        }
    }
</script>

<style scoped>

</style>