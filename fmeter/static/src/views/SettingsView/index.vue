<template>
    <div>
        <h4 slot="title" class="sgx-blue-dotmatrix-title">{{ _('Settings') }}</h4>
        <el-tabs v-model="activeTab" tab-position="left">
            <el-tab-pane :label="_('equipments')" name="equipments">
                <el-table
                        :data="equipments"
                        height="400"
                        size="small"
                        style="width: 100%">
                    <el-table-column prop="name" :label="_('measure')"></el-table-column>
                    <el-table-column prop="visa_addr" :label="_('visa adress')"></el-table-column>
                    <el-table-column :label="_('antenna')">
                        <template slot-scope="s">
                            <p v-for="antenna in s.row.antennas">{{ antenna.name }}</p>
                        </template>
                    </el-table-column>
                </el-table>
            </el-tab-pane>
            <el-tab-pane :label="_('antennas')" name="antennas">
                <antennas :antennas="antennas"/>
            </el-tab-pane>
            <el-tab-pane :label="_('global variables')" name="global variables">
                <el-table
                        :data="globalVariables"
                        height="400"
                        size="small"
                        style="width: 100%">
                    <el-table-column prop="name" :label="_('name')"></el-table-column>
                    <el-table-column prop="value" :label="_('value')">
                        <template slot-scope="s">
                            <quick-edit v-model="s.row.value" :classes="vueQuickEditClasses"></quick-edit>
                        </template>
                    </el-table-column>
                </el-table>
            </el-tab-pane>
            <el-tab-pane :label="_('services')" name="services">
                <services/>
            </el-tab-pane>
            <el-tab-pane :label="_('user')" name="user">
                <user/>
            </el-tab-pane>
        </el-tabs>
    </div>
</template>

<script>
    import QuickEdit from './../../components/QuickEdit.vue';
    import User from './User.vue';
    import Services from './Services/index.vue';
    import Antennas from './Antennas.vue';

    export default {
        components: {Antennas, Services, QuickEdit, User},
        data() {
            return {
                dialogVisible: false,
                activeTab: 'equipments',
                equipments: [],
                antennas: [],
                globalVariables: []
            }
        },
        mounted() {
            fetch('/api/settings/equipments')
                .then(response => response.json())
                .then(json => {
                    this.equipments = json;
                })
                .catch(error => console.log(error));

            fetch('/api/settings/antennas')
                .then(response => response.json())
                .then(json => {
                    this.antennas = json;
                })
                .catch(error => console.log(error));

            fetch('/api/settings/global_variables')
                .then(response => response.json())
                .then(json => {
                    this.globalVariables = json;
                })
                .catch(error => console.log(error));
        }
    }
</script>

<style scoped>

</style>