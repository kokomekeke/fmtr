const axios = window.axios;

export function killQueueJob (queueId, scheduleId) {
    return axios.post(`/job/kill/${queueId}/${scheduleId}`)
}

export function pauseOrResumeSchedulesInQueue(queueId, cmd) {
    return axios.post(`/api/queues/${queueId}/scheduling/${cmd}`)
}

export function getSchedules() {
    return axios.get(`/api/schedules`)
}

export function getWorkstationInfo() {
    return axios.get(`/api/workstation-info`)
}