<template>
    <!--
     Temporary wrapper for legacy TS view
    -->
    <div v-if="d" id="wrapper">
        <fmeter-timeseries-view
            :measure-id="d.measure.id"
            :measure-name="d.measure.name"
            :equipment-slug="d.measure.equipment.slug"
            :additional-calculation-labels="d.additionalCalculationLabels"
            :measure-data-to-draw="d.measureDataToDraw"
            :measure-unit-name="d.measureUnitName"
        ></fmeter-timeseries-view>
    </div>
</template>

<script>
    // import '../../fmeter-timeseries-view.js'; Avoid duplicate import

    export default {
        name: "DefaultTimeSeriesView",
        props: {
            measureId: Number
        },
        data() {
            return {
                d: null
            }
        },
        async mounted() {
            this.d = null;
            const response = await this.$axios.get(`/api/time-series/default/${this.measureId}`);
            this.d = response.data;
        }
    }
</script>

<style scoped>
    #wrapper {
    }
</style>