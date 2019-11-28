import Vue from 'vue'
import vueCustomElement from 'vue-custom-element'

import ElementUI from 'element-ui';

import store from './store';
import router from './router';
import locale from 'element-ui/lib/locale/lang/hu';
import MeasureIndexView from './views/MeasureIndexView/index.vue';
import DateTimeRangePicker from './components/DateTimeRangePicker.vue';
import LoggedInUsers from './components/LoggedInUsers.vue';
import SystemClock from './components/SystemClock.vue';
import StatusNavBar from './components/StatusNavBar/index.vue';
import SettingsView from './views/SettingsView/index.vue';
import EventLogView from './views/EventLogView/index.vue';
import TimeSeriesView from './views/TimeSeriesView.vue';
import QueueWidget from './components/QueueWidget.vue';
import HomeView from './views/HomeView/index.vue';
import TopMenuBar from './components/TopMenuBar/index.vue';
import RightDrawer from './components/RightDrawer.vue';
import BaseView from './views/BaseView.vue';

import './styles/fmeter.scss';
import {attachSocketIOListeners} from "./store/socketIOListeners";



// Setup Vue Globals
Vue.use(ElementUI, { locale });
Vue.use(ElementUI);
Vue.use(vueCustomElement);


// Vue.prototype.$router = router;
Vue.prototype.$store = store;
Vue.prototype._ = window._;
Vue.prototype.$socketIO = window.socketIO;
Vue.prototype.$axios = window.axios;
Vue.prototype.$storage = window.storage;

attachSocketIOListeners(socketIO, store);

/* Registering top level Vue elements as custom element */

// Components
BaseView.router = router;
TopMenuBar.router = router;
StatusNavBar.router = router;

Vue.customElement('base-view', BaseView, {});
Vue.customElement('right-drawer', RightDrawer, {});
Vue.customElement('top-menu-bar', TopMenuBar, {});
Vue.customElement('status-nav-bar', StatusNavBar, {});
Vue.customElement('system-clock', SystemClock, {});
Vue.customElement('logged-in-users', LoggedInUsers, {});
Vue.customElement('date-time-range-picker', DateTimeRangePicker, {});
Vue.customElement('queue-widget', QueueWidget, {});

// Views
Vue.customElement('home-view', HomeView, {});
Vue.customElement('time-series-view', TimeSeriesView, {});
Vue.customElement('event-log-view', EventLogView, {});
Vue.customElement('settings-view', SettingsView, {});
Vue.customElement('measure-index-view', MeasureIndexView, {});
