<template>
  <header class="topbar">
    <div class="sites-link">
      <router-link to="/sites">
        <span>Todos los sitios</span>
      </router-link>
    </div>
    <div class="logo">
      <router-link to="/">
        <i class='bx  bx-castle'></i>
      </router-link>
    </div>
    <div class="user-menu" v-if="isLoggedIn">
      <div class="dropdown" ref="dropdownContainer">
        <button @click="toggleDropdown" class="dropdown-btn">
          <span class="user-name">{{ user.name }}</span>
          <img :src="user.picture" :alt="user.name" class="user-avatar">
          <i class='bx  bx-caret-down'></i>
        </button>
        <div v-if="isOpen" class="dropdown-menu">
          <router-link to="/my-favorites" class="menu-item" @click="closeDropdown">Mis favoritos</router-link>
          <router-link to="/my-reviews" class="menu-item" @click="closeDropdown">Mis Reseñas</router-link>
          <hr>
          <button @click="logout(); closeDropdown()" class="menu-item logout">Cerrar Sesión</button>
        </div>
      </div>
    </div>
    <div class="user-menu" v-else>
      <button @click="showLoginModal" class="login-btn">Iniciar Sesión</button>
    </div>
  </header>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const emit = defineEmits(['toggle-sidebar', 'show-login-modal'])

const $emit = emit

const user = ref(null)
const token = ref(localStorage.getItem('token'))
const isOpen = ref(false);
const dropdownContainer = ref(null);

const isLoggedIn = computed(() => !!token.value && !!user.value)

const toggleDropdown = () => {
  isOpen.value = !isOpen.value;
}

const closeDropdown = () => {
  isOpen.value = false;
}

const handleClickOutside = (event) => {
  if (!isOpen.value) return;
  if (dropdownContainer.value && !dropdownContainer.value.contains(event.target)) {
    isOpen.value = false;
  }
}

const showLoginModal = () => {
  $emit('show-login-modal')
}

const logout = () => {
  localStorage.removeItem('token')
  token.value = null
  user.value = null
  router.push('/')
}
// esto te agrega un avatar por defecto con las iniciales del nombre
const defaultAvatar = (name = '') => {
  const initials = name
    .split(' ')
    .filter(Boolean)
    .map((chunk) => chunk[0]?.toUpperCase())
    .slice(0, 2)
    .join('') || 'U'
  return `https://ui-avatars.com/api/?name=${encodeURIComponent(initials)}&background=2c3e50&color=fff`
}

const loadUserFromToken = () => {
  if (!token.value) {
    user.value = null
    return
  }
  try {
    const [, payloadBase64] = token.value.split('.')
    if (!payloadBase64) throw new Error('Token inválido')
    const payload = JSON.parse(atob(payloadBase64))
    const name = payload.name || 'Usuario'
    user.value = {
      id: payload.user_id || payload.sub,
      email: payload.email || '',
      name,
      picture: payload.picture || defaultAvatar(name)
    }
  } catch (error) {
    console.error('Error parsing token:', error)
    logout()
  }
}

const handleStorageChange = (event) => {
  if (event.key === 'token') {
    token.value = event.newValue
    loadUserFromToken()
  }
}

onMounted(() => {
  loadUserFromToken()
  window.addEventListener('click', handleClickOutside);
  window.addEventListener('storage', handleStorageChange)
})

onBeforeUnmount(() => {
  window.removeEventListener('click', handleClickOutside);
  window.removeEventListener('storage', handleStorageChange)
})
</script>

<style scoped>
.topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 20px;
  background-color: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
}

.user-menu {
  display: flex;
  align-items: center;
  gap: 10px;
}

.logo .bx-castle {
    font-size: 3rem;
}

.sites-link span {
  color: #fff;
}

.sites-link a{
  text-decoration: none;
}

.dropdown {
  position: relative;
  display: inline-block;
}

.dropdown-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;

  background-color: #2c3e50;
  color: white;
  padding: 10px 15px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.user-avatar {
  width: 2.5rem;
  height: 2.5rem;
  border-radius: 50%;
  object-fit: cover;
}

.user-name {
  font-size: 1.1em;
  color: #fff;
  white-space: nowrap;
}

/* El menú flota sobre el contenido */
.dropdown-menu {
  position: absolute;
  top: 100%; /* Justo debajo del botón */
  right: 0;  /* Alineado a la derecha del botón (o left: 0 para izquierda) */
  background-color: white;
  min-width: 160px;
  box-shadow: 0px 8px 16px rgba(0,0,0,0.2);
  border-radius: 4px;
  z-index: 1000; /* Asegura que quede por encima de otros elementos */
  padding: 5px 0;
  margin-top: 5px;
}

.menu-item {
  color: #333;
  padding: 10px 15px;
  text-decoration: none;
  display: block;
  cursor: pointer;
  border: none;
  background: none;
  width: 100%;
  text-align: left;
  font-size: 14px;
}

.menu-item:hover {
  background-color: #f1f1f1;
}

.logout {
  color: #e74c3c;
}

hr {
  border: 0;
  border-top: 1px solid #eee;
  margin: 5px 0;
}

.my-reviews-link {
  text-decoration: none;
  font-weight: 600;
  color: #ffffff;
}

.logout-btn, .login-btn {
  background: #f44336;
  color: white;
  border: none;
  padding: 6px 12px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9em;
}

.login-btn {
  background: #4caf50;
}

.logout-btn:hover, .login-btn:hover {
  opacity: 0.8;
}
</style>

