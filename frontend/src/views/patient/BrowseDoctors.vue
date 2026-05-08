<template>
  <div class="page-container">
    <div class="page-header">
      <h2>Find Doctors</h2>
    </div>

    <!-- Search & Filter -->
    <div class="search-section">
      <div class="search-bar">
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search by specialization..."
          @input="handleSearch"
        />
        <button @click="handleSearch" class="btn btn-search">Search</button>
      </div>
      <select v-model="departmentFilter" @change="handleFilter" class="filter-select">
        <option value="">All Departments</option>
        <option v-for="dept in departments" :key="dept.id" :value="dept.id">
          {{ dept.name }}
        </option>
      </select>
    </div>

    <!-- Doctors Grid -->
    <div class="doctors-grid">
      <div v-for="doctor in doctors" :key="doctor.id" class="doctor-card">
        <div class="doctor-info">
          <div class="doctor-avatar">👨‍⚕️</div>
          <h3>{{ doctor.full_name }}</h3>
          <p class="specialization">{{ doctor.specialization }}</p>
          <p class="department">{{ doctor.department }}</p>
          <p class="experience">{{ doctor.experience_years }} years experience</p>
          <p class="qualification">{{ doctor.qualification }}</p>
        </div>
        <div class="doctor-actions">
          <button @click="viewAvailability(doctor)" class="btn btn-primary">Check Availability</button>
        </div>
      </div>
      <div v-if="doctors.length === 0" class="no-data">No doctors found</div>
    </div>

    <!-- Availability & Book Modal -->
    <div v-if="showAvailModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content large" @click.stop>
        <div class="modal-header">
          <h3>{{ selectedDoctor?.full_name }} - Availability</h3>
          <button @click="closeModal" class="btn-close">×</button>
        </div>
        <div class="modal-body">
          <div v-if="availability.length > 0" class="availability-grid">
            <div v-for="slot in availability" :key="slot.id" class="slot-card" @click="selectSlot(slot)">
              <div class="slot-date">{{ formatDate(slot.date) }}</div>
              <div class="slot-time">{{ slot.start_time }} - {{ slot.end_time }}</div>
              <button class="btn btn-book">Book</button>
            </div>
          </div>
          <div v-else class="no-data">No availability for next 7 days</div>
        </div>
      </div>
    </div>

    <!-- Book Appointment Modal -->
    <div v-if="showBookModal" class="modal-overlay" @click="closeBookModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>Book Appointment</h3>
          <button @click="closeBookModal" class="btn-close">×</button>
        </div>
        <form @submit.prevent="bookAppointment" class="modal-form">
          <div class="booking-info">
            <p><strong>Doctor:</strong> {{ selectedDoctor?.full_name }}</p>
            <p><strong>Date:</strong> {{ selectedSlot?.date }}</p>
            <p><strong>Available:</strong> {{ selectedSlot?.start_time }} - {{ selectedSlot?.end_time }}</p>
          </div>

          <div class="form-group">
            <label>Appointment Time *</label>
            <input v-model="bookingForm.appointment_time" type="time" required 
              :min="selectedSlot?.start_time" :max="selectedSlot?.end_time" />
          </div>

          <div class="form-group">
            <label>Reason for Visit</label>
            <textarea v-model="bookingForm.reason" rows="3"></textarea>
          </div>

          <div v-if="error" class="error-message">{{ error }}</div>
          <div v-if="success" class="success-message">{{ success }}</div>

          <div class="modal-actions">
            <button type="button" @click="closeBookModal" class="btn btn-secondary">Cancel</button>
            <button type="submit" class="btn btn-primary" :disabled="loading">
              {{ loading ? 'Booking...' : 'Confirm Booking' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { patientAPI } from '@/services/api'

const doctors = ref([])
const departments = ref([])
const availability = ref([])
const searchQuery = ref('')
const departmentFilter = ref('')
const showAvailModal = ref(false)
const showBookModal = ref(false)
const selectedDoctor = ref(null)
const selectedSlot = ref(null)
const loading = ref(false)
const error = ref('')
const success = ref('')

const bookingForm = ref({
  appointment_time: '',
  reason: ''
})

const fetchDoctors = async () => {
  try {
    const params = {}
    if (departmentFilter.value) params.department_id = departmentFilter.value
    if (searchQuery.value) params.specialization = searchQuery.value
    
    const response = await patientAPI.searchDoctors(params)
    doctors.value = response.data.doctors
  } catch (err) {
    console.error('Failed to fetch doctors:', err)
  }
}

const fetchDepartments = async () => {
  try {
    const response = await patientAPI.getDepartments()
    departments.value = response.data.departments
  } catch (err) {
    console.error('Failed to fetch departments:', err)
  }
}

const handleSearch = () => {
  fetchDoctors()
}

const handleFilter = () => {
  fetchDoctors()
}

const viewAvailability = async (doctor) => {
  try {
    selectedDoctor.value = doctor
    const response = await patientAPI.getDoctorAvailability(doctor.id)
    availability.value = response.data.availability
    showAvailModal.value = true
  } catch (err) {
    console.error('Failed to fetch availability:', err)
    alert('Failed to load doctor availability')
  }
}

const selectSlot = (slot) => {
  selectedSlot.value = slot
  showAvailModal.value = false
  showBookModal.value = true
}

const bookAppointment = async () => {
  try {
    loading.value = true
    error.value = ''
    success.value = ''

    const data = {
      doctor_id: selectedDoctor.value.id,
      appointment_date: selectedSlot.value.date,
      appointment_time: bookingForm.value.appointment_time,
      reason: bookingForm.value.reason
    }

    await patientAPI.bookAppointment(data)
    success.value = 'Appointment booked successfully!'

    setTimeout(() => {
      closeBookModal()
    }, 2000)
  } catch (err) {
    error.value = err.response?.data?.error || 'Failed to book appointment'
  } finally {
    loading.value = false
  }
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', { 
    weekday: 'short', 
    month: 'short', 
    day: 'numeric' 
  })
}

