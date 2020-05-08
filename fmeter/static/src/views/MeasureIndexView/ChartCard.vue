<template>
    <el-card ref="chartCard" shadow="always">
        <p class="sgx-blue-header-text" slot="header">{{_('running measure') }}</p>
        <canvas
                ref="chart"
                :width="width"
                :height="height"
        ></canvas>
    </el-card>
</template>

<script>
    export default {
        props: ['equipment'],
        data() {
            return {
                width: 500,
                height: 300,
                measureHandler: null
            }
        },
        computed: {
            storage: function() {
                return this.$store.state.workstation.isStorage;
            }
        },
        watch: {
            equipment: {
                handler() {
                    console.log(window[this.equipment.handlerName]);

                    if (!this.storage && !getClass(this.equipment.handlerName)) {

                        delete window.visualization;
                        delete window[this.equipment.handlerName];

                        /* fethcing the visualization def file under static according to the current eq */
                        let script = document.createElement('script');
                        script.onload = _ => {
                            console.log(`[ChartCard(${this.equipment.slug})] scripts loaded`);
                            this.createMeasureHandler();
                        };
                        script.async = true;
                        script.src = `/static/js/measurements/${this.equipment.slug}.js`;
                        document.head.appendChild(script);
                    }
                },
                immediate: true
            }
        },
        methods: {
            destroyMeasureHandler() {
                if (this.measureHandler) {
                    this.measureHandler.destroy();
                    delete this.measureHandler;
                    this.measureHandler = null;
                }
            },
            createMeasureHandler() {

                /* Cleanup the old instance */
                this.destroyMeasureHandler();

                /* Create the new instance */
                const MeasureHandler = getClass(this.equipment.handlerName);
                this.measureHandler = new MeasureHandler(
                    this.equipment.slug,
                    this.$refs.chart,
                    null,
                    null,
                    this.$socketIO
                );
                this.measureHandler.init();

            },
        }
    }
</script>

<style scoped>

</style>