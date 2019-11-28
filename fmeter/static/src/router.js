import VueRouter from 'vue-router';
import Vue from 'vue';

Vue.use(VueRouter);


const routes = [
    {
        path: '/dashboard',
        component: () => import('./views/HomeView/index.vue'),
        meta: {
            title: _('Dashboard')
        }
    },
    {
        path: '/measurements/:slug',
        name: 'measurements',
        component: () => import('./views/MeasureIndexView/index.vue')
    },
];


const router = new VueRouter({
    routes
});

/* Setting ajax title */
router.beforeEach((to, from, next) => {
    document.title = `${to.meta.title} — FMeter`;
    next()
});

export default router;