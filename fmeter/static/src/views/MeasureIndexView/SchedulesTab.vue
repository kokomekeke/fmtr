<template>
    <div>
        <el-table
                :data="schedules"
                height="250"
                size="mini"
                style="width: 100%"
                @row-click="openDialog"
        >
            <el-table-column prop="start_date" :label="_('start date')"></el-table-column>
            <el-table-column prop="end_date" :label="_('end date')"></el-table-column>
            <el-table-column :label="_('type')">
                <template slot-scope="s">
                    <p>{{s.row.type_translated}} {{s.row.type_meta_text}}</p>
                </template>
            </el-table-column>
        </el-table>

        <el-dialog
                v-if="selectedSchedule"
                :title="_('Schedule') + `(${selectedSchedule.id})`"
                :visible.sync="dialogVisible"
                width="30%"
                :before-close="handleClose">
            <pre>{{selectedSchedule}}</pre>
            <span slot="footer" class="dialog-footer">
                <el-button @click="onDelete" type="danger" icon="el-icon-delete" circle size="mini"/>
            </span>
        </el-dialog>
    </div>
</template>

<script>
    import {getSchedules} from "../../common/api.js";

    export default {
        props: ['measureId'],
        data() {
            return {
                schedules: [],
                selectedSchedule: null,
                dialogVisible: false
            }
        },
        mounted() {
            this.reset();
        },
        methods: {
            reset() {
                this.selectedSchedule = null;
                this.dialogVisible = false;
                getSchedules(this.measureId).then(response => {
                    this.schedules = response.data;
                }).catch(error => console.log(error));
            },
            handleClose() {
                this.selectedSchedule = null;
                this.dialogVisible = false;
            },
            openDialog(row, column, event) {
                this.selectedSchedule = row;
                this.dialogVisible = true;
            },
            onDelete() {
                this.$confirm(
                    _('Please confirm the deletion of Schedule'),
                    `${_('Schedule')}(${this.selectedSchedule.id})`,
                {
                  confirmButtonText: _('OK'),
                  cancelButtonText: _('Cancel'),
                  type: 'warning'
                }).then(() => {

                    // Call API

                  this.$message({
                    type: 'success',
                    message: _('Delete completed')
                  });
                  this.reset();
                })
            }
        }
    }
</script>

<style scoped>

</style>