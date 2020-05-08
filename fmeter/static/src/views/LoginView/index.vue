<template>
  <div class="wrapper">
    <el-card class="login-box">

      <span class="title">FMeter <small>{{ _('station') }}</small></span>


      <el-form
        class="login-form"
        :model="model"
        :rules="rules"
        ref="form"
        @submit.native.prevent="login"
      >
        <el-form-item prop="username">
          <el-input
            v-model="model.username"
            :placeholder="_('username')"
            prefix-icon="fas el-icon-fa-user"
          ></el-input>
        </el-form-item>
        <el-form-item prop="password">
          <el-input
            v-model="model.password"
            :placeholder="_('password')"
            type="password"
            prefix-icon="fas el-icon-fa-lock"
          ></el-input>
        </el-form-item>
        <el-form-item>
          <el-select class="stretch" v-model="model.server" placeholder="Select">
          <el-option
            v-for="item in servers"
            :key="item.value"
            :label="item.label"
            :value="item.value">
            <span style="float: left">{{ item.label }}</span>
            <span style="float: right; color: #8492a6; font-size: 13px">{{ item.value }}</span>
          </el-option>
        </el-select>
        </el-form-item>
        <el-form-item>
          <el-button
            :loading="loading"
            class="stretch"
            type="primary"
            native-type="submit"
            block
          >{{_('Login')}}</el-button>
        </el-form-item>
      </el-form>
      <el-divider></el-divider>
      <div>version</div>
    </el-card>
  </div>
</template>

<script>
export default {
  name: "login",
  data() {
    return {
      servers: [
        {
          value: '10.0.2.1',
          label: 'KHRH'
        },
        {
          value: '10.0.2.3',
          label: 'STORAGE'
        },
      ],


      validCredentials: {
        username: "lightscope",
        password: "lightscope"
      },
      model: {
        username: "",
        password: "",
        server: "10.0.2.1"
      },
      loading: false,
      rules: {
        username: [
          {
            required: true,
            message: "Username is required",
            trigger: "blur"
          },
          {
            min: 4,
            message: "Username length should be at least 5 characters",
            trigger: "blur"
          }
        ],
        password: [
          { required: true, message: "Password is required", trigger: "blur" },
          {
            min: 5,
            message: "Password length should be at least 5 characters",
            trigger: "blur"
          }
        ]
      }
    };
  },
  methods: {
    simulateLogin() {
      return new Promise(resolve => {
        setTimeout(resolve, 800);
      });
    },
    async login() {
      let valid = await this.$refs.form.validate();
      if (!valid) {
        return;
      }
      this.loading = true;
      await this.simulateLogin();
      this.loading = false;
      if (
        this.model.username === this.validCredentials.username &&
        this.model.password === this.validCredentials.password
      ) {
        this.$message.success("Login successfull");
      } else {
        this.$message.error("Username or password is invalid");
      }
    }
  }
};
</script>

<style lang="scss">
  :root {
    background: #050457;
    font-size: 16px;
    margin: 0;
  }

  .stretch {
    width: 100%;
  }

  .wrapper {
    height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .title {

    color: rgb(5, 4, 87);
    font-family: font-dotmatrix;
    font-size: 5em;
    font-weight: 100;
    text-align: center;

      small {
        font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
        font-size: 0.3em;
        text-transform: uppercase;
        font-weight: 300;
        text-align: center;
      }

  }

  .login-box {
    width: 40%;
  }

</style>