const closeModal = () => {
  showAvailModal.value = false
  selectedDoctor.value = null
  availability.value = []
}

const closeBookModal = () => {
  showBookModal.value = false
  selectedSlot.value = null
  bookingForm.value = { appointment_time: '', reason: '' }
  error.value = ''
  success.value = ''
}

onMounted(() => {
  fetchDoctors()
  fetchDepartments()
})
</script>

<style scoped>
.page-container {
  max-width: 1400px;
}

.page-header {
  margin-bottom: 2rem;
}

.page-header h2 {
  margin: 0;
  color: #2c3e50;
}

.search-section {
  display: flex;
  gap: 1rem;
  margin-bottom: 2rem;
}

.search-bar {
  flex: 1;
  display: flex;
  gap: 1rem;
}

.search-bar input {
  flex: 1;
  padding: 0.75rem;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
}

.btn {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-search {
  background: #4caf50;
  color: white;
}

.filter-select {
  padding: 0.75rem;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
  min-width: 200px;
}

.doctors-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
}

.doctor-card {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  text-align: center;
}

.doctor-avatar {
  font-size: 4rem;
  margin-bottom: 1rem;
}

.doctor-info h3 {
  margin: 0 0 0.5rem 0;
  color: #2c3e50;
}

.specialization {
  color: #3498db;
  font-weight: 600;
  margin: 0.5rem 0;
}

.department {
  color: #7f8c8d;
  margin: 0.5rem 0;
}

.experience {
  color: #95a5a6;
  font-size: 0.9rem;
  margin: 0.5rem 0;
}

.qualification {
  color: #95a5a6;
  font-size: 0.85rem;
  margin: 0.5rem 0;
}

.doctor-actions {
  margin-top: 1.5rem;
}

.btn-primary {
  background: #3498db;
  color: white;
  width: 100%;
}

.btn-primary:hover {
  background: #2980b9;
}

.no-data {
  grid-column: 1 / -1;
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
  max-width: 600px;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-content.large {
  max-width: 900px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem;
  border-bottom: 1px solid #e0e0e0;
  position: sticky;
  top: 0;
  background: white;
  z-index: 10;
}

.btn-close {
  background: none;
  border: none;
  font-size: 2rem;
  cursor: pointer;
  color: #666;
}

.modal-body {
  padding: 1.5rem;
}

.availability-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 1rem;
}

.slot-card {
  background: #f8f9fa;
  padding: 1.5rem;
  border-radius: 8px;
  text-align: center;
  cursor: pointer;
  border: 2px solid transparent;
  transition: all 0.3s;
}

.slot-card:hover {
  border-color: #3498db;
  transform: translateY(-2px);
}

.slot-date {
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 0.5rem;
}

.slot-time {
  color: #666;
  font-size: 0.9rem;
  margin-bottom: 1rem;
}

.btn-book {
  background: #3498db;
  color: white;
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
}

.modal-form {
  padding: 1.5rem;
}

.booking-info {
  background: #f8f9fa;
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 1.5rem;
}

.booking-info p {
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
