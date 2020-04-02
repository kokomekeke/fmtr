<template>
    <el-table
            :data="antennas"
            height="650"
            size="small"
            :highlight-current-row="false"
            style="width: 100%;"
    >
        <el-table-column prop="name" :label="_('name')" width="180px"/>

        <el-table-column :label="_('k factor parameters')">
            <template slot-scope="scope">

                <el-row type="flex" :gutter="15">
                    <el-col>
                        <el-form label-position="left" label-width="200px">
                            <el-form-item :label="`${_('base k factor')}:`">
                                <el-input-number v-model="scope.row.k_factor" size="mini"/>
                            </el-form-item>
                            <el-form-item label="a:">
                                <el-input-number v-model="a" size="mini"/>
                            </el-form-item>
                            <el-form-item label="b:">
                                <el-input-number v-model="b" size="mini"/>
                            </el-form-item>
                        </el-form>

                    </el-col>
                    <el-col>

                        <el-slider
                                class="slider"
                                v-model="frequency"
                                show-input
                                :format-tooltip="formatTooltip"
                                :min="0"
                                :max="100000000"
                                :step="1000"
                        />

                        <div class="eq">
                            {{calculateKFactor(scope.row.k_factor, a, b, frequency)}} =
                            <span><!--{{_('base k factor')}}:--><strong>{{scope.row.k_factor}}</strong></span> +
                            <span><!--a:--><strong>{{a}}</strong></span>
                            <span> * <!--{{_('frequency')}}:--><strong>{{thousandNumberFormat(frequency / 1000000)}}</strong></span>
                            <sup><!--b:--><strong>{{b}}</strong></sup>
                        </div>

                        <el-button
                            size="mini"
                            icon="fas el-icon-fa-save"
                            type="success"
                            @click="saveKFactor"
                        >{{_('modify')}}</el-button>

                    </el-col>
                </el-row>


            </template>
        </el-table-column>

        <el-table-column :label="_('assigned equipments')">
            <template slot-scope="scope">
                <p v-for="equipment in scope.row.equipments">{{ equipment.name }}</p>
            </template>
        </el-table-column>
    </el-table>
</template>

<script>
    import QuickEdit from '../../components/QuickEdit.vue';
    import {calculatePreciseKFactor, thousandNumberFormat} from '../../common/utils.js';

    export default {
        name: "Antennas",
        components: {QuickEdit},
        props: ['antennas'],
        data() {
            return {
                kFactorDialogVisible: false,
                frequency: 30.0,
                a: 0.1329,
                b: 0.5038
            }
        },
        methods: {
            calculateKFactor(baseKFactor, a, b, frequency) {
                return calculatePreciseKFactor(baseKFactor, frequency, a, b);
            },
            formatTooltip(value) {
                return `${thousandNumberFormat(value)} Hz`;
            },
            thousandNumberFormat: (value) => thousandNumberFormat(value),

            saveKFactor(antenna) {

                this.$axios.patch(`/api/antennas/${antenna.id}`, {
                    a: antenna.a,
                    b: antenna.b,
                    k_factor: antenna.k_factor
                }).then(response => {

                }).catch(error => console.error(error));

            }
        }
    }
</script>

<style lang="scss" scoped>
    .slider {
        padding-bottom: 15px;
    }

    .eq {

        padding: 15px;
        font-size: 1.8em;

        strong {
            color: #050457;
            font-weight: bold;
        }
    }
</style>