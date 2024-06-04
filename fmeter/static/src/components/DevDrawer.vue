<template>
    <span v-if=" isDev ">
        <el-button
                class="activator"
                size="mini"
                type="primary"
                icon="fas el-icon-fa-terminal"
                @click="show"
        >{{label}}</el-button>

        <el-drawer
                :visible.sync="visible"
                direction="ltr"
                append-to-body
                class="drawer"
                size="60%"
        >
            <span class="el-dialog__title" slot="title">
                <i class="fas el-icon-fa-terminal"/>
                {{label ? label : 'DevModal'}}
            </span>
            <div class="pd-small"><slot></slot></div>
        </el-drawer>
    </span>
</template>

<script>

    export default {
        name: 'DevDrawer',
        props: {
            label: {
                type: String,
                default: "dev"
            }
        },
        data() {
            return {
                visible: false
            }
        },
        computed: {
            isDev: function () {
                return window.current_user.username === 'sagax';
            }
        },
        methods: {
            show() {
                this.visible = true
            },
            hide() {
                this.visible = false
            }
        }
    }
</script>

<style scoped>
    .activator {
        color: greenyellow;
    }

    .drawer >>> .el-drawer {
        background-color: black;
        color: white;
    }

    .drawer >>> .el-drawer__header, .el-dialog__title {
        color: greenyellow;
    }
</style>