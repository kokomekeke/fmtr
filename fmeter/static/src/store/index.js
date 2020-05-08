import Vue from 'vue';
import Vuex from 'vuex';

import user from './modules/user.js';
import layout from './modules/layout.js';
import workstation from './modules/workstation.js';

Vue.use(Vuex);
export default new Vuex.Store({
  modules: {
    workstation,
    layout,
    user
  }
});
