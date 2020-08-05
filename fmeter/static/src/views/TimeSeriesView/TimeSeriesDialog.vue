<template>
    <div v-if="measure">
        <el-dialog
            :visible.sync="visible"
            :close-on-click-modal="false"
            width="75%"
        >
            <div slot="title">
                <h3 class="sgx-title-uppercase">Idősor nézet
                <dev-drawer label="measure meta info"><pre>{{measure}}</pre></dev-drawer></h3>
                <h4>{{ measure.name }}<small> {{ measure.equipment.name }}</small></h4>
            </div>
            <time-series-view :measure="measure"/>
        </el-dialog>
    </div>

</template>

<script>
    import TimeSeriesView from './index.vue';

    export default {
        name: "TimeSeriesDialog",
        components: {TimeSeriesView},
        data() {
            return {
                visible: false,
                measure: null
            }
        },
        methods: {
            async open(measureId) {
                this.visible = true;
                this.measure = null;
                const response = await this.$axios.get(`/api/measures/${measureId}`);
                this.measure = response.data;
            },
            hide() {}
        }
    }
</script>

<style scoped>

</style>