<template>
	<el-table
		:data="antennas"
		height="400"
		size="small"
		style="width: 100%">
		<el-table-column prop="name" :label="_('name')"></el-table-column>
		<!--<el-table-column prop="k_factor" :label="_('k factor')"></el-table-column>-->

		<el-table-column :label="_('k factor parameters')" width="500">
			<template slot-scope="s">


				<p class="eq">
					k_factor =
					<span class="var">{{s.row.k_factor}}</span>
					+ (<span class="var"><el-tooltip content="a">{{a}}</el-tooltip></span> * frequency)
					<sup><span class="var">{{b}}</span></sup>
				</p>

				<el-button type="text" @click="kFactorDialogVisible = true">Click to open the Dialog</el-button>

				<el-dialog
					:title="_('k factor configuration')"
					:visible.sync="kFactorDialogVisible"
					width="60%"
					center>
                  <span>

	                  <el-form label-position="left" label-width="200px">
		                  					  <el-form-item :label="`${_('base k factor')}:`">
					    <el-input-number v-model="s.row.k_factor" size="mini"/>
					  </el-form-item>
					  <el-form-item label="a:">
					    <el-input-number v-model="a" size="mini"/>
					  </el-form-item>
					  <el-form-item label="b:">
					    <el-input-number v-model="b" size="mini"/>
					  </el-form-item>
					</el-form>

                       <el-divider
	                       class="uppercase"
	                       content-position="left"
                       >{{_('test')}}</el-divider>

                          <el-slider
	                          v-model="frequency"
	                          show-input
	                          :format-tooltip="formatTooltip"
	                          :min="0"
	                          :max="100000000"
	                          :step="1000"
                          />

                        <span>
	                        <span class="eq">

		                        {{calculateKFactor(s.row.k_factor, a, b, frequency)}} =
		                        <span>{{_('base k factor')}}:<strong>{{s.row.k_factor}}</strong></span> +
		                        <span>a:<strong>{{a}}</strong></span>
	                            <span> * {{_('frequency')}}:<strong>{{thousandNumberFormat(frequency / 1000000)}}</strong></span>
	                            <sup>b:<strong>{{b}}</strong></sup>
	                        </span>
                        </span>

                  </span>
					<span slot="footer" class="dialog-footer">
                    <el-button @click="centerDialogVisible = false">Cancel</el-button>
                    <el-button type="primary" @click="centerDialogVisible = false">Confirm</el-button>
                  </span>
				</el-dialog>

			</template>
		</el-table-column>

		<el-table-column :label="_('assigned equipments')">
			<template slot-scope="s">
				<p v-for="eq in s.row.equipments">{{ eq.name }}</p>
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
			thousandNumberFormat: (value) => thousandNumberFormat(value)
		}
	}
</script>

<style lang="scss" scoped>
	.eq {
		font-size: larger;

		strong {
			color: #050457;
			font-weight: bold;
		}
	}
</style>