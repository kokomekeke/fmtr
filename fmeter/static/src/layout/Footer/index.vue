<template>
    <footer class="container">

        <a class="logo" :href="websiteUrl" target="_blank">
            <img
                alt="sagax-logo"
                :src="imageUrl"
                height=32px
            />
        </a>

        <span class="pd-10">
            <strong>{{ _('Version') }}: </strong>{{ version }}
        </span>
        <span class="pd-10">
            <strong>{{ _('Last update') }}: </strong>{{ lastUpdate }}
        </span>
        <span class="pd-10">
            <strong>{{ _('Error reporting') }}: </strong> {{ errorReportingTel }}  {{ _('or') }} {{ errorReportingEmail }}
        </span>

    </footer>
</template>

<script>
    export default {
        name: 'Footer',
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
