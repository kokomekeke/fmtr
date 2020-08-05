<template>
    <span>
        <span @click="visible = true" class="link pd-10">
            <strong>{{ _('Version') }}: </strong>{{ version }}
        </span>
        <span @click="visible = true" class="link pd-10">
            <strong>{{ _('Last update') }}: </strong>{{ lastUpdate }}
        </span>
        <el-dialog
            :title="_('Changelog')"
            :visible.sync="visible"
        >
            <!--
            # Changelog
            All notable changes to this project will be documented in this file.

            The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
            and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
            -->
            <log-scroll-box
                :content="content"
                file-name="changelog"
            />
        </el-dialog>
    </span>
</template>

<script>
    import LogScrollBox from './LogScrollBox.vue';

    export default {
        name: "Changelog",
        components: {LogScrollBox},
        props: {
            version: String,
            lastUpdate: String
        },
        data() {
            return {
                visible: false,
                content: ''
            }
        },
        watch: {
            visible: async function (oV, nV) {
                const response = await this.$http.get('/api/changelog');
                this.content = response.data.content;
            }
        }
    }
</script>

<style scoped>
    .link {
        display: inline-block;
    }
    .link:hover {
        color: darkblue;
        cursor: pointer;
    }
</style>