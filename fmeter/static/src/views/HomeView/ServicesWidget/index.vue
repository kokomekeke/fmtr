<template>
    <el-card :body-style="{padding: '0px'}">
        <p class="sgx-blue-header-text" slot="header">{{ _('services') }}</p>

        <db-cleanup-row v-if="services.db_cleanup" :service="services.db_cleanup"/>
    </el-card>
</template>

<script>
    import {getServices} from "../../../common/api.js";
    import DbCleanupRow from "./DbCleanupRow.vue";

    const TIMEOUT = 1000;

    export default {
        components: {DbCleanupRow},
        data() {
            return {
                services: []
            }
        },
        mounted() {
          this.pollServer();
        },
        methods: {
              pollServer() {
                getServices().then(response => {
                    this.services = response.data;
                    setTimeout(this.pollServer.bind(this), TIMEOUT);
                }).catch(error => console.log(error));
              }
        }
    }
</script>

<style scoped>

</style>