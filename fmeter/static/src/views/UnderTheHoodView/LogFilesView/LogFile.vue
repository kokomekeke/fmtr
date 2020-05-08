<template>
	<div>
		<el-row type="flex" justify="end" :gutter="15">
			<el-col>
				<el-select v-model="lineCount" size="mini" @change="loadFile">
					<el-option label="500" :value="500"></el-option>
					<el-option label="1500" :value="1500"></el-option>
					<el-option label="2500" :value="2500"></el-option>
				</el-select>
			</el-col>
			<el-col>
				<el-link
					class="float-right"
					:href="`${url}/download`"
					icon="el-icon-download"
				>{{`${file.name} ( ${roundFileSize(file.size)} mb )` }}</el-link>
			</el-col>
		</el-row>
		<el-row>

	        <div v-if="file" class="log-box grey-scrollbar" ref="log">
	            <template v-for="r in file.content">
					<log-file-row :record="r"/>
				</template>
	        </div>

		</el-row>
	</div>
</template>

<script>
	import LogFileRow from './LogFileRow.vue';

	export default {
		name: "LogFile",
		props: ['url'],
		components: {LogFileRow},
		data() {
			return {
				file: null,
				loading: false,
				lineCount: 500,
			}
		},
		methods: {
			roundFileSize(size) {
				return Number(size * 0.000001).toFixed(2);
			},

			loadFile() {
				this.loading = true;
				this.$axios.get(this.url, {
					params: {
						line_count: this.lineCount,
					}
				}).then(response => {
					this.file = response.data;
					// this.$refs.log.scrollTop = this.$refs.log.scrollHeight;
					this.loading = false;
				}).catch(error => console.error(error));
			}
		},
		mounted() {
			this.loadFile();
		}
	}
</script>

<style scoped type="scss">

    .log-box {
        margin: 15px;
        padding: 15px;
        border-radius: 6px;
        background: black;
        overflow-y: scroll;
        height: 450px;
        color: white;
	    font-size: 10px;
    }

	/* Blue Scrollbar */
	.grey-scrollbar::-webkit-scrollbar {
	    width: 15px;
	    background-color: transparent;
	}

	.grey-scrollbar::-webkit-scrollbar-track {
	  border-radius: 9px;
	}

	.grey-scrollbar::-webkit-scrollbar-thumb {

	  border-radius: 9px;
	  background: #f8f8f8;
	  border: 5px solid black;

	  :hover {
	    background-color: white;
	    border: 5px solid black;
	    cursor: pointer;
	  }

	}
</style>