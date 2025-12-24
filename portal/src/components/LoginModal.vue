<template>
  <div v-if="show" class="modal-overlay" @click="closeModal">
    <div class="modal-content" @click.stop>
      <div class="modal-header">
        <h2>Iniciar Sesión</h2>
        <button class="close-btn" @click="closeModal">&times;</button>
      </div>
      <div class="modal-body">
        <p>Para continuar con esta acción, necesitas iniciar sesión.</p>
        <button class="google-btn" @click="loginWithGoogle">
          <img src="https://developers.google.com/identity/images/g-logo.png" alt="Google" class="google-icon">
          Continuar con Google
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>

import { defineProps, defineEmits } from 'vue'

const props = defineProps({
  show: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['close', 'login-success'])

const closeModal = () => {
  emit('close')
}

const loginWithGoogle = () => {
  // Redirect to backend OAuth URL
  const apiUrl = import.meta.env.DEV
    ? 'http://localhost:5000'
    : 'https://admin-grupo17.proyecto2025.linti.unlp.edu.ar'
  console.log('API URL:', apiUrl)
  window.location.href = `${apiUrl}/api/auth/google`
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 8px;
  width: 90%;
  max-width: 400px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #eee;
}

.modal-header h2 {
  margin: 0;
  font-size: 1.5em;
  color: #333;
}

.close-btn {
  background: none;
  border: none;
  font-size: 1.5em;
  cursor: pointer;
  color: #666;
}

.modal-body {
  padding: 20px;
  text-align: center;
}

.google-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  background: #4285f4;
  color: white;
  border: none;
  padding: 12px 20px;
  border-radius: 4px;
  font-size: 1em;
  cursor: pointer;
  transition: background-color 0.2s;
  width: 100%;
}

.google-btn:hover {
  background: #3367d6;
}

.google-icon {
  width: 20px;
  height: 20px;
}
</style>
