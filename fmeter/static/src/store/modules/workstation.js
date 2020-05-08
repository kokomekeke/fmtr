import {axios} from '../../common/api.js';

export default {
    state: {
        equipments: [],
        loggedInUsers: [],
        queueIds: [],
        name: '',
        slug: '',
        errorReportingTel: '',
        errorReportingEmail: '',
        isStorage: false,
        systemClock: 0,
        services: {}
    },
    mutations: {

        SET_EQUIPMENTS: (state, equipments) => {
            state.equipments = equipments;
        },

        SET_WORKSTATION_NAME: (state, name) => {
            state.name = name;
        },

        SET_SLUG: (state, slug) => {
            state.slug = slug;
        },

        SET_IS_STORAGE: (state, isStorage) => {
            state.isStorage = isStorage;
        },

        SET_LOGGED_IN_USERS: (state, loggedInUsers) => {
            state.loggedInUsers = loggedInUsers;
        },

        SYNC_SYSTEM_CLOCK: (state, timestamp) => {
            state.systemClock = timestamp;
        },

        SET_QUEUE_IDS: (state, queueIds) => {
            state.queueIds = queueIds;
        },

        SET_SERVICES: (state, services) => {
            state.services = services;
        }
    },
    actions: {

        getWorkstation({commit}) {
            axios.get('/api/workstation').then(response => {
                // commit('SET_ID', response.data.id);
                commit('SET_WORKSTATION_NAME', response.data.name);
                commit('SET_SLUG', response.data.slug);
                commit('SET_IS_STORAGE', response.data.isStorage);
                commit('SET_LOGGED_IN_USERS', response.data.loggedInUsers);
                commit('SYNC_SYSTEM_CLOCK', response.data.systemClock);
                commit('SET_QUEUE_IDS', response.data.queue_ids);
                commit('SET_SERVICES', response.data.services);
                // commit('SET_ERROR_REPORTING_EMAIL', response.data.error_reporting_email);
                // commit('SET_ERROR_REPORTING_TEL', response.data.error_reporting_tel);
            }).catch(error => console.error(error));
        },

        getEquipments({commit}) {
            axios.get('/api/equipments').then(response => {
                commit('SET_EQUIPMENTS', response.data);
            }).catch(error => console.error(error));
        },

    }
}