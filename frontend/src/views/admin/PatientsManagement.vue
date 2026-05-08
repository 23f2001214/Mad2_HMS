<template>
  <div class="page-container">
    <div class="page-header">
      <h2>Registered Patients</h2>
    </div>

    <!-- Search Bar -->
    <div class="search-bar">
      <input
        v-model="searchQuery"
        type="text"
        placeholder="Search patients by name or contact..."
        @input="handleSearch"
      />
      <button @click="handleSearch" class="btn btn-search">Search</button>
    </div>

    <!-- Patients Table -->
    <div class="table-container">
      <table v-if="patients.length > 0">
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Contact</th>
            <th>Blood Group</th>
            <th>Gender</th>
            <th>Date of Birth</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="patient in patients" :key="patient.id">
            <td>{{ patient.id }}</td>
            <td>{{ patient.full_name }}</td>
            <td>{{ patient.contact_number }}</td>
            <td>{{ patient.blood_group || 'N/A' }}</td>
            <td>{{ patient.gender || 'N/A' }}</td>
            <td>{{ patient.date_of_birth || 'N/A' }}</td>
            <td>
              <button @click="viewPatient(patient)" class="btn btn-sm btn-view">View</button>
              <button @click="deletePatient(patient.id)" class="btn btn-sm btn-delete">Blacklist</button>
            </td>
          </tr>
        </tbody>
      </table>
      <div v-else class="no-data">No patients found</div>
    </div>

    <!-- View Patient Modal -->
    <div v-if="showPatientModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>Patient Details</h3>
          <button @click="closeModal" class="btn-close">×</button>
        </div>
        <div class="patient-details" v-if="selectedPatient">
          <div class="detail-row">
            <strong>Full Name:</strong>
            <span>{{ selectedPatient.full_name }}</span>
          </div>
          <div class="detail-row">
            <strong>Contact:</strong>
            <span>{{ selectedPatient.contact_number }}</span>
          </div>
          <div class="detail-row">
            <strong>Blood Group:</strong>
            <span>{{ selectedPatient.blood_group || 'N/A' }}</span>
          </div>
          <div class="detail-row">
            <strong>Gender:</strong>
            <span>{{ selectedPatient.gender || 'N/A' }}</span>
          </div>
          <div class="detail-row">
            <strong>Date of Birth:</strong>
            <span>{{ selectedPatient.date_of_birth || 'N/A' }}</span>
          </div>
          <div class="detail-row">
            <strong>Address:</strong>
            <span>{{ selectedPatient.address || 'N/A' }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminAPI } from '@/services/api'

const patients = ref([])
const searchQuery = ref('')
const showPatientModal = ref(false)
const selectedPatient = ref(null)

const fetchPatients = async () => {
  try {
    const response = await adminAPI.getPatients()
    patients.value = response.data.patients
  } catch (err) {
    console.error('Failed to fetch patients:', err)
  }
}

const handleSearch = async () => {
  if (!searchQuery.value.trim()) {
    fetchPatients()
    return
  }
  try {
    const response = await adminAPI.searchPatients(searchQuery.value)
    patients.value = response.data.patients
  } catch (err) {
    console.error('Search failed:', err)
  }
}

const viewPatient = (patient) => {
  selectedPatient.value = patient
  showPatientModal.value = true
}

const deletePatient = async (id) => {
  if (!confirm('Are you sure you want to blacklist this patient?')) return

  try {
    await adminAPI.deletePatient(id)
    fetchPatients()
  } catch (err) {
    alert('Failed to blacklist patient')
  }
}

const closeModal = () => {
  showPatientModal.value = false
  selectedPatient.value = null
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

.search-bar {
  display: flex;
  gap: 1rem;
  margin-bottom: 2rem;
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

.table-container {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead {
  background: #667eea;
  color: white;
}

th, td {
  padding: 1rem;
  text-align: left;
}

tbody tr:hover {
  background: #f5f5f5;
}

.btn-sm {
  padding: 0.5rem 1rem;
  font-size: 12px;
  margin-right: 0.5rem;
}

.btn-view {
  background: #2196f3;
  color: white;
}

.btn-delete {
  background: #f44336;
  color: white;
}

.no-data {
  padding: 2rem;
  text-align: center;
  color: #666;
}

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

.patient-details {
  padding: 1.5rem;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  padding: 0.75rem;
  border-bottom: 1px solid #f0f0f0;
}

.detail-row:last-child {
  border-bottom: none;
}

.detail-row strong {
  color: #2c3e50;
}

.detail-row span {
  color: #666;
}
</style>
