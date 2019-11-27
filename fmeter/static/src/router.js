import VueRouter from 'vue-router';
import Vue from 'vue';
Vue.use(VueRouter);

import LoggedInUsers from "./components/LoggedInUsers.vue";

import HomeView from './views/HomeView/index.vue';

// 2. Define some routes
// Each route should map to a component. The "component" can
// either be an actual component constructor created via
// `Vue.extend()`, or just a component options object.
// We'll talk about nested routes later.
const routes = [
  { path: '/dashboard', component: HomeView },
  {
    path: '/measurements/:slug',
    name: 'measurements',
    component: () => import('./views/MeasureIndexView/index.vue')
  },
];


export default new VueRouter({
  routes
})