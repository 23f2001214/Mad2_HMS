<template>
  <div class="page-container">
    <div class="page-header">
      <h2>Medical History</h2>
      <button @click="exportCSV" class="btn btn-export">📥 Export CSV</button>
    </div>

    <!-- Notification Banner -->
    <div v-if="exportNotification.show" class="notification-banner" :class="exportNotification.type">
      <div class="notification-content">
        <span class="notification-icon">
          {{ exportNotification.type === 'processing' ? '⏳' : 
             exportNotification.type === 'success' ? '✅' : '❌' }}
        </span>
        <span class="notification-text">{{ exportNotification.message }}</span>
        <button v-if="exportNotification.type === 'success'" 
                @click="downloadFile" 
                class="btn-download-small">
          📥 Download Now
        </button>
        <button @click="closeNotification" class="btn-close-notification">×</button>
      </div>
    </div>


    <div class="history-list">
      <div v-for="record in history" :key="record.appointment.id" class="history-card">
        <div class="history-header">
          <div class="header-left">
            <h3>Dr. {{ record.appointment.doctor_name }}</h3>
            <span class="visit-date">{{ record.appointment.appointment_date }}</span>
          </div>
          <span class="visit-type">{{ record.appointment.reason || 'Regular Visit' }}</span>
        </div>
        
        <div class="history-body" v-if="record.treatment">
          <div class="detail-section">
            <strong>Diagnosis:</strong>
            <p>{{ record.treatment.diagnosis }}</p>
          </div>
          
          <div class="detail-section" v-if="record.treatment.prescription">
            <strong>Prescription:</strong>
            <p>{{ record.treatment.prescription }}</p>
          </div>
          
          <div class="detail-section" v-if="record.treatment.notes">
            <strong>Notes:</strong>
            <p>{{ record.treatment.notes }}</p>
          </div>
          
          <div class="detail-section" v-if="record.treatment.next_visit_date">
            <strong>Next Visit:</strong>
            <p>{{ record.treatment.next_visit_date }}</p>
          </div>
        </div>
        
        <div v-else class="no-treatment">
          No treatment details available
        </div>
      </div>
      
      <div v-if="history.length === 0" class="no-data">
        No medical history found
      </div>
    </div>
  </div>
</template>


<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { patientAPI } from '@/services/api'


const history = ref([])
const exportNotification = ref({
  show: false,
  type: '', // 'processing', 'success', 'error'
  message: '',
  downloadUrl: ''
})

let statusCheckInterval = null


const fetchHistory = async () => {
  try {
    const response = await patientAPI.getTreatmentHistory()
    history.value = response.data.history
  } catch (err) {
    console.error('Failed to fetch history:', err)
  }
}


const exportCSV = async () => {
  try {
    // Show processing notification
    exportNotification.value = {
      show: true,
      type: 'processing',
      message: 'Generating your medical history CSV file...',
      downloadUrl: ''
    }
    
    const response = await patientAPI.exportTreatments()
    const taskId = response.data.task_id
    
    // If task_id exists, poll for status
    if (taskId) {
      pollExportStatus(taskId)
    } else {
      // Immediate success (old behavior)
      exportNotification.value = {
        show: true,
        type: 'success',
        message: 'Your CSV file is ready!',
        downloadUrl: `http://localhost:5000${response.data.download_url}`
      }
      
      // Auto-hide after 30 seconds
      setTimeout(() => {
        if (exportNotification.value.type === 'success') {
          closeNotification()
        }
      }, 30000)
    }
    
  } catch (err) {
    console.error('Export error:', err)
    exportNotification.value = {
      show: true,
      type: 'error',
      message: 'Failed to generate CSV file. Please try again.',
      downloadUrl: ''
    }
    
    // Auto-hide error after 5 seconds
    setTimeout(closeNotification, 5000)
  }
}


