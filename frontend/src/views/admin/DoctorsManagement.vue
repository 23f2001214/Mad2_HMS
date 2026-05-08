<template>
  <div class="page-container">
    <div class="page-header">
      <h2>Registered Doctors</h2>
      <button @click="showAddDoctorModal = true" class="btn btn-primary">+ Add New Doctor</button>
    </div>

    <!-- Search Bar -->
    <div class="search-bar">
      <input
        v-model="searchQuery"
        type="text"
        placeholder="Search doctors by name or specialization..."
        @input="handleSearch"
      />
      <button @click="handleSearch" class="btn btn-search">Search</button>
    </div>

    <!-- Doctors Table -->
    <div class="table-container">
      <table v-if="doctors.length > 0">
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Department</th>
            <th>Specialization</th>
            <th>Experience</th>
            <th>Contact</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="doctor in doctors" :key="doctor.id">
            <td>{{ doctor.id }}</td>
            <td>{{ doctor.full_name }}</td>
            <td>{{ doctor.department }}</td>
            <td>{{ doctor.specialization }}</td>
            <td>{{ doctor.experience_years }} years</td>
            <td>{{ doctor.contact_number }}</td>
            <td>
              <button @click="editDoctor(doctor)" class="btn btn-sm btn-edit">Edit</button>
              <button @click="deleteDoctor(doctor.id)" class="btn btn-sm btn-delete">Blacklist</button>
            </td>
          </tr>
        </tbody>
      </table>
      <div v-else class="no-data">No doctors found</div>
    </div>

    <!-- Add/Edit Doctor Modal -->
    <div v-if="showAddDoctorModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>{{ editingDoctor ? 'Edit Doctor' : 'Add New Doctor' }}</h3>
          <button @click="closeModal" class="btn-close">×</button>
        </div>
        <form @submit.prevent="submitDoctor" class="modal-form">
          <div class="form-row">
            <div class="form-group">
              <label>Username *</label>
              <input v-model="doctorForm.username" type="text" required :disabled="editingDoctor" />
            </div>
            <div class="form-group">
              <label>Email *</label>
              <input v-model="doctorForm.email" type="email" required :disabled="editingDoctor" />
            </div>
          </div>

          <div class="form-row" v-if="!editingDoctor">
            <div class="form-group">
              <label>Password *</label>
              <input v-model="doctorForm.password" type="password" required />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>Full Name *</label>
              <input v-model="doctorForm.full_name" type="text" required />
            </div>
            <div class="form-group">
              <label>Contact Number *</label>
              <input v-model="doctorForm.contact_number" type="tel" required />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>Department *</label>
              <select v-model="doctorForm.department_id" required>
                <option value="">Select Department</option>
                <option v-for="dept in departments" :key="dept.id" :value="dept.id">
                  {{ dept.name }}
                </option>
              </select>
            </div>
            <div class="form-group">
              <label>Specialization *</label>
              <input v-model="doctorForm.specialization" type="text" required />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>Qualification</label>
              <input v-model="doctorForm.qualification" type="text" />
            </div>
            <div class="form-group">
              <label>Experience (years)</label>
              <input v-model.number="doctorForm.experience_years" type="number" min="0" />
            </div>
          </div>

          <div v-if="error" class="error-message">{{ error }}</div>
          <div v-if="success" class="success-message">{{ success }}</div>

          <div class="modal-actions">
            <button type="button" @click="closeModal" class="btn btn-secondary">Cancel</button>
            <button type="submit" class="btn btn-primary" :disabled="loading">
              {{ loading ? 'Saving...' : 'Save' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminAPI } from '@/services/api'

const doctors = ref([])
const departments = ref([])
const searchQuery = ref('')
const showAddDoctorModal = ref(false)
const editingDoctor = ref(null)
const loading = ref(false)
const error = ref('')
const success = ref('')

const doctorForm = ref({
  username: '',
  email: '',
  password: '',
  full_name: '',
  contact_number: '',
  department_id: '',
  specialization: '',
  qualification: '',
  experience_years: 0
})

const fetchDoctors = async () => {
  try {
    const response = await adminAPI.getDoctors()
    doctors.value = response.data.doctors
  } catch (err) {
    console.error('Failed to fetch doctors:', err)
  }
}

const fetchDepartments = async () => {
  try {
    const response = await adminAPI.getDepartments()
    departments.value = response.data.departments
  } catch (err) {
    console.error('Failed to fetch departments:', err)
  }
}

const handleSearch = async () => {
  if (!searchQuery.value.trim()) {
    fetchDoctors()
    return
  }
  try {
    const response = await adminAPI.searchDoctors(searchQuery.value)
    doctors.value = response.data.doctors
  } catch (err) {
    console.error('Search failed:', err)
  }
}

const editDoctor = (doctor) => {
  editingDoctor.value = doctor
  doctorForm.value = {
    username: doctor.username,
    email: doctor.email,
    full_name: doctor.full_name,
    contact_number: doctor.contact_number,
    department_id: doctor.department_id,
    specialization: doctor.specialization,
    qualification: doctor.qualification,
    experience_years: doctor.experience_years
  }
  showAddDoctorModal.value = true
}

const submitDoctor = async () => {
  try {
    loading.value = true
    error.value = ''
    success.value = ''

    if (editingDoctor.value) {
      await adminAPI.updateDoctor(editingDoctor.value.id, doctorForm.value)
      success.value = 'Doctor updated successfully!'
    } else {
      await adminAPI.addDoctor(doctorForm.value)
      success.value = 'Doctor added successfully!'
    }

    setTimeout(() => {
      closeModal()
      fetchDoctors()
    }, 1500)
  } catch (err) {
    error.value = err.response?.data?.error || 'Operation failed'
  } finally {
    loading.value = false
  }
}

const deleteDoctor = async (id) => {
  if (!confirm('Are you sure you want to blacklist this doctor?')) return

  try {
    await adminAPI.deleteDoctor(id)
    fetchDoctors()
  } catch (err) {
    alert('Failed to blacklist doctor')
  }
}

const closeModal = () => {
  showAddDoctorModal.value = false
  editingDoctor.value = null
  doctorForm.value = {
    username: '',
    email: '',
    password: '',
    full_name: '',
    contact_number: '',
    department_id: '',
    specialization: '',
    qualification: '',
    experience_years: 0
  }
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
  padding: 2rem;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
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

.btn-primary {
  background: #667eea;
  color: white;
}

.btn-primary:hover {
  background: #5568d3;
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

.btn-edit {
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

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
  margin-bottom: 1rem;
}

.form-group {
  display: flex;
  flex-direction: column;
}

.form-group label {
  margin-bottom: 0.5rem;
  font-weight: 600;
  color: #333;
}

.form-group input,
.form-group select {
  padding: 0.75rem;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
}

.form-group input:disabled {
  background: #f5f5f5;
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
  background: #9e9e9e;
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
