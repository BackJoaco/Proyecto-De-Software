<template>
  <nav class="sidebar" :class="{ hidden: isHidden }">
    <ul>
      <li><router-link to="/">Inicio</router-link></li>
      <li><router-link to="/sites">Sitios Históricos</router-link></li>
      <li><a href="#Reseñas">Reseñas</a></li>
    </ul>
  </nav>
</template>

<script setup>

defineProps({
  isHidden: {
    type: Boolean,
    default: true
  }
})
</script>

<style scoped>
/* Scoped styles if needed */
</style>
