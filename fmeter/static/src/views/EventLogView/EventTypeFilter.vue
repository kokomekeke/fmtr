<template>
    <div>

        <el-checkbox
            class="check-all"
            :indeterminate="isIndeterminate"
            v-model="checkAll"
            @change="handleCheckAllChange"
        >{{ _('check all') }}</el-checkbox>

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
                set(val) {
                    this.$emit('input', val);
                    this.$emit('click');
                }
            }
        },
        data() {
            return {
                _value: [],
                checkAll: false,
                isIndeterminate: true,
                eventTypes: [
                    {
                        label: 'Alap',
                        value: 1000
                    },
                    {
                        label: '2000',
                        value: 2000
                    }
                ],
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