<template>
  <div class="page-container">
    <div class="page-header">
      <h2>My Profile</h2>
    </div>

    <div class="profile-card">
      <form @submit.prevent="updateProfile" class="profile-form">
        <div class="form-row">
          <div class="form-group">
            <label>Full Name *</label>
            <input v-model="profileForm.full_name" type="text" required />
          </div>
          
          <div class="form-group">
            <label>Contact Number *</label>
            <input v-model="profileForm.contact_number" type="tel" required />
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label>Date of Birth</label>
            <input v-model="profileForm.date_of_birth" type="date" />
          </div>
          
          <div class="form-group">
            <label>Gender</label>
            <select v-model="profileForm.gender">
              <option value="">Select Gender</option>
              <option value="Male">Male</option>
              <option value="Female">Female</option>
              <option value="Other">Other</option>
            </select>
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label>Blood Group</label>
            <select v-model="profileForm.blood_group">
              <option value="">Select Blood Group</option>
              <option value="A+">A+</option>
              <option value="A-">A-</option>
              <option value="B+">B+</option>
              <option value="B-">B-</option>
              <option value="AB+">AB+</option>
              <option value="AB-">AB-</option>
              <option value="O+">O+</option>
              <option value="O-">O-</option>
            </select>
          </div>
        </div>

        <div class="form-group">
          <label>Address</label>
          <textarea v-model="profileForm.address" rows="3"></textarea>
        </div>

        <div v-if="error" class="error-message">{{ error }}</div>
        <div v-if="success" class="success-message">{{ success }}</div>

        <button type="submit" class="btn btn-primary" :disabled="loading">
          {{ loading ? 'Updating...' : 'Update Profile' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { patientAPI } from '@/services/api'

const authStore = useAuthStore()
const loading = ref(false)
const error = ref('')
const success = ref('')

const profileForm = ref({
  full_name: '',
  contact_number: '',
  date_of_birth: '',
  gender: '',
  blood_group: '',
  address: ''
})

const loadProfile = () => {
  if (authStore.profile) {
    profileForm.value = {
      full_name: authStore.profile.full_name || '',
      contact_number: authStore.profile.contact_number || '',
      date_of_birth: authStore.profile.date_of_birth || '',
      gender: authStore.profile.gender || '',
      blood_group: authStore.profile.blood_group || '',
      address: authStore.profile.address || ''
    }
  }
}

const updateProfile = async () => {
  try {
    loading.value = true
    error.value = ''
    success.value = ''

    await patientAPI.updateProfile(profileForm.value)
    success.value = 'Profile updated successfully!'
    
    // Refresh user profile
    await authStore.fetchCurrentUser()
  } catch (err) {
    error.value = err.response?.data?.error || 'Failed to update profile'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadProfile()
})
</script>

<style scoped>
.page-container {
  max-width: 800px;
}

.page-header {
  margin-bottom: 2rem;
}

.page-header h2 {
  margin: 0;
  color: #2c3e50;
}

.profile-card {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.profile-form {
  display: grid;
  gap: 1.5rem;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}

.form-group {
  display: flex;
  flex-direction: column;
}

.form-group label {
  margin-bottom: 0.5rem;
  font-weight: 600;
  color: #2c3e50;
}

.form-group input,
.form-group select,
.form-group textarea {
  padding: 0.75rem;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
  transition: border-color 0.3s;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #3498db;
}

.btn {
  padding: 1rem 2rem;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-primary {
  background: #3498db;
  color: white;
  font-size: 16px;
}

.btn-primary:hover:not(:disabled) {
  background: #2980b9;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.error-message {
  background: #ffebee;
  color: #c62828;
  padding: 1rem;
  border-radius: 8px;
  text-align: center;
}

.success-message {
  background: #e8f5e9;
  color: #2e7d32;
  padding: 1rem;
  border-radius: 8px;
  text-align: center;
}

@media (max-width: 768px) {
  .form-row {
    grid-template-columns: 1fr;
  }
}
</style>
