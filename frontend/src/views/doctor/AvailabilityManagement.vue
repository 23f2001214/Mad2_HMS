<template>
  <div class="page-container">
    <div class="page-header">
      <h2>Set Your Availability</h2>
      <button @click="showSetModal = true" class="btn btn-primary">+ Add Availability</button>
    </div>


    <div class="info-box">
      <p>📅 Select specific dates and times when you want to be available. Patients can book appointments during these slots.</p>
    </div>


    <div class="availability-list">
      <div v-for="avail in availabilities" :key="avail.id" class="availability-card">
        <div class="avail-date">
          <strong>{{ formatDate(avail.date) }}</strong>
          <span :class="['status-badge', avail.is_available ? 'available' : 'unavailable']">
            {{ avail.is_available ? 'Available' : 'Unavailable' }}
          </span>
        </div>
        <div class="avail-time">
          <span>🕒 {{ avail.start_time }} - {{ avail.end_time }}</span>
        </div>
      </div>
      <div v-if="availabilities.length === 0" class="no-data">
        No availability set. Click "+ Add Availability" to add your schedule.
      </div>
    </div>


    <!-- Set Availability Modal -->
    <div v-if="showSetModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>Add Availability Dates</h3>
          <button @click="closeModal" class="btn-close">×</button>
        </div>
        <form @submit.prevent="setAvailability" class="modal-form">
          
          <!-- Date entries -->
          <div v-for="(entry, index) in dateEntries" :key="index" class="date-entry">
            <div class="entry-header">
              <strong>Day {{ index + 1 }}</strong>
              <button v-if="dateEntries.length > 1" type="button" @click="removeEntry(index)" class="btn-remove">×</button>
            </div>
            
            <div class="form-group">
              <label>Date *</label>
              <input v-model="entry.date" type="date" required :min="today" />
            </div>

            <div class="form-row">
              <div class="form-group">
                <label>Start Time *</label>
                <input v-model="entry.start_time" type="time" required />
              </div>
              <div class="form-group">
                <label>End Time *</label>
                <input v-model="entry.end_time" type="time" required />
              </div>
            </div>
          </div>

          <button type="button" @click="addEntry" class="btn btn-add-more">+ Add Another Date</button>


          <div v-if="error" class="error-message">{{ error }}</div>
          <div v-if="success" class="success-message">{{ success }}</div>


          <div class="modal-actions">
            <button type="button" @click="closeModal" class="btn btn-secondary">Cancel</button>
            <button type="submit" class="btn btn-primary" :disabled="loading">
              {{ loading ? 'Setting...' : 'Save Availability' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>


<script setup>
import { ref, computed, onMounted } from 'vue'
import { doctorAPI } from '@/services/api'


const availabilities = ref([])
const showSetModal = ref(false)
const loading = ref(false)
const error = ref('')
const success = ref('')

const dateEntries = ref([
  {
    date: '',
    start_time: '09:00',
    end_time: '17:00'
  }
])


const today = computed(() => {
  const date = new Date()
  return date.toISOString().split('T')[0]
})


const fetchAvailability = async () => {
  try {
    const response = await doctorAPI.getAvailability()
    availabilities.value = response.data.availability
  } catch (err) {
    console.error('Failed to fetch availability:', err)
  }
}


const addEntry = () => {
  dateEntries.value.push({
    date: '',
    start_time: '09:00',
    end_time: '17:00'
  })
}


const removeEntry = (index) => {
  dateEntries.value.splice(index, 1)
}


const setAvailability = async () => {
  try {
    loading.value = true
    error.value = ''
    success.value = ''

    // Validate all entries
    for (let i = 0; i < dateEntries.value.length; i++) {
      const entry = dateEntries.value[i]
      
      if (!entry.date || !entry.start_time || !entry.end_time) {
        error.value = `Please fill all fields for Day ${i + 1}`
        loading.value = false
        return
      }

      if (entry.start_time >= entry.end_time) {
        error.value = `End time must be after start time for Day ${i + 1}`
        loading.value = false
        return
      }
    }

    // Send to backend
    await doctorAPI.setAvailability({
      availability: dateEntries.value
    })

    success.value = `Availability set successfully for ${dateEntries.value.length} day(s)!`

    setTimeout(() => {
      closeModal()
      fetchAvailability()
    }, 1500)
  } catch (err) {
    error.value = err.response?.data?.error || 'Failed to set availability'
  } finally {
    loading.value = false
  }
}


const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', { 
    weekday: 'short', 
    year: 'numeric', 
    month: 'short', 
    day: 'numeric' 
  })
}


const closeModal = () => {
  showSetModal.value = false
  dateEntries.value = [
    {
      date: '',
      start_time: '09:00',
      end_time: '17:00'
    }
  ]
  error.value = ''
  success.value = ''
}


onMounted(() => {
  fetchAvailability()
})
</script>


<style scoped>
.page-container {
  max-width: 1000px;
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


.btn {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}


.btn-primary {
  background: #16a085;
  color: white;
}


.btn-primary:hover {
  background: #138d75;
}


.info-box {
  background: #e8f5e9;
  padding: 1rem 1.5rem;
  border-radius: 8px;
  margin-bottom: 2rem;
  border-left: 4px solid #4caf50;
}


.info-box p {
  margin: 0;
  color: #2e7d32;
}


.availability-list {
  display: grid;
  gap: 1rem;
}


.availability-card {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
}


.avail-date {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}


.avail-date strong {
  color: #2c3e50;
  font-size: 1.1rem;
}


.status-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  width: fit-content;
}


.status-badge.available {
  background: #e8f5e9;
  color: #388e3c;
}


.status-badge.unavailable {
  background: #ffebee;
  color: #d32f2f;
}


.avail-time {
  font-size: 1.1rem;
  color: #16a085;
  font-weight: 600;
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


.date-entry {
  background: #f8f9fa;
  padding: 1.5rem;
  border-radius: 8px;
  margin-bottom: 1rem;
  border: 2px solid #e0e0e0;
}


.entry-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}


.entry-header strong {
  color: #16a085;
  font-size: 1rem;
}


.btn-remove {
  background: #e74c3c;
  color: white;
  border: none;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  font-size: 1.5rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
}


.btn-remove:hover {
  background: #c0392b;
}


.btn-add-more {
  width: 100%;
  padding: 0.75rem;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  margin-bottom: 1rem;
}


.btn-add-more:hover {
  background: #2980b9;
}


.form-group {
  margin-bottom: 1rem;
}


.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 600;
  color: #333;
  font-size: 0.9rem;
}


.form-group input {
  width: 100%;
  padding: 0.75rem;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
}


.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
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
