<template>
    <div>
        <el-table
                :data="schedules"
                height="250"
                size="mini"
                style="width: 100%"
        >
            <el-table-column prop="start_date" :label="_('start date')"></el-table-column>
            <el-table-column :label="_('end date')">
                <template slot-scope="s">
                    <p>{{s.row.end_date ? s.row.end_date: ' - ' }}</p>
                </template>
            </el-table-column>
            <el-table-column :label="_('type')">
                <template slot-scope="s">
                    <p>{{s.row.type_translated}} {{s.row.type_meta_text}}</p>
                </template>
            </el-table-column>
            <el-table-column :label="_('actions')">
                <template slot-scope="s">
                    <pause-resume-button
                            @click="onPauseResumeButton(s.row)"
                            v-model="s.row.status"
                    />
                    <el-popconfirm
                            :title="_('Are you sure to delete this?')"
                            @onConfirm="onDelete(s.row.id)"
                            :confirm-button-text="_('OK')"
                            :cancel-button-text="_('CANCEL')"
                    >
                        <el-button slot="reference" type="danger" icon="el-icon-delete" circle size="mini"/>
                    </el-popconfirm>

                </template>
            </el-table-column>
        </el-table>
        <pre>{{schedules}}</pre>
    </div>
</template>

<script>
	import {getSchedules} from '../../common/api.js';
	import PauseResumeButton from '../../components/PauseResumeButton.vue';

	export default {
		components: {PauseResumeButton},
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
			onDelete(id) {
				// Call API
                this.$axios.delete(`/schedule/${id}`).then(response => {
                    this.$message({
                        type: 'success',
                        message: response.data.message
                    });
                    this.reset();
                }).catch(error => console.error(error));

			},
			onPauseResumeButton(schedule) {
				this.$axios.get(`/api/schedules/${schedule.id}/${schedule.status ? 'resume' : 'pause'}`).then(response => {
				    schedule.status = response.data.status;
					this.$message({
						type: 'success',
						message: response.data.message
					});
				}).catch(error => console.error(error));
			}
		}
	}
</script>

<style scoped>

</style>