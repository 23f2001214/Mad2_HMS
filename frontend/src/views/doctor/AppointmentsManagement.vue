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
        <div class="apt-info">
          <div class="apt-row">
            <strong>Patient:</strong>
            <span>{{ apt.patient_name }}</span>
          </div>
          <div class="apt-row">
            <strong>Date & Time:</strong>
            <span>{{ apt.appointment_date }} at {{ apt.appointment_time }}</span>
          </div>
          <div class="apt-row">
            <strong>Reason:</strong>
            <span>{{ apt.reason || 'N/A' }}</span>
          </div>
          <div class="apt-row">
            <strong>Status:</strong>
            <span :class="['status-badge', apt.status.toLowerCase()]">{{ apt.status }}</span>
          </div>
        </div>
        <div class="apt-actions" v-if="apt.status === 'Booked'">
          <button @click="showCompleteModal(apt)" class="btn btn-complete">Complete</button>
          <button @click="cancelAppointment(apt.id)" class="btn btn-cancel">Cancel</button>
        </div>
      </div>
      <div v-if="appointments.length === 0" class="no-data">No appointments found</div>
    </div>

    <!-- Complete Appointment Modal -->
    <div v-if="showModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>Complete Appointment</h3>
          <button @click="closeModal" class="btn-close">×</button>
        </div>
        <form @submit.prevent="completeAppointment" class="modal-form">
          <div class="form-group">
            <label>Patient: {{ selectedAppointment?.patient_name }}</label>
          </div>
          
          <div class="form-group">
            <label>Diagnosis *</label>
            <textarea v-model="treatmentForm.diagnosis" rows="3" required></textarea>
          </div>

          <div class="form-group">
            <label>Prescription</label>
            <textarea v-model="treatmentForm.prescription" rows="3"></textarea>
          </div>

          <div class="form-group">
            <label>Notes</label>
            <textarea v-model="treatmentForm.notes" rows="2"></textarea>
          </div>

          <div class="form-group">
            <label>Next Visit Date</label>
            <input v-model="treatmentForm.next_visit_date" type="date" />
          </div>

          <div v-if="error" class="error-message">{{ error }}</div>
          <div v-if="success" class="success-message">{{ success }}</div>

          <div class="modal-actions">
            <button type="button" @click="closeModal" class="btn btn-secondary">Cancel</button>
            <button type="submit" class="btn btn-primary" :disabled="loading">
              {{ loading ? 'Saving...' : 'Complete Appointment' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { doctorAPI } from '@/services/api'

const appointments = ref([])
const statusFilter = ref('')
const showModal = ref(false)
const selectedAppointment = ref(null)
const loading = ref(false)
const error = ref('')
const success = ref('')

const treatmentForm = ref({
  diagnosis: '',
  prescription: '',
  notes: '',
  next_visit_date: ''
})

const fetchAppointments = async () => {
  try {
    const response = await doctorAPI.getAppointments(statusFilter.value)
    appointments.value = response.data.appointments
  } catch (err) {
    console.error('Failed to fetch appointments:', err)
  }
}

const showCompleteModal = (apt) => {
  selectedAppointment.value = apt
  showModal.value = true
}

const completeAppointment = async () => {
  try {
    loading.value = true
    error.value = ''
    success.value = ''

    await doctorAPI.completeAppointment(selectedAppointment.value.id, treatmentForm.value)
    success.value = 'Appointment completed successfully!'

    setTimeout(() => {
      closeModal()
      fetchAppointments()
    }, 1500)
  } catch (err) {
    error.value = err.response?.data?.error || 'Failed to complete appointment'
  } finally {
    loading.value = false
  }
}

const cancelAppointment = async (id) => {
  if (!confirm('Are you sure you want to cancel this appointment?')) return

  try {
    await doctorAPI.cancelAppointment(id)
    fetchAppointments()
  } catch (err) {
    alert('Failed to cancel appointment')
  }
}

const closeModal = () => {
  showModal.value = false
  selectedAppointment.value = null
  treatmentForm.value = {
    diagnosis: '',
    prescription: '',
    notes: '',
    next_visit_date: ''
  }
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
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.apt-info {
  flex: 1;
}

.apt-row {
  display: flex;
  gap: 1rem;
  margin-bottom: 0.75rem;
}

.apt-row strong {
  color: #2c3e50;
  min-width: 120px;
}

.apt-row span {
  color: #666;
}

.status-badge {
  padding: 0.25rem 0.75rem;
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

.btn-complete {
  background: #4caf50;
  color: white;
}

.btn-cancel {
  background: #f44336;
  color: white;
}

.no-data {
  padding: 2rem;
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
  max-width: 600px;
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

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 600;
  color: #333;
}

.form-group input,
.form-group textarea {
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
  background: #16a085;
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
