<template>
    <div>
        <el-form ref="form" :model="form" :inline="true" label-width="120px">
            <el-form-item prop="interval" :rules="{
                required: true,
                message: _('please select an interval'),
                trigger: 'blur'
            }">
                <el-date-picker
                        v-model="form.interval"
                        type="datetimerange"
                        range-separator=" - "
                        :start-placeholder="_('From')"
                        :end-placeholder="_('To') "
                />
            </el-form-item>
            <el-form-item>
                <el-switch
                        v-model="form.autoscale"
                        :active-text="_('autoscale')"
                        :inactive-text="_('manual')">
                </el-switch>
            </el-form-item>
            <el-form-item v-if="!form.autoscale">
                <el-input-number
                        v-model="form.from"
                        controls-position="right"
                ></el-input-number>
                <el-input-number
                        v-model="form.to"
                        controls-position="right"
                ></el-input-number>
            </el-form-item>
            <el-form-item>
                <el-button type="primary" @click="getPlot">{{_('draw')}}</el-button>
            </el-form-item>
        </el-form>

        <!-- Chart display -->
        <el-row>
            <el-card v-loading="loading" shadow="never">
                <bokeh-chart
                        :plot="plot"
                ></bokeh-chart>
            </el-card>
        </el-row>
        <!-- / Chart display -->
    </div>
</template>

<script>
    import BokehChart from '../../components/BokehChart.vue';
    import DateTimeRangePicker from '../../components/DateTimeRangePicker.vue';

    import {today, tommorow} from '../../common/date-time-range-picker-shortcuts.js';

    export default {
        props: ['measureId'],
        components: {
            DateTimeRangePicker,
            BokehChart
        },
        data() {
            return {
                form: {
                    interval: [today, tommorow],
                    begin: null,
                    end: null,
                    from: 40,
                    to: 120,
                    autoscale: true
                },
                loading: false,
                plot: null
            }
        },
        methods: {
            getPlot() {
                this.$refs.form.validate((valid) => {

                    if (valid) {
                        this.loading = true;
                        this.$axios.post(`/api/time-series-wf/${this.measureId}/`, {

                            begin: moment(this.form.interval[0]).format('YYYY-MM-DD 00:00:00'),
                            end: moment(this.form.interval[1]).format('YYYY-MM-DD 00:00:00'),
                            from: this.form.from,
                            to: this.form.to,
                            autoscale: this.form.autoscale

                        }).then(response => {
                            this.plot = response.data;
                            this.loading = false;
                        }).catch(error => {
                            if (error.response.status === 422) alert('Nincs még adat');
                            this.loading = false;
                        });
                    } else {
                        console.log('error submit!!');
                        return false;
                    }

                });
            }
        }
    }
</script>

<style scoped>

</style>