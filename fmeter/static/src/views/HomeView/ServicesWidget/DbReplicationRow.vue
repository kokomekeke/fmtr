<template>
    <service-row
        :service="service"
        @row-click="dialogVisible = true"
    >

        <span slot="indicator">
            <i v-if="service.working" class="el-icon-s-tools spinner icon"/>
            <i v-else class="el-icon-"/>
        </span>

        <div slot="row">
            <el-row>
                {{service.measure_result_percent}}
            </el-row>
        </div>

    </service-row>
</template>

<script>
    import {toggleService} from '../../../common/api.js';
    import ServiceRow from '../../../components/ServiceRow.vue';

    export default {
        components: {ServiceRow},
        computed: {
            isAdmin: function() {
                return this.$store.state.user.isAdmin;
            },
            service: function() {
                return this.$store.state.workstation.services.db_replication;
            }
        },
        methods: {
            toggleService() {
                toggleService(this.service.slug).then(response => {
                    this.$notify.success(response.data.message)
                }).catch(error => console.error(error));
            }
        }
    }
</script>

<style scoped>

    .icon {
        padding: 10px;
        font-size: 1.2em;
    }

</style>