const axios = window.axios;

export function killQueueJob (queueId, scheduleId) {
    return axios.post(`/job/kill/${queueId}/${scheduleId}`)
}

export function pauseOrResumeSchedulesInQueue(queueId, cmd) {
    return axios.post(`/api/queues/${queueId}/scheduling/${cmd}`)
}

export function getQueueAutomaticJobsState(queueId) {
    return axios.get(`/api/queues/${queueId}/scheduling`)
}

export function getWorkstationInfo() {
    return axios.get(`/api/services/system_diagnostics/info`)
}
