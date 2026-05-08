<template>
  <div class="patient-layout">
    <!-- Sidebar Navigation -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <h2>🏥 HMS Patient</h2>
      </div>
      <nav class="sidebar-nav">
        <a
          v-for="item in menuItems"
          :key="item.path"
          @click="currentView = item.path"
          :class="['nav-item', { active: currentView === item.path }]"
        >
          <span class="nav-icon">{{ item.icon }}</span>
          <span>{{ item.label }}</span>
        </a>
      </nav>
      <div class="sidebar-footer">
        <button @click="handleLogout" class="btn btn-logout">
          🚪 Logout
        </button>
      </div>
    </aside>

    <!-- Main Content -->
    <main class="main-content">
      <header class="top-bar">
        <h1>{{ currentTitle }}</h1>
        <div class="user-info">
          <span>{{ authStore.profile?.full_name }}</span>
        </div>
      </header>

      <div class="content-area">
        <!-- Dashboard View -->
        <div v-if="currentView === 'dashboard'" class="dashboard-view">
          <div v-if="dashboardData" class="info-card">
            <h3>👤 Your Information</h3>
            <div class="info-grid">
              <div class="info-item">
                <strong>Blood Group:</strong>
                <span>{{ dashboardData.patient_info.blood_group || 'N/A' }}</span>
              </div>
              <div class="info-item">
                <strong>Contact:</strong>
                <span>{{ dashboardData.patient_info.contact_number }}</span>
              </div>
              <div class="info-item">
                <strong>Gender:</strong>
                <span>{{ dashboardData.patient_info.gender || 'N/A' }}</span>
              </div>
              <div class="info-item">
                <strong>Date of Birth:</strong>
                <span>{{ dashboardData.patient_info.date_of_birth || 'N/A' }}</span>
              </div>
            </div>
          </div>

          <div v-if="dashboardData?.upcoming_appointments?.length" class="upcoming-section">
            <h3>📅 Upcoming Appointments</h3>
            <div class="appointments-grid">
              <div v-for="apt in dashboardData.upcoming_appointments" :key="apt.id" class="appointment-card">
                <div class="apt-header">
                  <strong>Dr. {{ apt.doctor_name }}</strong>
                  <span class="apt-time">{{ apt.appointment_time }}</span>
                </div>
                <div class="apt-details">
                  <p><strong>Date:</strong> {{ apt.appointment_date }}</p>
                  <p><strong>Status:</strong> {{ apt.status }}</p>
                </div>
              </div>
            </div>
          </div>

          <div v-if="dashboardData?.departments?.length" class="departments-section">
            <h3>🏥 Available Departments</h3>
            <div class="departments-grid">
              <div v-for="dept in dashboardData.departments" :key="dept.id" class="dept-card">
                <h4>{{ dept.name }}</h4>
                <p>{{ dept.description }}</p>
                <span class="doctors-count">{{ dept.doctors_count }} doctors</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Browse Doctors -->
        <BrowseDoctors v-if="currentView === 'doctors'" />

        <!-- My Appointments -->
        <MyAppointments v-if="currentView === 'appointments'" />

        <!-- Treatment History -->
        <TreatmentHistory v-if="currentView === 'history'" />

        <!-- Profile -->
        <ProfileManagement v-if="currentView === 'profile'" />
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { patientAPI } from '@/services/api'
import BrowseDoctors from './BrowseDoctors.vue'
import MyAppointments from './MyAppointments.vue'
import TreatmentHistory from './TreatmentHistory.vue'
import ProfileManagement from './ProfileManagement.vue'

const router = useRouter()
const authStore = useAuthStore()

const currentView = ref('dashboard')
const dashboardData = ref(null)

const menuItems = [
  { path: 'dashboard', label: 'Dashboard', icon: '📊' },
  { path: 'doctors', label: 'Find Doctors', icon: '👨‍⚕️' },
  { path: 'appointments', label: 'My Appointments', icon: '📅' },
  { path: 'history', label: 'Medical History', icon: '📋' },
  { path: 'profile', label: 'My Profile', icon: '👤' }
]

const currentTitle = computed(() => {
  const item = menuItems.find(i => i.path === currentView.value)
  return item ? item.label : 'Dashboard'
})

const fetchDashboard = async () => {
  try {
    const response = await patientAPI.getDashboard()
    dashboardData.value = response.data
  } catch (err) {
    console.error('Failed to load dashboard:', err)
  }
}

const handleLogout = async () => {
  await authStore.logout()
  router.push('/login')
}

onMounted(() => {
  fetchDashboard()
})
</script>

<style scoped>
.patient-layout {
  display: flex;
  min-height: 100vh;
  background: #f5f5f5;
}

.sidebar {
  width: 250px;
  background: #3498db;
  color: white;
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  padding: 1.5rem;
  border-bottom: 1px solid rgba(255,255,255,0.1);
}

.sidebar-header h2 {
  margin: 0;
  font-size: 1.2rem;
}

.sidebar-nav {
  flex: 1;
  padding: 1rem 0;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 1rem 1.5rem;
  cursor: pointer;
  transition: all 0.3s;
  color: rgba(255,255,255,0.7);
}

.nav-item:hover {
  background: rgba(255,255,255,0.1);
  color: white;
}

.nav-item.active {
  background: #2980b9;
  color: white;
}

.nav-icon {
  font-size: 1.2rem;
}

.sidebar-footer {
  padding: 1rem;
  border-top: 1px solid rgba(255,255,255,0.1);
}

.btn-logout {
  width: 100%;
  padding: 0.75rem;
  background: #e74c3c;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
}

.btn-logout:hover {
  background: #c0392b;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.top-bar {
  background: white;
  padding: 1.5rem 2rem;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.top-bar h1 {
  margin: 0;
  font-size: 1.5rem;
  color: #2c3e50;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: #666;
}

.content-area {
  flex: 1;
  padding: 2rem;
  overflow-y: auto;
}

.info-card {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  margin-bottom: 2rem;
}

.info-card h3 {
  margin: 0 0 1.5rem 0;
  color: #3498db;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.5rem;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.info-item strong {
  color: #2c3e50;
  font-size: 0.9rem;
}

.info-item span {
  color: #666;
  font-size: 1.1rem;
}

.upcoming-section {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  margin-bottom: 2rem;
}

.upcoming-section h3 {
  margin: 0 0 1.5rem 0;
  color: #3498db;
}

.appointments-grid {
  display: grid;
  gap: 1rem;
}

.appointment-card {
  background: #f8f9fa;
  padding: 1.5rem;
  border-radius: 8px;
  border-left: 4px solid #3498db;
}

.apt-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.apt-header strong {
  color: #2c3e50;
  font-size: 1.1rem;
}

.apt-time {
  background: #3498db;
  color: white;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.9rem;
}

.apt-details p {
  margin: 0.5rem 0;
  color: #666;
}

.departments-section {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.departments-section h3 {
  margin: 0 0 1.5rem 0;
  color: #3498db;
}

.departments-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 1.5rem;
}

.dept-card {
  background: #f8f9fa;
  padding: 1.5rem;
  border-radius: 8px;
  border-top: 4px solid #3498db;
}

.dept-card h4 {
  margin: 0 0 0.5rem 0;
  color: #2c3e50;
}

.dept-card p {
  margin: 0 0 1rem 0;
  color: #666;
  font-size: 0.9rem;
}

.doctors-count {
  color: #3498db;
  font-weight: 600;
  font-size: 0.9rem;
}
</style>
