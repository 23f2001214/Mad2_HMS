import axios from 'axios'

const API_URL = '/api'

// Create axios instance
const apiClient = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Add token to requests
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Handle response errors
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// Auth APIs
export const authAPI = {
  login: (credentials) => apiClient.post('/auth/login', credentials),
  register: (data) => apiClient.post('/auth/register', data),
  logout: () => apiClient.post('/auth/logout'),
  getCurrentUser: () => apiClient.get('/auth/me')
}

// Admin APIs
export const adminAPI = {
  getDashboard: () => apiClient.get('/admin/dashboard'),
  getDoctors: () => apiClient.get('/admin/doctors'),
  addDoctor: (data) => apiClient.post('/admin/doctors', data),
  updateDoctor: (id, data) => apiClient.put(`/admin/doctors/${id}`, data),
  deleteDoctor: (id) => apiClient.delete(`/admin/doctors/${id}`),
  getPatients: () => apiClient.get('/admin/patients'),
  deletePatient: (id) => apiClient.delete(`/admin/patients/${id}`),
  getAppointments: () => apiClient.get('/admin/appointments'),
  searchDoctors: (query) => apiClient.get(`/admin/search/doctors?q=${query}`),
  searchPatients: (query) => apiClient.get(`/admin/search/patients?q=${query}`),
  getDepartments: () => apiClient.get('/admin/departments')
}

// Doctor APIs
export const doctorAPI = {
  getDashboard: () => apiClient.get('/doctor/dashboard'),
  getAppointments: (status) => apiClient.get(`/doctor/appointments${status ? `?status=${status}` : ''}`),
  completeAppointment: (id, data) => apiClient.post(`/doctor/appointments/${id}/complete`, data),
  cancelAppointment: (id) => apiClient.post(`/doctor/appointments/${id}/cancel`),
  getPatients: () => apiClient.get('/doctor/patients'),
  getPatientHistory: (id) => apiClient.get(`/doctor/patients/${id}/history`),
  getAvailability: () => apiClient.get('/doctor/availability'),
  setAvailability: (data) => apiClient.post('/doctor/availability', data)
}

// Patient APIs
export const patientAPI = {
  getDashboard: () => apiClient.get('/patient/dashboard'),
  updateProfile: (data) => apiClient.put('/patient/profile', data),
  getDepartments: () => apiClient.get('/patient/departments'),
  searchDoctors: (params) => apiClient.get('/patient/doctors', { params }),
  getDoctorDetails: (id) => apiClient.get(`/patient/doctors/${id}`),
  getDoctorAvailability: (id) => apiClient.get(`/patient/doctors/${id}/availability`),
  bookAppointment: (data) => apiClient.post('/patient/appointments', data),
  getAppointments: () => apiClient.get('/patient/appointments'),
  rescheduleAppointment: (id, data) => apiClient.put(`/patient/appointments/${id}`, data),
  cancelAppointment: (id) => apiClient.delete(`/patient/appointments/${id}`),
  getTreatmentHistory: () => apiClient.get('/patient/history'),
  exportTreatments: () => apiClient.post('/patient/export/treatments'),
  checkExportStatus: (taskId) => apiClient.get(`/patient/export/status/${taskId}`),
  exportTreatmentsDirect: () => apiClient.get('/patient/export/treatments/direct', { responseType: 'blob' })
}

export default apiClient
