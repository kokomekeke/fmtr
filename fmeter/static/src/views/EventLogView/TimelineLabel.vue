<template>
    <div>
        <event-log-type-icon :type="event.type"/>
        <span class="timestamp">{{event.timestamp}}</span>
        <span class="type-text">{{ _(event.typeAsText) }}</span>
    </div>
</template>

<script>
    import EventLogTypeIcon from './EventLogTypeIcon.vue';
    export default {
        props: ['event'],
        name: "TimelineLabel",
        components: {EventLogTypeIcon},
        data() {
            return {
            }
        }
    }
</script>

<style scoped>
    span {
        font-weight: bold;
        color:  #050457;
        font-size: 1.5em;
    }

    .timestamp {
        padding-left: 1.0rem;
        padding-right: 1.0rem;
        font-family: font-dotmatrix, monospace;
    }

    .type-text {
        text-transform: uppercase;
    }
</style>