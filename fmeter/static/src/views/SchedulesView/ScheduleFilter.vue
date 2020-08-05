<template>
	<el-checkbox-group v-model="checked">
    	<el-checkbox label="Infinite"></el-checkbox>
    	<el-checkbox label="One time"></el-checkbox>
    	<el-checkbox label="Between dates"></el-checkbox>
  	</el-checkbox-group>
</template>

<script>
	export default {
		name: "ScheduleFilter",
		props: ['value'],
		computed: {
			_value: {
				get() {
					return this.value;
				},
				set(newValue) {
					this.$emit('input', newValue);
					this.$emit('click');
					this.$emit('change');
				}
			}
		},
		data() {
			return {
				checked: [],

				eventTypes: [{
					id: 1,
					label: _('system'),
					children: [{
						id: 1000,
						label: _('server started'),
					}, {
						id: 1001,
						label: _('server stopped'),
					}, {
						id: 1002,
						label: _('user logged in'),
					}, {
						id: 1003,
						label: _('user logged out'),
					}]
				},
					{
						id: 2,
						label: _('measure errors'),
						children: [{
							id: 2000,
							label: _('measure exception'),
						},
						{
							id: 2001,
							label: _('queue overflow'),
						}]
					},
					{
						id: 3,
						label: _('RESOURCE_ERRORS'),
						children: [{
							id: 4001,
							label: _('OPEN_RESOURCE_ERROR'),
						}, {
							id: 4002,
							label: _('COMMUNICATION_ERROR'),
						}]
					},
					{
						id: 4,
						label: _('limit errors'),
						children: [{
							id: 3000,
							label: _('limit over'),
						}, {
							id: 3001,
							label: _('limit under'),
						}]
					}, {
						id: 5,
						label: _('services'),
						children: [{
							id: 5000,
							label: _('db cleanup - measure deleted'),
						}]
					}
				],

				checkAll: false,
				isIndeterminate: true,
			}
		},
		methods: {

			handleCheckChange() {
				this._value = this.$refs.tree.getCheckedKeys(true);
			}

		}
	}
</script>

<style scoped>
	:root {

	}
</style>