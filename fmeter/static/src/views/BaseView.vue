<template>
    <router-view v-loading="loading"/>
</template>

<script>
    export default {
        name: "BaseView",
        data() {
            return {
                loading: false
            }
        },
        mounted() {

            this.$router.beforeEach((to, from, next) => {
              this.loading = true;
              next()
            });

            this.$router.afterEach(() => {
                this.loading = false;
            });

        }
    }
</script>

<style scoped>

</style>