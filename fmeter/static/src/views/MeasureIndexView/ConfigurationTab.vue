<template>
    <div>
        <!--
        <pre v-if="false">{{configuration}}</pre>
        <hr>
        !-->
        <div ref="configTable"></div>
    </div>

</template>

<script>
    import {getConfiguration, getConfigurationView} from '../../common/api.js';

    export default {
        props: ['measureId'],
        data() {
            return {
                configuration: []
            }
        },
        mounted() {
            getConfigurationView(this.measureId).then(response => {
                this.$refs.configTable.innerHTML = response.data;
            }).catch(error => console.error(error));
            /*
            getConfiguration(this.measureId).then(response => {
                this.configuration = response.data;
            }).catch(error => console.error(error));
            */
        }
    }
</script>

<style scoped>
    table#configurationTable {
        margin: 2.0rem;
    }

    th {
        border-bottom: 1px solid #EBEEF5;
    }

    td {
        padding-left: 1.2rem;
    }

    th:hover {
        background: none;
    }
</style>