<template>
  <div class="auth-container">
    <div class="auth-card">
      <div class="auth-header">
        <h1>🏥 Hospital Management System</h1>
        <p>Login to your account</p>
      </div>


      <form @submit.prevent="handleLogin" class="auth-form">
        <div class="form-group">
          <label for="username">Username</label>
          <input
            id="username"
            v-model="form.username"
            type="text"
            placeholder="Enter your username"
            required
          />
        </div>


        <div class="form-group">
          <label for="password">Password</label>
          <input
            id="password"
            v-model="form.password"
            type="password"
            placeholder="Enter your password"
            required
          />
        </div>


        <div v-if="error" class="error-message">
          {{ error }}
        </div>


        <button type="submit" class="btn btn-primary" :disabled="loading">
          {{ loading ? 'Logging in...' : 'Login' }}
        </button>
      </form>


      <div class="auth-footer">
        <p>Don't have an account? <router-link to="/register">Register as Patient</router-link></p>
        <div class="demo-accounts">
          <p><strong>Demo Accounts:</strong></p>
          <p>Admin: admin / admin123</p>
          <p>Doctor: dr_smith / doctor123</p>
          <p>Patient: patient1 / password123</p>
        </div>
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
  password: ''
})


const loading = ref(false)
const error = ref('')


const handleLogin = async () => {
  try {
    loading.value = true
    error.value = ''


    await authStore.login(form.value)


    // Redirect based on role
    if (authStore.isAdmin) {
      router.push('/admin')
    } else if (authStore.isDoctor) {
      router.push('/doctor')
    } else if (authStore.isPatient) {
      router.push('/patient')
    }
  } catch (err) {
    error.value = err.response?.data?.error || 'Login failed. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>


<style scoped>
@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(30px);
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
  background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
  padding: 20px;
}


.auth-card {
  background: white;
  border-radius: 24px;
  box-shadow: 0 15px 50px rgba(0, 0, 0, 0.25);
  padding: 45px;
  width: 100%;
  max-width: 460px;
  animation: slideIn 0.6s ease-out;
}


.auth-header {
  text-align: center;
  margin-bottom: 35px;
}


.auth-header h1 {
  color: #2c3e50;
  font-size: 30px;
  margin-bottom: 12px;
  font-weight: 700;
}


.auth-header p {
  color: #7f8c8d;
  font-size: 17px;
}


.auth-form {
  margin-bottom: 25px;
}


.form-group {
  margin-bottom: 22px;
}


.form-group label {
  display: block;
  margin-bottom: 10px;
  color: #2c3e50;
  font-weight: 600;
  font-size: 15px;
}


.form-group input {
  width: 100%;
  padding: 14px 16px;
  border: 2px solid #dfe6e9;
  border-radius: 12px;
  font-size: 15px;
  transition: all 0.3s ease;
  background-color: #f8f9fa;
}


.form-group input:focus {
  outline: none;
  border-color: #3498db;
  background-color: white;
  box-shadow: 0 0 0 3px rgba(52, 152, 219, 0.1);
}


.btn {
  width: 100%;
  padding: 16px;
  border: none;
  border-radius: 12px;
  font-size: 17px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.3s ease;
  letter-spacing: 0.5px;
}


.btn-primary {
  background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
  color: white;
  box-shadow: 0 4px 15px rgba(52, 152, 219, 0.3);
}


.btn-primary:hover:not(:disabled) {
  transform: translateY(-3px);
  box-shadow: 0 8px 25px rgba(52, 152, 219, 0.4);
}


.btn:disabled {
  opacity: 0.65;
  cursor: not-allowed;
  transform: none;
}


.error-message {
  background-color: #fff5f5;
  color: #e74c3c;
  padding: 14px;
  border-radius: 10px;
  margin-bottom: 18px;
  text-align: center;
  border-left: 4px solid #e74c3c;
  font-size: 14px;
}


.auth-footer {
  text-align: center;
  color: #7f8c8d;
  font-size: 15px;
}


.auth-footer a {
  color: #3498db;
  text-decoration: none;
  font-weight: 700;
  transition: color 0.3s ease;
}


.auth-footer a:hover {
  color: #2980b9;
  text-decoration: underline;
}


.demo-accounts {
  margin-top: 25px;
  padding: 18px;
  background: linear-gradient(135deg, #ecf0f1 0%, #dfe6e9 100%);
  border-radius: 12px;
  font-size: 14px;
  border: 1px solid #bdc3c7;
}


.demo-accounts p {
  margin: 6px 0;
  color: #2c3e50;
}
</style>