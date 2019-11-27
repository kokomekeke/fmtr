import {axios} from '../../common/api.js';

export default {
        state: {
            username: '',
            isAdmin: false
        },
        mutations: {

            SET_USERNAME: (state, username) => {
                state.username = username;
            },

            SET_IS_ADMIN: (state, isAdmin) => {
                state.isAdmin = isAdmin;
            }

        },
        actions: {

            getUser({commit}) {
                axios.get('/api/user').then(response => {
                    commit('SET_USERNAME', response.data.username);
                    commit('SET_IS_ADMIN', response.data.isAdmin);
                }).catch(error => console.error(error));
            }

        }
}