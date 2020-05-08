<template>
    <div>
        <el-row type="flex" justify="end">
            <el-col :span="4">
                <el-button
                        size="small"
                        type="text"
                        icon="el-icon-download"
                        @click="downloadTraceback(event)"
                >{{`exception_traceback_${event.id}.log`}}
                </el-button>
            </el-col>
        </el-row>
        <el-row>
            <el-col>
                <pre>{{event.exception_traceback}}</pre>
            </el-col>
        </el-row>
    </div>
</template>

<script>
    export default {
        name: "Traceback",
        props: ['event']
    }
</script>

<style scoped>

</style>