const pollExportStatus = async (taskId) => {
  statusCheckInterval = setInterval(async () => {
    try {
      const statusResponse = await patientAPI.checkExportStatus(taskId)
      
      if (statusResponse.data.status === 'completed') {
        clearInterval(statusCheckInterval)
        
        exportNotification.value = {
          show: true,
          type: 'success',
          message: 'Your CSV file is ready for download!',
          downloadUrl: `http://localhost:5000${statusResponse.data.download_url || '/api/patient/download/' + statusResponse.data.filename}`
        }
        
        // Auto-hide after 30 seconds
        setTimeout(() => {
          if (exportNotification.value.type === 'success') {
            closeNotification()
          }
        }, 30000)
        
      } else if (statusResponse.data.status === 'error') {
        clearInterval(statusCheckInterval)
        
        exportNotification.value = {
          show: true,
          type: 'error',
          message: 'Export failed. Please try again.',
          downloadUrl: ''
        }
        
        setTimeout(closeNotification, 5000)
      }
      
    } catch (err) {
      clearInterval(statusCheckInterval)
      exportNotification.value = {
        show: true,
        type: 'error',
        message: 'Failed to check export status.',
        downloadUrl: ''
      }
      setTimeout(closeNotification, 5000)
    }
  }, 2000) // Check every 2 seconds
}


const downloadFile = () => {
  if (exportNotification.value.downloadUrl) {
    window.open(exportNotification.value.downloadUrl, '_blank')
    // Keep notification visible for a bit after download
    setTimeout(closeNotification, 3000)
  }
}


const closeNotification = () => {
  exportNotification.value.show = false
  if (statusCheckInterval) {
    clearInterval(statusCheckInterval)
    statusCheckInterval = null
  }
}


onMounted(() => {
  fetchHistory()
})


onUnmounted(() => {
  // Clean up interval when component is destroyed
  if (statusCheckInterval) {
    clearInterval(statusCheckInterval)
  }
})
</script>


<style scoped>
.page-container {
  max-width: 1200px;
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


.btn-export {
  background: #4caf50;
  color: white;
}


.btn-export:hover {
  background: #45a049;
}


/* Notification Banner */
.notification-banner {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 9999;
  max-width: 450px;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
  animation: slideInRight 0.4s ease-out;
}


@keyframes slideInRight {
  from {
    transform: translateX(500px);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}


.notification-banner.processing {
  background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
}


.notification-banner.success {
  background: linear-gradient(135deg, #27ae60 0%, #229954 100%);
}


.notification-banner.error {
  background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%);
}


.notification-content {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  color: white;
}


.notification-icon {
  font-size: 24px;
}


.notification-text {
  flex: 1;
  font-weight: 500;
  font-size: 15px;
}


.btn-download-small {
  padding: 8px 16px;
  background: white;
  color: #27ae60;
  border: none;
  border-radius: 6px;
  font-weight: 700;
  cursor: pointer;
  font-size: 13px;
  transition: all 0.3s;
}


.btn-download-small:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}


.btn-close-notification {
  background: none;
  border: none;
  color: white;
  font-size: 28px;
  cursor: pointer;
  padding: 0;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0.8;
  transition: opacity 0.3s;
}


.btn-close-notification:hover {
  opacity: 1;
}


.history-list {
  display: grid;
  gap: 1.5rem;
}


.history-card {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  border-left: 4px solid #3498db;
}


.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid #f0f0f0;
}


.header-left h3 {
  margin: 0 0 0.5rem 0;
  color: #2c3e50;
}


.visit-date {
  color: #7f8c8d;
  font-size: 0.9rem;
}


.visit-type {
  background: #3498db;
  color: white;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 0.9rem;
}


.history-body {
  display: grid;
  gap: 1.5rem;
}


.detail-section strong {
  display: block;
  color: #2c3e50;
  margin-bottom: 0.5rem;
  font-size: 0.95rem;
}


.detail-section p {
  margin: 0;
  color: #666;
  line-height: 1.6;
}


.no-treatment {
  padding: 2rem;
  text-align: center;
  color: #999;
  font-style: italic;
  background: #f8f9fa;
  border-radius: 8px;
}


.no-data {
  padding: 3rem;
  text-align: center;
  color: #666;
  background: white;
  border-radius: 8px;
}
</style>
