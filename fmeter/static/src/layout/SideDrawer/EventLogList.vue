<template>
       <el-card shadow="never" :body-style="{padding: '0px'}">
           <p
               @click="openEventLog"
               class="sgx-blue-header-text"
               slot="header"
           >
            {{ _('Event log') }}
           </p>
             <el-timeline :reverse="true" class="pd-mini timeline sgx-scrollbar">
                        <el-timeline-item
                                v-for="event in events"
                                :key="event.id"
                                :timestamp="event.timestamp"
                                placement="top"
                        >
                            <el-card class="tl-item" shadow="never" :body-style="{padding: '4px'}">
                                <div class="tl-header">
                                    <event-log-type-icon :type="event.type"/>
                                    {{ _(event.typeAsText) }} -
                                    {{ event.message }}
                                </div>

                                <!--
                                <el-tag size="mini" effect="plain">

                                </el-tag>
                                -->
                            </el-card>
                            <!--<pre>{{event}}</pre>-->
                        </el-timeline-item>
            </el-timeline>
       </el-card>
</template>

<script>
    import EventLogTypeIcon from '../../views/EventLogView/EventLogTypeIcon.vue';

    export default {
        name: 'EventLogList',
        components: {EventLogTypeIcon},
        data() {
          return {
              events: []
          }
        },
        methods: {

            openEventLog() {
              this.$store.commit('SET_DRAWER', false);
              this.$router.push({ path: 'event-log'});
            },

            fetchEventLogs() {
                this.$axios.get(`/api/event-log/latest`).then(response => {
                    this.events = response.data;
                }).catch(error => console.log(error));
            }
        },
        mounted() {
            this.fetchEventLogs();
        }
    }
</script>

<style scoped>
    ul {
        list-style: none;
    }

    .timeline {
        height: 350px;
        overflow-y: scroll;
    }
</style>