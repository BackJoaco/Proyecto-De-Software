<script setup>
import { ref, onMounted } from 'vue'
import Topbar from './components/Topbar.vue'
import Sidebar from './components/Sidebar.vue'
import LoginModal from './components/LoginModal.vue'
import axios from 'axios'

const sidebarHidden = ref(true)
const showLoginModal = ref(false)
const loginKey = ref(0) // Force re-render of Topbar when login state changes
const isMaintenanceMode = ref(false)
const maintenanceMessage = ref('')

const toggleSidebar = () => {
  sidebarHidden.value = !sidebarHidden.value
}

const handleShowLoginModal = () => {
  showLoginModal.value = true
}

const handleCloseLoginModal = () => {
  showLoginModal.value = false
}

const handleLoginSuccess = () => {
  showLoginModal.value = false
  // Force re-render of components that depend on login state
  loginKey.value++
}

const handleGlobalLoginSuccess = () => {
  // Handle login success from LoginView
  loginKey.value++
}

const checkMaintenanceMode = async () => {
  try {
    const API_BASE_URL = import.meta.env.DEV
      ? 'http://localhost:5000'
      : 'https://admin-grupo17.proyecto2025.linti.unlp.edu.ar'

    const response = await axios.get(`${API_BASE_URL}/api/maintenance/status`)
    isMaintenanceMode.value = response.data.active
    maintenanceMessage.value = response.data.message
  } catch (error) {
    console.error('Error checking maintenance mode:', error)
    // If API fails, assume no maintenance
    isMaintenanceMode.value = false
  }
}

onMounted(() => {
  checkMaintenanceMode()
})
</script>

<template>
  <div v-if="isMaintenanceMode" class="maintenance-page">
    <div class="maintenance-container">
      <div class="maintenance-card">
        <div class="maintenance-icon">⚙️</div>
        <h1 class="maintenance-title">Sistema en Mantenimiento</h1>
        <p class="maintenance-message" v-if="maintenanceMessage">{{ maintenanceMessage }}</p>
        <p class="maintenance-message" v-else>Estamos realizando mejoras en el sistema. Por favor, intenta acceder más tarde.</p>
        <p class="maintenance-footer">Disculpe las molestias.</p>
      </div>
    </div>
  </div>
  <div v-else>
    <Topbar :key="loginKey" @toggle-sidebar="toggleSidebar" @show-login-modal="handleShowLoginModal" />
    <div class="container d-flex">
      <Sidebar :is-hidden="sidebarHidden" />
      <router-view @show-login-modal="handleShowLoginModal" @login-success="handleGlobalLoginSuccess" />
    </div>
    <LoginModal
      :show="showLoginModal"
      @close="handleCloseLoginModal"
      @login-success="handleLoginSuccess"
    />
  </div>
</template>

<style scoped>
.app-layout {
  display: block; /* Mobile-first */
}

.content {
  /* Estilos para el área de contenido principal */
  grid-area: content;
}

/* La media query que define la ESTRUCTURA de escritorio */
@media (min-width: 1024px) {
  .app-layout {
    display: grid;
    grid-template-columns: 300px 1fr;
    grid-template-areas:
      'header header'
      'sidebar content';
  }
}

.maintenance-page {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background-color: #f8f9fa;
}

.maintenance-container {
  max-width: 600px;
  padding: 2rem;
  text-align: center;
  border-radius: 10px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  background-color: white;
}

.maintenance-card {
  padding: 2rem;
}

.maintenance-icon {
  font-size: 4rem;
  color: #ffc107;
  margin-bottom: 1rem;
}

.maintenance-title {
  font-size: 2rem;
  margin-bottom: 1rem;
  color: #333;
}

.maintenance-message {
  font-size: 1.1rem;
  margin-bottom: 1rem;
  color: #666;
}

.maintenance-footer {
  color: #999;
  font-style: italic;
}
</style>
