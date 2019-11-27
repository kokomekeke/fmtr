export function attachSocketIOListeners(socketIO, store) {

    socketIO.on('host_diagnostics', (payload) => {
    });

    socketIO.on('system_clock', (payload) => {
        store.commit('SET_SYSTEM_CLOCK', payload);
    });

}