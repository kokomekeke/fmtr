<template>
    <footer class="container">

        <a class="logo" :href="websiteUrl" target="_blank">
            <img
                alt="sagax-logo"
                :src="imageUrl"
                height=32px
            />
        </a>

        <changelog :version="version" :last-update="lastUpdate">
            <!--
            <strong>{{ _('Version') }}: </strong>{{ version }}
            <strong>{{ _('Last update') }}: </strong>{{ lastUpdate }}
            -->
        </changelog>
        <span class="pd-10">
            <strong>{{ _('Error reporting') }}: </strong> {{ errorReportingTel }}  {{ _('or') }} {{ errorReportingEmail }}
        </span>

    </footer>
</template>

<script>
    import Changelog from '../../components/Changelog.vue';

    export default {
        name: 'Footer',
        components: { Changelog },
        props: {
            version: String,
            lastUpdate: String,
            errorReportingTel: String,
            errorReportingEmail: String,
            imageUrl: String
        },
        data() {
            return {
                websiteUrl: "https://sagaxcommunications.com"
            }
        }
    }
</script>

<style scoped>
</style>
