<template>
  <div class="login-view">
    <h1>Login</h1>
    <p v-if="loading">Redirigiendo...</p>
    <p v-else-if="error">Error en el login. Redirigiendo...</p>
    <p v-else>Procesando login...</p>
  </div>
</template>

<script>
import { authService } from '../services/authServices.js'

export default {
  name: 'LoginView',
  data() {
    return {
      loading: true,
      error: false
    }
  },
  mounted() {
    // Check if token is in query params and handle login
    const urlParams = new URLSearchParams(window.location.search)
    const token = urlParams.get('token')
    if (token) {
      try {
        authService.saveToken(token)
        // Emit event to notify parent components about login
        this.$emit('login-success')
        // Redirect to home page
        this.$router.push('/')
      } catch (error) {
        console.error('Error saving token:', error)
        this.error = true
        setTimeout(() => {
          this.$router.push('/')
        }, 2000)
      }
    } else {
      // No token, redirect to home
      this.loading = false
      setTimeout(() => {
        this.$router.push('/')
      }, 1000)
    }
  }
}
</script>

<style scoped>
.login-view {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100vh;
}
</style>
