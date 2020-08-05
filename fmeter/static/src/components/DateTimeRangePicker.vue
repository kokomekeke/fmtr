<template>
    <el-date-picker
        v-model="selectedInterval"
        type="datetimerange"
        :picker-options="pickerOptions"
        range-separator=" - "
        size="small"
        :start-placeholder="_('From')"
        :end-placeholder="_('To') "
    ></el-date-picker>
</template>

<script>
    import {shortcut, today, tommorow} from '../common/date-time-range-picker-shortcuts.js';

    export default {
        props: {
            value: {
                type: Array,
                default: () => [today, tommorow]
            },
            shortcuts: {
                type: Array,
                default: () => shortcut
            }
        },
        data() {
            return {
                selectedInterval: [today, tommorow],
                pickerOptions: {
                    shortcuts: this.shortcuts,
                    firstDayOfWeek: 1

                }
            }
        },
        watch: {
            selectedInterval: function(nV) {
                this.$emit('input', nV);
            }
        }
    }
</script>

<style lang="scss">
</style>