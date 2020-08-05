import VueRouter from 'vue-router';
import Vue from 'vue';

Vue.use(VueRouter);


const routes = [
    {
        path: '/',
        redirect: { name: 'dashboard'}
    },
    {
        path: '/login',
        name: 'login',
        component: () => import('./views/LoginView/index.vue'),
        meta: {
            title: _('Login')
        }
    },
    {
        path: '/dashboard',
        name: 'dashboard',
        component: () => import('./views/HomeView/index.vue'),
        meta: {
            title: _('Dashboard')
        }
    },
    {
        path: '/schedules',
        name: 'schedules',
        component: () => import('./views/SchedulesView/index.vue'),
        meta: {
            title: _('Schedules')
        }
    },
    {
        path: '/event-log',
        name: 'event-log',
        component: () => import('./views/EventLogView/index.vue'),
        meta: {
            title: _('Event log')
        }
    },
    {
        path: '/measurements/:slug',
        name: 'measurements',
        component: () => import('./views/MeasureIndexView/index.vue')
    },
    {
        path: '/timeseries/:measure_id',
        name: 'timeseries',
        component: () => import('./views/TimeSeriesView/index.vue')
    },
    {
        path: '/settings',
        name: 'settings',
        component: () => import('./views/SettingsView/index.vue'),
        meta: {
            title: _('Settings')
        }
    },
    {
        path: '/under-the-hood',
        name: 'under-the-hood',
        component: () => import('./views/UnderTheHoodView/index.vue'),
        meta: {
            title: _('Under the hood')
        }
    }
];


const router = new VueRouter({
    routes
});

/* Setting ajax title */
router.beforeEach((to, from, next) => {
    document.title = `${to.meta.title ? to.meta.title:''} — FMeter`;
    next()
});

export default router;