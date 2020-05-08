export function attachSocketIOListeners(socketIO, s) {
    /*
     All global socketIO listeners should be registered here.
    */
    socketIO.on('host_diagnostics', payload => s.commit('SET_SERVICES', payload.services));
    socketIO.on('system_clock', payload => s.commit('SYNC_SYSTEM_CLOCK', payload));

    socketIO.on('std_err', (payload) => {

        console.error(payload.message);

        dispatchEvent(new CustomEvent("current_meas_state_changed", {
            composed: true,
            bubbles: true,
            detail: {
                job_running: false
            }
        }));

    });
}
