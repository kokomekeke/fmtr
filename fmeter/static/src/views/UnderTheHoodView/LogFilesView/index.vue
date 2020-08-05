<template>
    <div>
        <el-tabs class="tabs" tab-position="left" type="border-card">

          <el-tab-pane
              v-for="f in logFiles"
              :label="f.name"
              :key="f.url"
              lazy
          ><log-file :url="f.url"/></el-tab-pane>

        </el-tabs>
    </div>
</template>

<script>
    import LogFile from './LogFile.vue';

    export default {
        components: {LogFile},
        data() {
            return {
				logFiles: []
            }
        },
        methods: {
        },
        async mounted() {
            try {
                const response = await this.$axios.get('/api/log-files');
                this.logFiles = response.data;
            } catch (error) { console.log(error); }
        }
    }
</script>

<style scoped>
    .tabs {
        height: 65rem;
    }
</style>