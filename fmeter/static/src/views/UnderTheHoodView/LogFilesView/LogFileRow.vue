<template>
    <div>
        <span class="timestamp">{{timestamp}}</span>
        <span class="message">{{message}}</span>
        <br>
    </div>
</template>

<script>
    export default {
        name: 'LogFileRow',
        props: {
            record: String
        },
        data() {
            return {
                timestamp: '',
                message: '',
            }
        },
        mounted() {
            /* Match first occr of ]*/
            // const splitted = this.record.split(']');
            // this.timestamp = splitted[0];
            this.message = this.record;
        }
    }
</script>

<style scoped>
    .timestamp {
        color: #4cae4c;
    }
</style>