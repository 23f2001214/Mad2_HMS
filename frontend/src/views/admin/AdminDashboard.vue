<template>
  <div class="admin-layout">
    <!-- Sidebar Navigation -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <h2>🏥 HMS Admin</h2>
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
          <span>👤 {{ authStore.user?.username }}</span>
        </div>
      </header>

      <div class="content-area">
        <!-- Dashboard View -->
        <div v-if="currentView === 'dashboard'" class="dashboard-view">
          <div class="stats-grid" v-if="stats">
            <div class="stat-card">
              <div class="stat-icon">👨‍⚕️</div>
              <div class="stat-info">
                <h3>{{ stats.total_doctors }}</h3>
                <p>Total Doctors</p>
              </div>
            </div>
            <div class="stat-card">
              <div class="stat-icon">👥</div>
              <div class="stat-info">
                <h3>{{ stats.total_patients }}</h3>
                <p>Total Patients</p>
              </div>
            </div>
            <div class="stat-card">
              <div class="stat-icon">📅</div>
              <div class="stat-info">
                <h3>{{ stats.total_appointments }}</h3>
                <p>Total Appointments</p>
              </div>
            </div>
            <div class="stat-card">
              <div class="stat-icon">🔔</div>
              <div class="stat-info">
                <h3>{{ stats.upcoming_appointments }}</h3>
                <p>Upcoming Appointments</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Doctors Management View -->
        <DoctorsManagement v-if="currentView === 'doctors'" />

        <!-- Patients Management View -->
        <PatientsManagement v-if="currentView === 'patients'" />

        <!-- Appointments View -->
        <AppointmentsView v-if="currentView === 'appointments'" />
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { adminAPI } from '@/services/api'
import DoctorsManagement from './DoctorsManagement.vue'
import PatientsManagement from './PatientsManagement.vue'
import AppointmentsView from './AppointmentsView.vue'

const router = useRouter()
const authStore = useAuthStore()

const currentView = ref('dashboard')
const stats = ref(null)

const menuItems = [
  { path: 'dashboard', label: 'Dashboard', icon: '📊' },
  { path: 'doctors', label: 'Doctors', icon: '👨‍⚕️' },
  { path: 'patients', label: 'Patients', icon: '👥' },
  { path: 'appointments', label: 'Appointments', icon: '📅' }
]

const currentTitle = computed(() => {
  const item = menuItems.find(i => i.path === currentView.value)
  return item ? item.label : 'Dashboard'
})

const fetchDashboard = async () => {
  try {
    const response = await adminAPI.getDashboard()
    stats.value = response.data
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
.admin-layout {
  display: flex;
  min-height: 100vh;
  background: #f5f5f5;
}

.sidebar {
  width: 250px;
  background: #2c3e50;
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
  background: #667eea;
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

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
}

.stat-card {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  display: flex;
  align-items: center;
  gap: 1rem;
  transition: transform 0.3s;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-icon {
  font-size: 3rem;
}

.stat-info h3 {
  margin: 0;
  font-size: 2rem;
  color: #667eea;
}

.stat-info p {
  margin: 0.25rem 0 0;
  color: #666;
  font-size: 0.9rem;
}
</style>
