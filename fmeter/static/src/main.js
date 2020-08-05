import Vue from 'vue'
import vueCustomElement from 'vue-custom-element'

import ElementUI from 'element-ui';

import store from './store';
import router from './router';
import locale from 'element-ui/lib/locale/lang/hu';
import DateTimeRangePicker from './components/DateTimeRangePicker.vue';
import StatusNavBar from './layout/StatusNavBar/index.vue';
import TimeSeriesView from './views/TimeSeriesView/WaterfallView.vue';
import QueueWidget from './components/QueueWidget.vue';
import TopMenuBar from './layout/TopMenuBar/index.vue';
import Footer from './layout/Footer/index.vue';
import SideDrawer from './layout/SideDrawer/index.vue';
import BaseView from './views/BaseView.vue';
import LoginView from './views/LoginView/index.vue';
import DevDrawer from './components/DevDrawer.vue';

import './styles/fmeter.scss';
import {attachSocketIOListeners} from "./store/socketIOListeners";




// Setup Vue Globals
Vue.component('dev-drawer', DevDrawer);
Vue.use(ElementUI, { locale });
Vue.use(ElementUI);
Vue.use(vueCustomElement);


// Vue.prototype.$router = router;
Vue.prototype.$store = store;
Vue.prototype._ = window._;
Vue.prototype.$socketIO = window.socketIO;
Vue.prototype.$axios = window.axios;
Vue.prototype.$http = window.axios;
Vue.prototype.$storage = window.storage;
Vue.prototype.$nav = function(url) {
    window.location.href = url;
};

/* Handling 401 */
Vue.prototype.$http.interceptors.response.use(function (response) {
  return response
}, function (error) {
  console.log(error.response.data)
  if (error.response.data.error.statusCode === 401) {
    router.push('/login')
  }
  return Promise.reject(error)
})

attachSocketIOListeners(socketIO, store);

/* Registering top level Vue elements as custom element */

// Components
BaseView.router = router;
TopMenuBar.router = router;
StatusNavBar.router = router;
SideDrawer.router = router;

Vue.customElement('base-view', BaseView, {});
Vue.customElement('side-drawer', SideDrawer, {});
Vue.customElement('top-menu-bar', TopMenuBar, {});
Vue.customElement('status-nav-bar', StatusNavBar, {});
Vue.customElement('bottom-footer', Footer);

Vue.customElement('date-time-range-picker', DateTimeRangePicker, {});
Vue.customElement('queue-widget', QueueWidget, {});

// Views
Vue.customElement('time-series-view', TimeSeriesView, {});
Vue.customElement('login-view', LoginView, {});