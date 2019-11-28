import {axios} from '../../common/api.js';

export default {
        state: {
            rightDrawer: false
        },
        mutations: {

            SET_RIGHT_DRAWER: (state, value) => {
                state.rightDrawer = value;
            }

        },
        actions: {

            setRightDrawer({commit}, value) {
                commit('SET_RIGHT_DRAWER', value);
            }

        }
}