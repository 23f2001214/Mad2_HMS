import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authAPI } from '@/services/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const profile = ref(null)
  const token = ref(localStorage.getItem('token') || null)

  const isAuthenticated = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.role === 'admin')
  const isDoctor = computed(() => user.value?.role === 'doctor')
  const isPatient = computed(() => user.value?.role === 'patient')

  function setAuth(authData) {
    token.value = authData.access_token
    user.value = authData.user
    profile.value = authData.profile
    localStorage.setItem('token', authData.access_token)
    localStorage.setItem('user', JSON.stringify(authData.user))
  }

  function clearAuth() {
    token.value = null
    user.value = null
    profile.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  async function login(credentials) {
    try {
      const response = await authAPI.login(credentials)
      setAuth(response.data)
      return response.data
    } catch (error) {
      throw error
    }
  }

  async function register(data) {
    try {
      const response = await authAPI.register(data)
      return response.data
    } catch (error) {
      throw error
    }
  }

  async function logout() {
    try {
      await authAPI.logout()
    } catch (error) {
      console.error('Logout error:', error)
    } finally {
      clearAuth()
    }
  }

  async function fetchCurrentUser() {
    try {
      const response = await authAPI.getCurrentUser()
      user.value = response.data.user
      profile.value = response.data.profile
    } catch (error) {
      clearAuth()
      throw error
    }
  }

  // Initialize from localStorage
  const storedUser = localStorage.getItem('user')
  if (storedUser) {
    user.value = JSON.parse(storedUser)
  }

  return {
    user,
    profile,
    token,
    isAuthenticated,
    isAdmin,
    isDoctor,
    isPatient,
    login,
    register,
    logout,
    fetchCurrentUser
  }
})
