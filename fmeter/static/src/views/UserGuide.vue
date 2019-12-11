<template>
    <div>
        <el-button
            @click="visible = true"
            type="text"
            size="small"
            icon="el-icon-question"
        />
        <el-dialog
            :title="_('Guide')"
            :visible.sync="visible"
            width="70%"
        >
            <el-collapse v-model="activeName" accordion>
              <el-collapse-item :title="_('manual export')" name="1">
                  <video controls>
                      <source src="/static/media/export.mp4" type="video/mp4">
                  </video>
              </el-collapse-item>
            </el-collapse>
        </el-dialog>
    </div>
</template>

<script>
    export default {
        name: "UserGuide",
        data() {
            return {
                visible: false,
                activeName: 1
            }
        }
    }
</script>

<style scoped>
    video {
      width: 100%    !important;
      height: auto   !important;
    }
</style>