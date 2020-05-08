<template>
    <el-card>
        <span slot="header" class="sgx-blue-header-text">{{_('modify password')}}</span>
        <el-form :model="form" status-icon :rules="rules" ref="ruleForm" label-width="120px">
            <el-form-item :label="_('Current')" prop="current">
                <el-input size="mini" type="password" v-model="form.current" autocomplete="off"></el-input>
            </el-form-item>
            <el-form-item :label="_('Password')" prop="pass">
                <el-input size="mini" type="password" v-model="form.pass" autocomplete="off"></el-input>
            </el-form-item>
            <el-form-item :label="_('Confirm')" prop="checkPass">
                <el-input size="mini" type="password" v-model="form.checkPass" autocomplete="off"></el-input>
            </el-form-item>
            <el-form-item>
                <el-button
                    type="primary"
                    size="small"
                    @click="submitForm('ruleForm')"
                >{{_('modify password')}}</el-button>
            </el-form-item>
        </el-form>
    </el-card>
</template>

<script>
  export default {
    data() {
      let validatePass = (rule, value, callback) => {
        if (value === '') {
          callback(new Error('Please input the password'));
        } else {
          if (this.form.checkPass !== '') {
            this.$refs.ruleForm.validateField('checkPass');
          }
          callback();
        }
      };
      let validatePass2 = (rule, value, callback) => {
        if (value === '') {
          callback(new Error('Please input the password again'));
        } else if (value !== this.form.pass) {
          callback(new Error('Two inputs don\'t match!'));
        } else {
          callback();
        }
      };
      return {
        form: {
          current: '',
          pass: '',
          checkPass: ''
        },
        rules: {
          pass: [
            { validator: validatePass, trigger: 'blur' }
          ],
          checkPass: [
            { validator: validatePass2, trigger: 'blur' }
          ]
        }
      };
    },
    methods: {
      submitForm(formName) {
        this.$refs[formName].validate((valid) => {
          if (valid) {

              this.$axios.patch('/api/user/modify-password', {

                  'current_password': this.form.current,
                  'new_password':     this.form.pass

              }).then(response => {

                  this.$notify.success(response.data.message);

              }).catch(error => {

                  if (error.response.status === 401) {
                      this.$notify.error(error.response.data.message);
                  }
                  console.error(error);

              });

          } else {
            console.log('error submit!!');
            return false;
          }
        });
      },
      resetForm(formName) {
        this.$refs[formName].resetFields();
      }
    }
  }
</script>

<style scoped>

</style>