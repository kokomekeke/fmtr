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
        mounted() {

            this.$axios.get('/api/log-files').then(response => {

                this.logFiles = response.data;

            }).catch(error => console.error(error))

        }
    }
</script>

<style scoped>
    .tabs {
        height: 65rem;
    }
</style>