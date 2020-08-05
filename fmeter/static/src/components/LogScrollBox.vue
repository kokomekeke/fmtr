<template>
	<div>
		<div class="log-box grey-scrollbar" ref="log">{{content}}</div>
		<el-button
			size="small"
			type="text"
			icon="el-icon-download"
			@click="download"
		>{{fileName}}</el-button>
	</div>
</template>

<script>
	import {downloadText} from '../common/utils.js';
	export default {
		name: "LogScrollBox",
		props: {
		  content: String,
          fileName: String
        },
		methods: {
			download() {
				downloadText(this.fileName, this.$refs.log.innerText);
			}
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
		white-space: pre ; display: block; unicode-bidi: embed;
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