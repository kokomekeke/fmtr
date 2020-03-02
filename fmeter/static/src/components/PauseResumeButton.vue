<template>
    <div class="wrapper">
        <el-button
            v-if="_value"
            @click="_value = !value"
            type="primary"
            icon="fas el-icon-fa-pause"
            circle
            size="mini"
        />
        <el-button
            v-if="!_value"
            @click="_value = !value"
            type="primary"
            icon="fas el-icon-fa-play"
            circle
            size="mini"
        />
    </div>
</template>

<script>
    export default {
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
        }
    }
</script>

<style scoped>
    .wrapper {
        display: inline-block;
    }
</style>