<template>
  <div class="page-container">
    <div class="page-header">
      <h2>All Appointments</h2>
      <div class="filter-group">
        <select v-model="statusFilter" @change="handleFilter">
          <option value="">All Status</option>
          <option value="Booked">Booked</option>
          <option value="Completed">Completed</option>
          <option value="Cancelled">Cancelled</option>
        </select>
      </div>
    </div>

    <!-- Appointments Table -->
    <div class="table-container">
      <table v-if="appointments.length > 0">
        <thead>
          <tr>
            <th>ID</th>
            <th>Patient</th>
            <th>Doctor</th>
            <th>Date</th>
            <th>Time</th>
            <th>Reason</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="apt in appointments" :key="apt.id">
            <td>{{ apt.id }}</td>
            <td>{{ apt.patient_name }}</td>
            <td>{{ apt.doctor_name }}</td>
            <td>{{ apt.appointment_date }}</td>
            <td>{{ apt.appointment_time }}</td>
            <td>{{ apt.reason || 'N/A' }}</td>
            <td>
              <span :class="['status-badge', apt.status.toLowerCase()]">
                {{ apt.status }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
      <div v-else class="no-data">No appointments found</div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminAPI } from '@/services/api'

const appointments = ref([])
const statusFilter = ref('')

const fetchAppointments = async () => {
  try {
    const response = await adminAPI.getAppointments()
    appointments.value = response.data.appointments
  } catch (err) {
    console.error('Failed to fetch appointments:', err)
  }
}

const handleFilter = () => {
  fetchAppointments()
}

onMounted(() => {
  fetchAppointments()
})
</script>

<style scoped>
.page-container {
  max-width: 1400px;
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

.filter-group select {
  padding: 0.75rem;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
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

.status-badge {
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
}

.status-badge.booked {
  background: #e3f2fd;
  color: #1976d2;
}

.status-badge.completed {
  background: #e8f5e9;
  color: #388e3c;
}

.status-badge.cancelled {
  background: #ffebee;
  color: #d32f2f;
}

.no-data {
  padding: 2rem;
  text-align: center;
  color: #666;
}
</style>
