export const axios = window.axios;

export function killQueueJob (queueId, scheduleId) {
    return axios.post(`/job/kill/${queueId}/${scheduleId}`)
}

export function pauseOrResumeSchedulesInQueue(queueId) {
    return axios.get(`/api/services/queue_handler_${queueId}/toggle-automatic-jobs`)
}

export function toggleService(serviceSlug) {
    return axios.get(`/api/services/${serviceSlug}/toggle`)
}

export function getQueueAutomaticJobsState(queueId) {
    return axios.get(`/api/queues/${queueId}/scheduling`)
}

export function getQueueState(queueId) {
    return axios.get(`/api/queues/${queueId}`)
}

export function getDevices() {
    return axios.get('/api/services/is_working/devices')
}

export function getInstruments() {
    return axios.get('/api/services/is_working/instruments')
}

export function getEquipments() {
    return axios.get('/api/equipments')
}

export function getWorkstationInfo() {
    return axios.get(`/api/services/host_diagnostics/info`)
}

export function toggleAudio(equipmentSlug) {
    return axios.get(`/api/audio-toggle/${equipmentSlug}`)
}


/* Measure */
export function getMeasures(equipmentSlug, page, perPage, searchText) {
    return axios.get(`/api/measures`, {
        params: {
            'equipment_slug': equipmentSlug,
            'page':           page,
            'per_page':       perPage,
            'search_text':    searchText
        }
    })
}

export function scheduleMeasureNow(measureId) {
    return axios.post(`/measurements/${measureId}/schedule_now`)
}

export function getSchedules(measureId) {
    return axios.get(`/api/measure/schedules/${measureId}`)
}

export function getConfiguration(measureId) {
    return axios.get(`/api/measures/${measureId}/configuration`)
}

export function getConfigurationView(measureId) {
    return axios.get(`/view/measure/configuration/${measureId}`)
}

export async function deleteMeasures(measureIds) {
    return await axios.delete(`/api/measures`, {
        data: {
            measureIds: measureIds
        }
    });
}

export function getResults(measureId, page, perPage, begin, end) {
    return axios.get(`/api/measures/${measureId}/runs?page=${page}&per_page=${perPage}&begin=${begin}&end=${end}`)
}

export function getSchedulesByQueueId(queueId, windowSize) {
    return axios.get(`/api/queues/${queueId}/schedules?window_size=${windowSize}`)
}