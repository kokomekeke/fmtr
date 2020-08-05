<template>
	<span v-if="type === 1000">
		<i class="green fas el-icon-fa-server"></i>
	</span>
	<span v-else-if="type === 1001">
		<i class="darkred fas el-icon-fa-server"></i>
	</span>
	<span v-else-if="type === 1002">
		<i class="fas el-icon-fa-sign-in-alt"></i>
	</span>
	<span v-else-if="type === 1003">
		<i class="fas el-icon-fa-sign-out-alt"></i>
	</span>
	<span v-else-if="type === 2000">
		<i class="darkred fas el-icon-fa-exclamation-circle"></i>
	</span>
	<span v-else-if="type === 2001">
		<i class="darkred fas el-icon-fa-stop"></i>
	</span>
	<span v-else-if="type === 3001">
		<i class="fas el-icon-fa-minus-square"></i>
	</span>
	<span v-else-if="type === 3000">
		<i class="fas el-icon-fa-plus-square"></i>
	</span>
	<span v-else>
		<el-tag type="primary" size="mini">{{ type }}</el-tag>
	</span>
</template>

<script>
	export default {
		name: "EventLogTypeIcon",
		props: ['type']
	}
</script>

<style scoped>
	.green {
		color: green;
	}

	.darkred {
		color: darkred;
	}

	span {
		padding-left: 0;
		padding-right: 0;
	}
</style>