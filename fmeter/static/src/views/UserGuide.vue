<template>
    <div>
        <el-button
            id="indicator"
            @click="visible = true"
            type="text"
            size="medium"
            icon="el-icon-question"
        />
        <el-dialog
            :title="_('Guide')"
            :visible.sync="visible"
            fullscreen
        >
            <el-tabs class="tabs" tab-position="left">
              <el-tab-pane :label="_('manual export')">
                <video controls>
                    <source src="/static/media/export.mp4" type="video/mp4">
                </video>
              </el-tab-pane>
            </el-tabs>

        </el-dialog>
    </div>
</template>

<script>
    export default {
        name: "UserGuide",
        data() {
            return {
                visible: false
            }
        }
    }
</script>

<style scoped>
    #indicator {
        padding-top: 18px;
        font-size: 18px;
        color: white;
    }

    video {
      width: 100%    !important;
      height: auto   !important;
    }

    .tabs {
        height: 100%;
    }
</style>