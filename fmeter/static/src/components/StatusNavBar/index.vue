<template>
    <table>
        <tr>
            <template v-for="eq in equipmentStates">
                <nav-bar-item :equipment="eq"/>
            </template>
        </tr>
    </table>
</template>

<script>
    import NavBarItem from './NavBarItem.vue';

    export default {
        name: 'StatusNavBar',
        components: {
            NavBarItem
        },
        props: ['equipmentStatesJson'],
        data() {
            return {
                equipmentStates: JSON.parse(this.equipmentStatesJson)
            }
        },
        mounted() {
            this.$socketIO.on('is_working', (payload) => {
                this.equipmentStates = payload.equipments;
            });
            console.log('[StatusNavBar] mounted');
        }
    }
</script>

<style scoped>
    table {
        border-collapse: collapse;
        border: 1px solid #ddd;
        margin-bottom: 10px;
        height: 50px;
        width: 100%;
        margin-top: -20px;
    }
</style>