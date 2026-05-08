<template>
  <div class="auth-container">
    <div class="auth-card">
      <div class="auth-header">
        <h1>🏥 Patient Registration</h1>
        <p>Create your account</p>
      </div>


      <form @submit.prevent="handleRegister" class="auth-form">
        <div class="form-row">
          <div class="form-group">
            <label for="username">Username *</label>
            <input
              id="username"
              v-model="form.username"
              type="text"
              placeholder="Choose a username"
              required
            />
          </div>


          <div class="form-group">
            <label for="email">Email *</label>
            <input
              id="email"
              v-model="form.email"
              type="email"
              placeholder="your@email.com"
              required
            />
          </div>
        </div>


        <div class="form-row">
          <div class="form-group">
            <label for="password">Password *</label>
            <input
              id="password"
              v-model="form.password"
              type="password"
              placeholder="Create a password"
              required
            />
          </div>


          <div class="form-group">
            <label for="full_name">Full Name *</label>
            <input
              id="full_name"
              v-model="form.full_name"
              type="text"
              placeholder="John Doe"
              required
            />
          </div>
        </div>


        <div class="form-row">
          <div class="form-group">
            <label for="contact_number">Contact Number *</label>
            <input
              id="contact_number"
              v-model="form.contact_number"
              type="tel"
              placeholder="9876543210"
              required
            />
          </div>


          <div class="form-group">
            <label for="date_of_birth">Date of Birth</label>
            <input
              id="date_of_birth"
              v-model="form.date_of_birth"
              type="date"
            />
          </div>
        </div>


        <div class="form-row">
          <div class="form-group">
            <label for="gender">Gender</label>
            <select id="gender" v-model="form.gender">
              <option value="">Select Gender</option>
              <option value="Male">Male</option>
              <option value="Female">Female</option>
              <option value="Other">Other</option>
            </select>
          </div>


          <div class="form-group">
            <label for="blood_group">Blood Group</label>
            <select id="blood_group" v-model="form.blood_group">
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
          <label for="address">Address</label>
          <textarea
            id="address"
            v-model="form.address"
            placeholder="Enter your address"
            rows="2"
          ></textarea>
        </div>


        <div v-if="error" class="error-message">
          {{ error }}
        </div>


        <div v-if="success" class="success-message">
          {{ success }}
        </div>


        <button type="submit" class="btn btn-primary" :disabled="loading">
          {{ loading ? 'Registering...' : 'Register' }}
        </button>
      </form>


      <div class="auth-footer">
        <p>Already have an account? <router-link to="/login">Login</router-link></p>
      </div>
    </div>
  </div>
</template>


<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'


const router = useRouter()
const authStore = useAuthStore()


const form = ref({
  username: '',
  email: '',
  password: '',
  full_name: '',
  contact_number: '',
  date_of_birth: '',
  gender: '',
  address: '',
  blood_group: ''
})


const loading = ref(false)
const error = ref('')
const success = ref('')


const handleRegister = async () => {
  try {
    loading.value = true
    error.value = ''
    success.value = ''


    await authStore.register(form.value)


    success.value = 'Registration successful! Redirecting to login...'
    
    setTimeout(() => {
      router.push('/login')
    }, 2000)
  } catch (err) {
    error.value = err.response?.data?.error || 'Registration failed. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>


<style scoped>
@keyframes fadeInDown {
  from {
    opacity: 0;
    transform: translateY(-20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.auth-container {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #16a085 0%, #1abc9c 100%);
  padding: 20px;
}


.auth-card {
  background: white;
  border-radius: 20px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  padding: 42px;
  width: 100%;
  max-width: 680px;
  animation: fadeInDown 0.7s ease-out;
}


.auth-header {
  text-align: center;
  margin-bottom: 32px;
}


.auth-header h1 {
  color: #16a085;
  font-size: 29px;
  margin-bottom: 11px;
  font-weight: 700;
}


.auth-header p {
  color: #7f8c8d;
  font-size: 16px;
}


.auth-form {
  margin-bottom: 22px;
}


.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 18px;
  margin-bottom: 18px;
}


.form-group {
  margin-bottom: 20px;
}


.form-group label {
  display: block;
  margin-bottom: 9px;
  color: #2c3e50;
  font-weight: 600;
  font-size: 14px;
}


.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 13px 15px;
  border: 2px solid #d5dbdb;
  border-radius: 10px;
  font-size: 14px;
  transition: all 0.3s ease;
  background-color: #fafafa;
}


.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #1abc9c;
  background-color: white;
  box-shadow: 0 0 0 3px rgba(26, 188, 156, 0.1);
}


.btn {
  width: 100%;
  padding: 15px;
  border: none;
  border-radius: 11px;
  font-size: 16px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.3s ease;
  letter-spacing: 0.6px;
}


.btn-primary {
  background: linear-gradient(135deg, #16a085 0%, #1abc9c 100%);
  color: white;
  box-shadow: 0 5px 18px rgba(26, 188, 156, 0.35);
}


.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 30px rgba(26, 188, 156, 0.45);
}


.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}


.error-message {
  background-color: #fff5f5;
  color: #e74c3c;
  padding: 13px;
  border-radius: 9px;
  margin-bottom: 16px;
  text-align: center;
  border-left: 4px solid #e74c3c;
  font-size: 14px;
}


.success-message {
  background-color: #f0fff4;
  color: #27ae60;
  padding: 13px;
  border-radius: 9px;
  margin-bottom: 16px;
  text-align: center;
  border-left: 4px solid #27ae60;
  font-size: 14px;
}


.auth-footer {
  text-align: center;
  color: #7f8c8d;
  font-size: 15px;
}


.auth-footer a {
  color: #16a085;
  text-decoration: none;
  font-weight: 700;
  transition: color 0.3s ease;
}


.auth-footer a:hover {
  color: #1abc9c;
  text-decoration: underline;
}


@media (max-width: 768px) {
  .form-row {
    grid-template-columns: 1fr;
  }
  
  .auth-card {
    padding: 30px 25px;
  }
}
</style>
