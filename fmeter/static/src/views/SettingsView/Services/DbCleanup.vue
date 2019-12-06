<template>
    <el-form>
            <el-form-item v-if="state" :label="_('delete older than')">
                <el-input
                        size="mini"
                        type="number"
                        controls-position="right"
                        v-model="state.delete_older_than"
                >
                    <template slot="append">{{_('days')}}</template>
                </el-input>
            </el-form-item>
            <el-button size="small" type="primary" icon="fas el-icon-fa-save">{{ _('Save')}}</el-button>
        </el-form>
</template>

<script>
    export default {
        name: "DbCleanup",
        data() {
            return {
                state: null
            }
        },
        computed: {
            deleteOlderThan: {
                get() {
                    return this.state.deleteOlderThan;
                },
                set(value) {

                    // Do ajax

                    this.state.deleteOlderThan = value;
                }
            }
        },
        mounted() {
            this.$axios.get('/api/services/db_cleanup').then(response => {
                this.state = response.data;
            });
        }
    }
</script>

<style scoped>

</style>