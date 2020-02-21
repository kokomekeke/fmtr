<template>
    <div>

        <el-checkbox
                class="check-all"
                :indeterminate="isIndeterminate"
                v-model="checkAll"
                @change="handleCheckAllChange"
        >{{ _('check all') }}
        </el-checkbox>

        <el-checkbox-group v-model="_value" @change="handleCheckedCitiesChange">
            <el-checkbox v-for="e in eventTypes" :label="e.value" :key="e.value">{{e.label}}</el-checkbox>
        </el-checkbox-group>

    </div>
</template>

<script>
	export default {
		name: "EventTypeFilter",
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
				checkAll: false,
				isIndeterminate: true,
				eventTypes: [
					{
						label: _('server started'),
						value: 1000
					},
					{
						label: _('server stopped'),
						value: 1001
					},
					{
						label: _('user logged in'),
						value: 1002
					},
					{
						label: _('user logged out'),
						value: 1003
					},
					{
						label: _('measure exception'),
						value: 2000
					},
					{
						label: _('limit over'),
						value: 3000
					},
					{
						label: _('limit under'),
						value: 3001
					},
					{
						label: _('open resource error'),
						value: 4001
					},
					{
						label: _('communication error'),
						value: 4002
					},
					{
						label: _('db cleanup - measure deleted'),
						value: 5000
					}],
			}
		},
		methods: {
			handleCheckAllChange(val) {

				let eventValues = [];
				this.eventTypes.map(e => eventValues.push(e.value));

				this._value = val ? eventValues : [];
				console.log(this._value);
				this.isIndeterminate = false;
			},
			handleCheckedCitiesChange(value) {
				let checkedCount = value.length;
				this.checkAll = checkedCount === this.eventTypes.length;
				this.isIndeterminate = checkedCount > 0 && checkedCount < this._value.length;
			}

		}
	}
</script>

<style scoped>
    .check-all {
        padding-bottom: 15px;
    }
</style>