<template>
	<el-table
            :data="antennas"
            height="400"
            size="small"
            style="width: 100%">
        <el-table-column prop="name" :label="_('name')"></el-table-column>
        <!--<el-table-column prop="k_factor" :label="_('k factor')"></el-table-column>-->

        <el-table-column :label="_('k factor parameters')" width="500">
            <template slot-scope="s">

                <!-- self.k_factor + math.pow(a * frequency / (1000 * 1000), b)-->
                <p class="eq">k_factor = <span class="var">{{s.row.k_factor}}</span> + (<span class="var">{{a}}</span> * frequency)<sup><span class="var">{{a}}</span></sup></p>

            </template>
        </el-table-column>

        <el-table-column :label="_('assigned equipments')">
            <template slot-scope="s">
                <p v-for="eq in s.row.equipments">{{ eq.name }}</p>
            </template>
        </el-table-column>
    </el-table>
</template>

<script>
	import QuickEdit from '../../components/QuickEdit.vue';
    export default {
		name: "Antennas",
        components: {QuickEdit},
        props: ['antennas'],
        data() {
		    return {
		        a: 1,
                b: 3
            }
        }
	}
</script>

<style scoped>
    .eq {
        font-size: large;
    }

    .var {
        color: #050457;
        font-weight: bold;
    }
</style>