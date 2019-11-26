<template>
        <el-dialog
                :visible.sync="dialogVisible"
                :append-to-body="true"
                fullscreen
        >
            <h2 slot="title" class="sgx-blue-dotmatrix-title">{{ _('Settings') }}</h2>
            <el-tabs v-model="activeTab" tab-position="left">
                <el-tab-pane :label="_('equipments')" name="equipments">
                    <el-table
                            :data="equipments"
                            height="400"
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
                    <el-table
                            :data="antennas"
                            height="400"
                            style="width: 100%">
                        <el-table-column prop="name" :label="_('name')"></el-table-column>
                        <el-table-column prop="k_factor" :label="_('k factor')"></el-table-column>
                        <el-table-column :label="_('assigned equipments')">
                            <template slot-scope="s">
                                <p v-for="eq in s.row.equipments">{{ eq.name }}</p>
                            </template>
                        </el-table-column>
                    </el-table>
                </el-tab-pane>
                <el-tab-pane :label="_('global variables')" name="global variables">
                    <el-table
                            :data="globalVariables"
                            height="400"
                            style="width: 100%">
                        <el-table-column prop="name" :label="_('name')"></el-table-column>
                        <el-table-column prop="value" :label="_('value')"></el-table-column>
                    </el-table>
                </el-tab-pane>
                <!--<el-tab-pane :label="_('modify password')" name="modify password">
                    {{ _('modify password') }}
                </el-tab-pane>-->
            </el-tabs>
        </el-dialog>
</template>

<script>

    export default {
        data() {
            return {
                dialogVisible: false,
                activeTab: 'equipments',
                equipments: [],
                antennas: [],
                globalVariables: []
            }
        },
        methods: {
            open() {
                this.dialogVisible = true;
            }
        },
        watch: {
            dialogVisible: function (visible) {
                if (visible) {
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
        }
    }
</script>

<style scoped>

</style>