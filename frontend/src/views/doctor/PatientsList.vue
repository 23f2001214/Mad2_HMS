<template>
  <div class="page-container">
    <div class="page-header">
      <h2>My Patients</h2>
    </div>

    <div class="patients-grid">
      <div v-for="patient in patients" :key="patient.id" class="patient-card">
        <div class="patient-info">
          <h3>{{ patient.full_name }}</h3>
          <div class="patient-details">
            <p><strong>Contact:</strong> {{ patient.contact_number }}</p>
            <p><strong>Blood Group:</strong> {{ patient.blood_group || 'N/A' }}</p>
            <p><strong>Gender:</strong> {{ patient.gender || 'N/A' }}</p>
          </div>
        </div>
        <button @click="viewHistory(patient.id)" class="btn btn-view">View History</button>
      </div>
      <div v-if="patients.length === 0" class="no-data">No patients found</div>
    </div>

    <!-- Patient History Modal -->
    <div v-if="showHistoryModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content large" @click.stop>
        <div class="modal-header">
          <h3>Patient History - {{ selectedPatient?.full_name }}</h3>
          <button @click="closeModal" class="btn-close">×</button>
        </div>
        <div class="modal-body">
          <div v-if="patientHistory.length > 0" class="history-list">
            <div v-for="record in patientHistory" :key="record.appointment.id" class="history-card">
              <div class="history-header">
                <strong>Date: {{ record.appointment.appointment_date }}</strong>
                <span class="visit-type">{{ record.appointment.reason || 'Regular Visit' }}</span>
              </div>
              <div class="history-details" v-if="record.treatment">
                <div class="detail-row">
                  <strong>Diagnosis:</strong>
                  <span>{{ record.treatment.diagnosis }}</span>
                </div>
                <div class="detail-row">
                  <strong>Prescription:</strong>
                  <span>{{ record.treatment.prescription || 'N/A' }}</span>
                </div>
                <div class="detail-row">
                  <strong>Notes:</strong>
                  <span>{{ record.treatment.notes || 'N/A' }}</span>
                </div>
                <div class="detail-row" v-if="record.treatment.next_visit_date">
                  <strong>Next Visit:</strong>
                  <span>{{ record.treatment.next_visit_date }}</span>
                </div>
              </div>
              <div v-else class="no-treatment">No treatment details available</div>
            </div>
          </div>
          <div v-else class="no-data">No history found for this patient</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { doctorAPI } from '@/services/api'

const patients = ref([])
const showHistoryModal = ref(false)
const selectedPatient = ref(null)
const patientHistory = ref([])

const fetchPatients = async () => {
  try {
    const response = await doctorAPI.getPatients()
    patients.value = response.data.patients
  } catch (err) {
    console.error('Failed to fetch patients:', err)
  }
}

const viewHistory = async (patientId) => {
  try {
    const response = await doctorAPI.getPatientHistory(patientId)
    selectedPatient.value = patients.value.find(p => p.id === patientId)
    patientHistory.value = response.data.history
    showHistoryModal.value = true
  } catch (err) {
    console.error('Failed to fetch patient history:', err)
    alert('Failed to load patient history')
  }
}

const closeModal = () => {
  showHistoryModal.value = false
  selectedPatient.value = null
  patientHistory.value = []
}

onMounted(() => {
  fetchPatients()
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

.patients-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
}

.patient-card {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.patient-info h3 {
  margin: 0 0 1rem 0;
  color: #16a085;
}

.patient-details p {
  margin: 0.5rem 0;
  color: #666;
}

.patient-details strong {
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

.btn-view {
  background: #16a085;
  color: white;
}

.btn-view:hover {
  background: #138d75;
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
  max-width: 800px;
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

.history-list {
  display: grid;
  gap: 1.5rem;
}

.history-card {
  background: #f8f9fa;
  padding: 1.5rem;
  border-radius: 8px;
  border-left: 4px solid #16a085;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 0.75rem;
  border-bottom: 1px solid #dee2e6;
}

.history-header strong {
  color: #2c3e50;
}

.visit-type {
  background: #16a085;
  color: white;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.85rem;
}

.history-details {
  display: grid;
  gap: 1rem;
}

.detail-row {
  display: grid;
  grid-template-columns: 150px 1fr;
  gap: 1rem;
}

.detail-row strong {
  color: #2c3e50;
}

.detail-row span {
  color: #666;
}

.no-treatment {
  padding: 1rem;
  text-align: center;
  color: #999;
  font-style: italic;
}
</style>
