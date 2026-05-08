<template>
  <div class="page-container">
    <div class="page-header">
      <h2>My Appointments</h2>
      <select v-model="statusFilter" @change="fetchAppointments" class="filter-select">
        <option value="">All Appointments</option>
        <option value="Booked">Booked</option>
        <option value="Completed">Completed</option>
        <option value="Cancelled">Cancelled</option>
      </select>
    </div>

    <div class="appointments-list">
      <div v-for="apt in appointments" :key="apt.id" class="appointment-card">
        <div class="apt-content">
          <div class="apt-header">
            <h3>Dr. {{ apt.doctor_name }}</h3>
            <span :class="['status-badge', apt.status.toLowerCase()]">{{ apt.status }}</span>
          </div>
          <div class="apt-details">
            <p><strong>📅 Date:</strong> {{ apt.appointment_date }}</p>
            <p><strong>🕒 Time:</strong> {{ apt.appointment_time }}</p>
            <p><strong>📝 Reason:</strong> {{ apt.reason || 'N/A' }}</p>
          </div>
        </div>
        <div class="apt-actions" v-if="apt.status === 'Booked'">
          <button @click="showRescheduleModal(apt)" class="btn btn-edit">Reschedule</button>
          <button @click="cancelAppointment(apt.id)" class="btn btn-cancel">Cancel</button>
        </div>
      </div>
      <div v-if="appointments.length === 0" class="no-data">No appointments found</div>
    </div>

    <!-- Reschedule Modal -->
    <div v-if="showModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>Reschedule Appointment</h3>
          <button @click="closeModal" class="btn-close">×</button>
        </div>
        <form @submit.prevent="rescheduleAppointment" class="modal-form">
          <div class="current-info">
            <p><strong>Current Date:</strong> {{ selectedAppointment?.appointment_date }}</p>
            <p><strong>Current Time:</strong> {{ selectedAppointment?.appointment_time }}</p>
          </div>

          <div class="form-group">
            <label>New Date *</label>
            <input v-model="rescheduleForm.appointment_date" type="date" required :min="today" />
          </div>

          <div class="form-group">
            <label>New Time *</label>
            <input v-model="rescheduleForm.appointment_time" type="time" required />
          </div>

          <div v-if="error" class="error-message">{{ error }}</div>
          <div v-if="success" class="success-message">{{ success }}</div>

          <div class="modal-actions">
            <button type="button" @click="closeModal" class="btn btn-secondary">Cancel</button>
            <button type="submit" class="btn btn-primary" :disabled="loading">
              {{ loading ? 'Updating...' : 'Reschedule' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { patientAPI } from '@/services/api'

const appointments = ref([])
const statusFilter = ref('')
const showModal = ref(false)
const selectedAppointment = ref(null)
const loading = ref(false)
const error = ref('')
const success = ref('')

const rescheduleForm = ref({
  appointment_date: '',
  appointment_time: ''
})

const today = computed(() => {
  const date = new Date()
  return date.toISOString().split('T')[0]
})

const fetchAppointments = async () => {
  try {
    const response = await patientAPI.getAppointments()
    let filteredApts = response.data.appointments
    
    if (statusFilter.value) {
      filteredApts = filteredApts.filter(apt => apt.status === statusFilter.value)
    }
    
    appointments.value = filteredApts
  } catch (err) {
    console.error('Failed to fetch appointments:', err)
  }
}

const showRescheduleModal = (apt) => {
  selectedAppointment.value = apt
  rescheduleForm.value = {
    appointment_date: apt.appointment_date,
    appointment_time: apt.appointment_time
  }
  showModal.value = true
}

const rescheduleAppointment = async () => {
  try {
    loading.value = true
    error.value = ''
    success.value = ''

    await patientAPI.rescheduleAppointment(selectedAppointment.value.id, rescheduleForm.value)
    success.value = 'Appointment rescheduled successfully!'

    setTimeout(() => {
      closeModal()
      fetchAppointments()
    }, 1500)
  } catch (err) {
    error.value = err.response?.data?.error || 'Failed to reschedule appointment'
  } finally {
    loading.value = false
  }
}

const cancelAppointment = async (id) => {
  if (!confirm('Are you sure you want to cancel this appointment?')) return

  try {
    await patientAPI.cancelAppointment(id)
    fetchAppointments()
  } catch (err) {
    alert('Failed to cancel appointment')
  }
}

const closeModal = () => {
  showModal.value = false
  selectedAppointment.value = null
  rescheduleForm.value = { appointment_date: '', appointment_time: '' }
  error.value = ''
  success.value = ''
}

onMounted(() => {
  fetchAppointments()
})
</script>

<style scoped>
.page-container {
  max-width: 1200px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.page-header h2 {
  margin: 0;
  color: #2c3e50;
}

.filter-select {
  padding: 0.75rem;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
}

.appointments-list {
  display: grid;
  gap: 1.5rem;
}

.appointment-card {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.apt-content {
  flex: 1;
}

.apt-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.apt-header h3 {
  margin: 0;
  color: #2c3e50;
}

.status-badge {
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
}

.status-badge.booked {
  background: #e3f2fd;
  color: #1976d2;
}

.status-badge.completed {
  background: #e8f5e9;
  color: #388e3c;
}

.status-badge.cancelled {
  background: #ffebee;
  color: #d32f2f;
}

.apt-details p {
  margin: 0.5rem 0;
  color: #666;
}

.apt-details strong {
  color: #2c3e50;
}

.apt-actions {
  display: flex;
  gap: 0.5rem;
}

.btn {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-edit {
  background: #2196f3;
  color: white;
}

.btn-cancel {
  background: #f44336;
  color: white;
}

.no-data {
  padding: 3rem;
  text-align: center;
  color: #666;
  background: white;
  border-radius: 8px;
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 12px;
  width: 90%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem;
  border-bottom: 1px solid #e0e0e0;
}

.btn-close {
  background: none;
  border: none;
  font-size: 2rem;
  cursor: pointer;
  color: #666;
}

.modal-form {
  padding: 1.5rem;
}

.current-info {
  background: #f8f9fa;
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 1.5rem;
}

.current-info p {
  margin: 0.5rem 0;
  color: #2c3e50;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 600;
  color: #333;
}

.form-group input {
  width: 100%;
  padding: 0.75rem;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
}

.modal-actions {
  display: flex;
  gap: 1rem;
  margin-top: 1.5rem;
}

.modal-actions button {
  flex: 1;
}

.btn-primary {
  background: #3498db;
  color: white;
}

.btn-secondary {
  background: #95a5a6;
  color: white;
}

.error-message {
  background: #ffebee;
  color: #c62828;
  padding: 0.75rem;
  border-radius: 4px;
  margin-bottom: 1rem;
}

.success-message {
  background: #e8f5e9;
  color: #2e7d32;
  padding: 0.75rem;
  border-radius: 4px;
  margin-bottom: 1rem;
}
</style>
