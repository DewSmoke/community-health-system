import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000
})

// 请求拦截器
api.interceptors.request.use(
  config => {
    const user = localStorage.getItem('user')
    if (user) {
      const userData = JSON.parse(user)
      config.headers['Authorization'] = `Bearer ${userData.user_id}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  response => {
    return response
  },
  error => {
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const residentApi = {
  getList: (params) => api.get('/residents/', { params }),
  getById: (id) => api.get(`/residents/${id}`),
  create: (data) => api.post('/residents/', data),
  update: (id, data) => api.put(`/residents/${id}`, data),
  delete: (id) => api.delete(`/residents/${id}`),
  exportCsv: () => api.get('/residents/export/csv', { responseType: 'blob' }),
  importCsv: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/residents/import/csv', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  }
}

export const healthCheckApi = {
  getList: (params) => api.get('/health-checks/', { params }),
  getById: (id) => api.get(`/health-checks/${id}`),
  create: (data) => api.post('/health-checks/', data),
  update: (id, data) => api.put(`/health-checks/${id}`, data),
  delete: (id) => api.delete(`/health-checks/${id}`),
  exportCsv: (params) => api.get('/health-checks/export/csv', { params, responseType: 'blob' }),
  getReport: (residentId, days) => api.get(`/health-checks/report/${residentId}`, { params: { days } })
}

export const medicalHistoryApi = {
  getList: (params) => api.get('/medical-histories/', { params }),
  getById: (id) => api.get(`/medical-histories/${id}`),
  create: (data) => api.post('/medical-histories/', data),
  update: (id, data) => api.put(`/medical-histories/${id}`, data),
  delete: (id) => api.delete(`/medical-histories/${id}`)
}

export const appointmentApi = {
  getList: (params) => api.get('/appointments/', { params }),
  getById: (id) => api.get(`/appointments/${id}`),
  create: (data) => api.post('/appointments/', data),
  update: (id, data) => api.put(`/appointments/${id}`, data),
  delete: (id) => api.delete(`/appointments/${id}`),
  getCalendar: (params) => api.get('/appointments/calendar', { params }),
  getAvailableSlots: (params) => api.get('/appointments/available-slots', { params }),
  getWorkSchedules: (params) => api.get('/appointments/work-schedules', { params }),
  createWorkSchedule: (data) => api.post('/appointments/work-schedules', data),
  updateWorkSchedule: (id, data) => api.put(`/appointments/work-schedules/${id}`, data),
  deleteWorkSchedule: (id) => api.delete(`/appointments/work-schedules/${id}`),
  getStatistics: (params) => api.get('/appointments/statistics', { params })
}

export const statisticsApi = {
  getAgeDistribution: () => api.get('/statistics/age-distribution'),
  getIndicatorAverages: () => api.get('/statistics/indicator-averages'),
  getAbnormalCount: () => api.get('/statistics/abnormal-count'),
  getOverview: () => api.get('/statistics/overview')
}

export const alertApi = {
  getList: (params) => api.get('/alerts/', { params })
}

export const healthKnowledgeApi = {
  getList: (params) => api.get('/health-knowledge/', { params }),
  getById: (id) => api.get(`/health-knowledge/${id}`),
  create: (data) => api.post('/health-knowledge/', data),
  update: (id, data) => api.put(`/health-knowledge/${id}`, data),
  delete: (id) => api.delete(`/health-knowledge/${id}`),
  getCategories: () => api.get('/health-knowledge/categories')
}

export const consultationApi = {
  getList: (params) => api.get('/consultations/', { params }),
  getById: (id) => api.get(`/consultations/${id}`),
  create: (data) => api.post('/consultations/', data),
  reply: (id, data) => api.put(`/consultations/${id}/reply`, data),
  delete: (id) => api.delete(`/consultations/${id}`),
  updateStatus: (id, data) => api.put(`/consultations/${id}/status`, data),
  getMessages: (id) => api.get(`/consultations/${id}/messages`),
  sendMessage: (id, data) => api.post(`/consultations/${id}/messages`, data),
  markMessageRead: (messageId) => api.put(`/consultations/messages/${messageId}/read`),
  getStats: () => api.get('/consultations/stats'),
  getOnlineDoctors: () => api.get('/consultations/online-doctors'),
  getSchedules: (params) => api.get('/consultations/schedules', { params }),
  getTodaySchedules: () => api.get('/consultations/schedules/today'),
  createSchedule: (data) => api.post('/consultations/schedules', data),
  updateSchedule: (id, data) => api.put(`/consultations/schedules/${id}`, data),
  deleteSchedule: (id) => api.delete(`/consultations/schedules/${id}`)
}

export const medicineApi = {
  getList: (params) => api.get('/medicines/', { params }),
  getById: (id) => api.get(`/medicines/${id}`),
  create: (data) => api.post('/medicines/', data),
  update: (id, data) => api.put(`/medicines/${id}`, data),
  delete: (id) => api.delete(`/medicines/${id}`),
  getCategories: () => api.get('/medicines/categories')
}

export const userApi = {
  getList: (params) => api.get('/users/', { params }),
  login: (data) => api.post('/users/login', data),
  getDoctors: () => api.get('/users/doctors')
}

export default api

