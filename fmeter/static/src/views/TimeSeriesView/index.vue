<template>
    <div :loading="measure">
        <waterfall-view v-if="isWaterfall" :measure-id="measure.id"/>
        <default-time-series-view v-else :measure-id="measure.id"/>
    </div>
</template>

<script>
    import WaterfallView from './WaterfallView.vue';
    import DefaultTimeSeriesView from './DefaultTimeSeriesView.vue';

    export default {
        name: 'TimeSeriesView',
        components: {WaterfallView, DefaultTimeSeriesView},
        props: {
            measure: Object
        },
        computed: {
            isWaterfall: function () {
                return [
                    'urh_band_measure_hp',
                    'narda'
                ].includes(this.measure.equipment.slug);
            }
        }

    }
</script>

<style scoped>

</style>