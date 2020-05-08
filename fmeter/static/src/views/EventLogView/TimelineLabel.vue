<template>
    <el-tag
            size="medium"
            type="primary"
            effect="dark"
    >
        <event-log-type-icon :type="event.type"/>
        <span class="timestamp">{{event.timestamp}}</span>
        <span class="type-text">{{ _(event.typeAsText) }}</span>
    </el-tag>
</template>

<script>
    import EventLogTypeIcon from './EventLogTypeIcon.vue';
    export default {
        props: ['event'],
        name: "TimelineLabel",
        components: {EventLogTypeIcon}
    }
</script>

<style scoped>
    .timestamp {
        padding-left: 1.0rem;
        padding-right: 1.0rem;
        font-family: font-dotmatrix, monospace;
        color: white;
    }

    .type-text {
        text-transform: uppercase;
    }
</style>