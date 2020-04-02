<template>
    <el-tooltip id="indicator" placement="bottom" trigger="hover">
        <div slot="content">
            <template v-for="u in loggedInUsers">{{ u }}<br></template>
        </div>

        <el-badge :value="loggedInUsers.length" class="item">
        <svg>
            <path d="M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5c-1.66 0-3 1.34-3 3s1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5C6.34 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z"></path>
        </svg>
        </el-badge>
    </el-tooltip>
</template>

<script>
    export default {
        computed: {
            loggedInUsers: function () {
                return this.$store.state.workstation.loggedInUsers;
            }
        }
    }
</script>

<style type="scss" scoped>

    #indicator {
        margin-top: 20px;
    }

    svg {
        height: 24px;
        width: 24px;
        fill: white;
    }

    .item >>> .el-badge__content {
        border: 1px solid #050457;
    }

</style>