export function attachSocketIOListeners(socketIO, s) {
    /*
     All global socketIO listeners should be registered here.
    */
    socketIO.on('host_diagnostics', payload => s.commit('SET_SERVICES', payload.services));
    socketIO.on('system_clock', payload => s.commit('SYNC_SYSTEM_CLOCK', payload));
}
