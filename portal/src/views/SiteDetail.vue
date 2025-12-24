<template>
  <div v-if="loading" class="loading-state">Cargando sitio...</div>
  <div v-else-if="error" class="error-state">{{ error }}</div>

  <div v-else-if="site" class="site-detail-container">
    <!-- Botón Volver -->
    <button @click="goBack" class="back-button" aria-label="Volver al listado de sitios">
      <span aria-hidden="true">&leftarrow;</span> Volver
    </button>

    <!-- ENCABEZADO -->
    <header class="site-header">
      <div class="site-title-group">
        <h1>{{ site.name }}</h1>
        <p class="site-location">{{ site.location }}</p>
      </div>

      <div class="site-actions">
        <span :class="['conservation-chip', stateClass]">
          {{ site.state_of_conservation }}
        </span>

        <!-- FAVORITO -->
        <button @click="handleFavorite" :aria-label="isFavorite ? 'Quitar de favoritos' : 'Marcar como favorito'"
          :class="['favorite-button', { 'is-favorite': isLoggedIn() && isFavorite }]">
          <span v-if="!isLoggedIn() || !isFavorite" aria-hidden="true">🤍</span>
          <span v-else aria-hidden="true">❤️</span>
        </button>
      </div>
    </header>

    <!-- GALERÍA DE IMÁGENES -->
    <section class="site-images">
      <h2 class="visually-hidden">Imágenes del sitio</h2>

      <div v-if="imagesToShow.length" class="image-carousel">
        <img v-for="(image, index) in imagesToShow" :key="image.id ?? index" :src="image.url"
          :alt="image.title_alt || `Imagen de ${site.name} ${index + 1}`" :class="{ 'cover-image': image.is_cover }"
          loading="lazy" />
      </div>

      <p v-else class="no-images-text">
        Sitio sin imágenes disponibles.
      </p>
    </section>

    <!-- RESUMEN DE RATING -->
    <section v-if="reviewsEnabled" class="site-rating-summary"
      :aria-label="`Puntuación promedio del sitio: ${averageRating} de 5`">
      <div class="stars-container">
        <span v-for="n in 5" :key="n" :class="['star', { filled: n <= averageRating }]" aria-hidden="true">★</span>
      </div>
      <span class="review-count">({{ totalReviews }} reseñas)</span>
    </section>

    <hr />

    <!-- DESCRIPCIÓN -->
    <section class="site-description">
      <h2>Descripción</h2>

  <!-- Resumen -->
  <p v-if="!descriptionExpanded">
    {{ site.short_description }}
  </p>

  <!-- Completa -->
  <p v-else>
    {{ site.description }}
  </p>

  <!-- Botón -->
  <button
    v-if="hasLongDescription"
    @click="toggleDescription"
    class="toggle-description-button"
    type="button"
  >
    {{ descriptionExpanded ? 'Ver menos' : 'Ver más' }}
  </button>
</section>

    <hr />

    <!-- TAGS -->
    <section class="site-tags">
      <h2>Etiquetas</h2>
      <div class="tags-list">
        <button v-for="tag in siteTags" :key="tag" class="tag-button-wrapper" @click="navigateToTag(tag)"
          :aria-label="`Filtrar sitios por la etiqueta ${tag}`">
          <TagPill :text="tag" />
        </button>
      </div>
    </section>

    <hr />

    <!-- MAPA -->
    <section class="site-map">
      <h2>Ubicación</h2>
      <div class="map-component">
        <MapViewDetail v-if="site" :lat="site.lat" :lon="site.long" :initial-zoom="12" :marker-label="site.name"
          :marker-description="site.short_description || site.description" />
      </div>
    </section>

    <hr />

    <!-- RESEÑAS -->
    <section class="site-reviews">
      <div class="reviews-header">
        <h2>Reseñas y Calificaciones</h2>
        <div v-if="reviewsEnabled">
          <span v-if="checkingUserReview" class="loading-text-small">Verificando...</span>

          <button
            v-else-if="isLoggedIn() && userReview"
            class="write-review-button disabled"
            disabled
            title="Ya has dejado una reseña para este sitio"
          >
            ✔ Ya reseñaste este sitio
          </button>

          <button
            v-else
            @click="handleReview"
            class="write-review-button"
            type="button"
          >
            Escribir reseña
          </button>
        </div>
      </div>

      <!-- MENSAJE DE MANTENIMIENTO -->
      <div v-if="!reviewsEnabled" class="maintenance-message">
        <p>La sección de reseñas está deshabilitada temporalmente.</p>
      </div>

      <!-- FORMULARIO DE RESEÑA -->
      <div v-if="reviewFormVisible && reviewsEnabled" class="review-form-container">
        <h3>Tu Reseña</h3>

        <div v-if="reviewMessage.text" :class="['message', reviewMessage.type]">
          {{ reviewMessage.text }}
        </div>

        <form @submit.prevent="submitReview" class="review-form">
          <div class="form-group">
            <label for="review-rating">Puntuación (1-5):</label>
            <input id="review-rating" type="number" v-model.number="reviewRating" min="1" max="5" required />
            <span v-if="reviewErrors.rating" class="error-text">{{ reviewErrors.rating }}</span>
          </div>

          <div class="form-group">
            <label for="review-comment">Comentario (20-1000 caracteres):</label>
            <textarea id="review-comment" v-model="reviewComment" rows="5" placeholder="Comparte tu experiencia..."
              required></textarea>
            <span v-if="reviewErrors.comment" class="error-text">{{ reviewErrors.comment }}</span>
          </div>

          <div class="form-actions">
            <button type="submit" :disabled="reviewSubmitting" class="submit-button">
              {{ reviewSubmitting ? 'Enviando...' : 'Enviar Reseña' }}
            </button>
            <button type="button" @click="cancelReview" class="cancel-button">
              Cancelar
            </button>
          </div>
        </form>
      </div>

      <!-- LISTADO DE RESEÑAS -->
      <div v-if="!reviews.length && !reviewsLoading && reviewsEnabled">
        <p>Aún no hay reseñas aprobadas. ¡Sé el primero en escribir una!</p>
      </div>

      <ul v-if="reviewsEnabled" class="reviews-list">
        <li v-for="review in reviews" :key="review.id" class="review-item">
          <div class="review-meta">
            <span class="reviewer-alias">
              {{ review.userAlias || 'Usuario Anónimo' }}
            </span>
            <span class="review-date">
              {{ formatDate(review.inserted_at) }}
            </span>
          </div>

          <div class="review-rating-display">
            <span v-for="n in 5" :key="n" :class="['star', { filled: n <= review.rating }]" aria-hidden="true">★</span>
          </div>

          <p class="review-text">{{ review.comment }}</p>
        </li>
      </ul>

      <!-- PAGINACIÓN RESEÑAS -->
      <div v-if="reviewsEnabled" class="load-more-container">
        <div v-if="reviewsLoading" class="loading-state">
          Cargando más reseñas...
        </div>

        <button v-else-if="hayMasResenas" @click="cargarResenas" class="load-more-button" type="button"
          aria-live="polite">
          Cargar más reseñas ({{ reviewsMeta.total - reviews.length }})
        </button>

        <p v-else-if="reviews.length > 0" class="no-more-reviews">
          No hay más reseñas para mostrar.
        </p>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

import TagPill from '../components/TagPill.vue'
import MapViewDetail from '../components/MapDetailView.vue'

// 1. Estado para controlar si la vista está lista
const isMounted = ref(false);

// 2. Usar onMounted para cambiar el estado
onMounted(() => {
  // Retrasamos ligeramente la aparición del mapa.
  // Esto asegura que el DOM esté completamente estabilizado.
  setTimeout(() => {
    isMounted.value = true;
  }, 10);
});











const emit = defineEmits(['show-login-modal'])
const $emit = emit

const route = useRoute()
const router = useRouter()

const site = ref({
  id: route.params.id,
  name: '',
  short_description: '',
  description: '',
  city: '',
  province: '',
  country: '',
  location: '',
  lat: -34.921,
  long: -57.954,
  tags: [],
  state_of_conservation: 'Desconocido',
  images: [],
  average_rating: 0,
  reviews_count: 0,
})

const loading = ref(false)
const error = ref('')

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'https://admin-grupo17.proyecto2025.linti.unlp.edu.ar'

const cargarSitio = async () => {
  const id = route.params.id
  if (!id) return

  loading.value = true
  error.value = ''

  try {
    const base = API_BASE_URL.replace(/\/$/, '')
    const { data } = await axios.get(`${base}/api/sites/${id}`)

    site.value = {
      id: data.id,
      name: data.name,
      short_description: data.short_description,
      description: data.description || '',
      city: data.city,
      province: data.province,
      country: data.country,
      location: [data.city, data.province, data.country].filter(Boolean).join(', '),
      lat: data.lat,
      long: data.long,
      tags: Array.isArray(data.tags) ? data.tags : [],
      state_of_conservation: data.state_of_conservation || 'Desconocido',
      images: Array.isArray(data.images)
        ? data.images.sort(
          (a, b) =>
            (b.is_cover ? 1 : 0) - (a.is_cover ? 1 : 0) ||
            (a.sort_order ?? 0) - (b.sort_order ?? 0),
        )
        : [],
      average_rating: data.average_rating || 0,
      reviews_count: data.reviews_count || 0,
    }
    // Increment view count after loading the site
    // console.log('🔄 Incrementing view count for site:', id)
    try {
      await fetch(`${base}/api/sites/${id}/view`, { method: 'POST' })
    } catch (viewError) {
      console.error('Error incrementando el contador de vistas:', viewError)
    }

    // Cargar estado de reseñas
    try {
      const maintenanceResponse = await axios.get(`${base}/api/maintenance/resenas`)
      reviewsEnabled.value = maintenanceResponse.data.active
    } catch (maintenanceError) {
      console.error('Error cargando estado de reseñas:', maintenanceError)
      reviewsEnabled.value = true // Por defecto habilitado si falla
    }
  } catch (e) {
    console.error('Error cargando sitio:', e)
    if (e.message.includes('HTTP')) {
      error.value = `Error del servidor: ${e.message}`
    } else if (e.message.includes('JSON')) {
      error.value = 'Error: La respuesta del servidor no es válida.'
    } else {
      error.value = 'No se pudo cargar el sitio.'
    }
    console.error(e)
    error.value = 'No se pudo cargar el sitio.'
  } finally {
    loading.value = false
  }

  await cargarFavorito();
}

/* -------------------- RESEÑAS -------------------- */
const reviews = ref([])
const REVIEWS_PER_PAGE = 25
const reviewsMeta = ref({ page: 1, per_page: REVIEWS_PER_PAGE, total: 0 })
const reviewsLoading = ref(false)
const reviewsError = ref('')
const userReview = ref(null)
const checkingUserReview = ref(false)
const hayMasResenas = computed(() => reviews.value.length < (reviewsMeta.value.total || 0))

const reviewFormVisible = ref(false)
const reviewRating = ref(5)
const reviewComment = ref('')
const reviewSubmitting = ref(false)
const reviewErrors = ref({})
const reviewMessage = ref({ type: '', text: '' })

const reviewsEnabled = ref(true)

const checkUserReview = async () => {
  // Si no hay token, ni intentamos
  if (!isLoggedIn()) {
    userReview.value = null
    return
  }

  checkingUserReview.value = true
  const siteId = route.params.id

  try {
    const base = API_BASE_URL.replace(/\/$/, '')
    const token = localStorage.getItem('token')

    // Llamada al endpoint que indicaste
    const { data } = await axios.get(`${base}/api/me/review/${siteId}`, {
      headers: { Authorization: `Bearer ${token}` }
    })

    // Asumimos que si la API devuelve un objeto con datos, es que hay reseña.
    // Ajusta esta condición según si tu backend devuelve null, {}, o 204 No Content cuando no hay reseña.
    if (data && data.id) {
      userReview.value = data
    } else {
      userReview.value = null
    }

  } catch (e) {
    // Si da 404 u otro error, asumimos que no hay reseña o no se pudo verificar
    userReview.value = null
    console.error("No se encontró reseña previa o error verificando:", e)
  } finally {
    checkingUserReview.value = false
  }
}

const cargarResenas = async () => {
  if (reviewsLoading.value) return

  reviewsLoading.value = true
  reviewsError.value = ''

  try {
    const base = API_BASE_URL.replace(/\/$/, '')
    const url = `${base}/api/sites/${route.params.id}/reviews?page=${reviewsMeta.value.page}&per_page=${reviewsMeta.value.per_page}`
    const { data } = await axios.get(url)


    const items = Array.isArray(data?.data) ? data.data : []

    if (reviewsMeta.value.page === 1) {
      reviews.value = items
    } else {
      reviews.value.push(...items)
    }

    if (data?.meta) {
      reviewsMeta.value.total = data.meta.total ?? reviewsMeta.value.total
    }

    if (items.length > 0) {
      reviewsMeta.value.page += 1
    }
  } catch (e) {
    console.error(e)
    reviewsError.value = 'No se pudieron obtener las reseñas. Intenta nuevamente más tarde.'
  } finally {
    reviewsLoading.value = false
  }
}

const submitReview = async () => {
  if (!isLoggedIn()) {
    $emit('show-login-modal')
    return
  }

  if (!reviewsEnabled.value) {
    reviewMessage.value = { type: 'error', text: 'La sección de reseñas está deshabilitada.' }
    return
  }

  const localErrors = {}
  const trimmedComment = reviewComment.value.trim()

  if (!trimmedComment) {
    localErrors.comment = 'La reseña es obligatoria.'
  } else if (trimmedComment.length < 20 || trimmedComment.length > 1000) {
    localErrors.comment = 'La reseña debe tener entre 20 y 1000 caracteres.'
  }

  const ratingValue = Number(reviewRating.value)
  if (!Number.isInteger(ratingValue) || ratingValue < 1 || ratingValue > 5) {
    localErrors.rating = 'La puntuación debe estar entre 1 y 5.'
  }

  reviewErrors.value = localErrors
  if (Object.keys(localErrors).length) return

  reviewSubmitting.value = true
  reviewMessage.value = { type: '', text: '' }

  try {
    const token = localStorage.getItem('token')
    if (!token) {
      $emit('show-login-modal')
      return
    }

    const base = API_BASE_URL.replace(/\/$/, '')
    const url = `${base}/api/sites/${site.value.id}/reviews`

    await axios.post(
      url,
      { rating: ratingValue, comment: trimmedComment },
      {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      },
    )

    reviewMessage.value = {
      type: 'success',
      text: 'Tu reseña fue enviada y quedará pendiente de aprobación.',
    }
    reviewFormVisible.value = false
    resetReviewForm()
    await checkUserReview()
  } catch (err) {
    const serverError = err.response?.data?.error
    if (serverError?.details) {
      reviewErrors.value = Object.fromEntries(
        Object.entries(serverError.details).map(([key, value]) => [
          key,
          Array.isArray(value) ? value[0] : value,
        ]),
      )
    } else if (serverError?.message) {
      reviewMessage.value = { type: 'error', text: serverError.message }
    } else {
      reviewMessage.value = {
        type: 'error',
        text: 'No pudimos guardar tu reseña. Intenta nuevamente.',
      }
    }
  } finally {
    reviewSubmitting.value = false
  }
}

/* -------------------- NAVEGACIÓN -------------------- */
const goBack = () => {
  router.go(-1)
}

/* -------------------- FAVORITOS -------------------- */
const isFavorite = ref(false)

const cargarFavorito = async () => {
  if (!isLoggedIn()) return

  try {
    const token = localStorage.getItem('token')
    const base = API_BASE_URL.replace(/\/$/, '')

    const { data } = await axios.get(`${base}/api/me/favorites`, {
      headers: { Authorization: `Bearer ${token}` }
    })
    // Si está en mis favs lo marco (rojo je)
    isFavorite.value = data.data.some(fav => fav.id === site.value.id)

  } catch (error) {
    console.error("No se pudo cargar favoritos:", error)
  }
}


const handleFavorite = async () => {
  if (!isLoggedIn()) {
    $emit('show-login-modal')
    return
  }

  const token = localStorage.getItem('token')
  const base = API_BASE_URL.replace(/\/$/, '')

  try {
    if (!isFavorite.value) {
      await axios.put(
        `${base}/api/sites/${site.value.id}/favorite`,
        {},
        { headers: { Authorization: `Bearer ${token}` } }
      )
      isFavorite.value = true
    } else {
      await axios.delete(
        `${base}/api/sites/${site.value.id}/favorite`,
        { headers: { Authorization: `Bearer ${token}` } }
      )
      isFavorite.value = false
    }
  } catch (error) {
    console.error("Error cambiando favorito:", error)
  }
}

const handleReview = () => {
  if (!isLoggedIn()) {
    $emit('show-login-modal')
  } else {
    reviewMessage.value = { type: '', text: '' }
    reviewErrors.value = {}
    reviewFormVisible.value = !reviewFormVisible.value
  }
}

const resetReviewForm = () => {
  reviewRating.value = 5
  reviewComment.value = ''
  reviewErrors.value = {}
}

const cancelReview = () => {
  reviewFormVisible.value = false
  resetReviewForm()
}

const isLoggedIn = () => {
  return !!localStorage.getItem('token')
}

/* -------------------- DESCRIPCIÓN -------------------- */
const descriptionExpanded = ref(false)

const hasLongDescription = computed(() =>
  site.value.description && site.value.description.trim().length > 0
)

const toggleDescription = () => {
  descriptionExpanded.value = !descriptionExpanded.value
}

/* -------------------- TAGS -------------------- */
const siteTags = computed(() => site.value.tags || [])

const navigateToTag = (tag) => {
  router.push({ name: 'sites', query: { tags: tag } })
}

/* -------------------- IMÁGENES -------------------- */
const imagesToShow = computed(() => {
  const images = site.value.images || []
  if (!images.length) return []
  return images
})

/* -------------------- COMPUTADAS UI -------------------- */
const stateClass = computed(() => {
  const state = (site.value.state_of_conservation || '').toLowerCase()
  if (state.includes('bueno')) return 'good'
  if (state.includes('regular')) return 'regular'
  if (state.includes('malo')) return 'bad'
  return 'unknown'
})

const averageRating = computed(() => Math.round(site.value.average_rating))
const totalReviews = computed(() => site.value.reviews_count)

const formatDate = (dateString) => {
  if (!dateString) return 'Fecha desconocida'
  const options = { year: 'numeric', month: 'short', day: 'numeric' }
  return new Date(dateString).toLocaleDateString('es-AR', options)
}

onMounted(() => {
  cargarSitio()
  cargarResenas()
  checkUserReview()
})
</script>

<style scoped>
/* ACCESIBILIDAD: texto sólo para lectores de pantalla */
.visually-hidden {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

/* --------- MOBILE FIRST --------- */
.site-detail-container {
  padding: 16px;
  max-width: 100%;
  margin: 0 auto;
  font-family: Arial, sans-serif;
  color: #333;
}

.loading-state,
.error-state {
  text-align: center;
  padding: 20px;
  font-size: 1.1em;
}

.back-button {
  background: none;
  border: none;
  color: #007bff;
  padding: 0;
  cursor: pointer;
  margin-bottom: 16px;
  font-size: 1em;
  display: inline-flex;
  align-items: center;
}

/* HEADER */
.site-header {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 16px;
}

.site-title-group h1 {
  font-size: 1.8em;
  margin: 0;
}

.site-location {
  font-size: 1em;
  color: #666;
  margin-top: 4px;
}

.site-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

/* CHIP DE CONSERVACIÓN */
.conservation-chip {
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.8em;
  font-weight: bold;
  color: #fff;
}

.conservation-chip.good {
  background-color: #28a745;
}

.conservation-chip.regular {
  background-color: #ffc107;
  color: #333;
}

.conservation-chip.bad {
  background-color: #dc3545;
}

.conservation-chip.unknown {
  background-color: #6c757d;
}

/* FAVORITO */
.favorite-button {
  background: none;
  border: none;
  font-size: 1.5em;
  cursor: pointer;
  color: #666;
  transition: transform 0.2s;
}

.favorite-button:hover {
  transform: scale(1.1);
}

.favorite-button.is-favorite {
  color: #ff4500;
}

/* GALERÍA (carrusel horizontal simple) */
.site-images {
  margin-bottom: 20px;
}

.image-carousel {
  display: flex;
  gap: 10px;
  overflow-x: auto;
  padding-bottom: 8px;
  scroll-snap-type: x mandatory;
}

.image-carousel img {
  flex: 0 0 80%;
  max-width: 80%;
  height: 220px;
  object-fit: cover;
  border-radius: 8px;
  scroll-snap-align: center;
}

.image-carousel img.cover-image {
  flex: 0 0 90%;
  max-width: 90%;
}

.no-images-text {
  font-size: 0.9em;
  color: #777;
}

/* RATING */
.site-rating-summary {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 20px;
}

/* Para el resumen arriba */
.stars-container {
  font-size: 1.2em;
  color: #ccc;
  /* gris base */
}

.star {
  cursor: default;
}

.star.filled {
  color: #ffc107;
  /* amarilla */
}

/* Para las reseñas individuales: gris en las vacías */
.review-rating-display {
  font-size: 1em;
  margin-bottom: 6px;
  color: #ccc;
  /* 👈 esto hace grises las no llenas */
}

.review-count {
  font-size: 0.9em;
  color: #666;
}

hr {
  border: 0;
  border-top: 1px solid #eee;
  margin: 20px 0;
}

/* DESCRIPCIÓN */
.site-description h2,
.site-tags h2,
.site-map h2,
.site-reviews h2 {
  font-size: 1.4em;
  margin-bottom: 10px;
}

.description-text {
  max-height: 100px;
  overflow: hidden;
  transition: max-height 0.3s ease-out;
}

.description-text.expanded {
  max-height: 1000px;
}

.toggle-description-button {
  background: none;
  border: none;
  color: #007bff;
  padding: 0;
  margin-top: 8px;
  cursor: pointer;
  font-size: 0.9em;
}

/* TAGS */
.tags-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

/* MAPA */
.map-component {
  height: 300px;
  width: 100%;
  border-radius: 8px;
  overflow: hidden;
}

/* RESEÑAS */
.reviews-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.write-review-button {
  background-color: #007bff;
  color: white;
  border: none;
  padding: 8px 12px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9em;
}

.write-review-button.disabled {
  background-color: #4caf50;
  opacity: 0.8;
  cursor: not-allowed;
  border-color: transparent;
}

.loading-text-small {
  font-size: 0.9rem;
  color: #666;
  margin-right: 1rem;
}

.reviews-list {
  list-style: none;
  padding: 0;
}

.review-item {
  border: 1px solid #eee;
  padding: 12px;
  margin-bottom: 12px;
  border-radius: 6px;
}

.review-meta {
  display: flex;
  justify-content: space-between;
  font-size: 0.8em;
  margin-bottom: 4px;
}

.reviewer-alias {
  font-weight: bold;
}

.review-date {
  color: #888;
}

.review-rating-display {
  font-size: 1em;
  margin-bottom: 6px;
}

.review-text {
  margin: 0;
  font-size: 0.9em;
}

.load-more-container {
  text-align: center;
  margin-top: 15px;
}

.load-more-button {
  background: none;
  border: 1px solid #007bff;
  color: #007bff;
  padding: 8px 15px;
  border-radius: 4px;
  cursor: pointer;
}

.no-more-reviews {
  font-style: italic;
  color: #888;
}

/* FORMULARIO RESEÑA */
.review-form-container {
  background-color: #f9f9f9;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.review-form {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.form-group {
  display: flex;
  flex-direction: column;
}

.form-group label {
  font-weight: bold;
  margin-bottom: 4px;
}

.form-group input,
.form-group textarea {
  padding: 8px;
  border: 1px solid #ccc;
  border-radius: 4px;
  font-size: 1em;
}

.error-text {
  color: #dc3545;
  font-size: 0.85em;
  margin-top: 4px;
}

.message {
  padding: 10px;
  border-radius: 4px;
  margin-bottom: 10px;
}

.message.success {
  background-color: #d4edda;
  color: #155724;
  border: 1px solid #c3e6cb;
}

.message.error {
  background-color: #f8d7da;
  color: #721c24;
  border: 1px solid #f5c6cb;
}

.form-actions {
  display: flex;
  gap: 10px;
  margin-top: 10px;
}

.submit-button,
.cancel-button {
  padding: 10px 15px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: bold;
}

.submit-button {
  background-color: #28a745;
  color: white;
}

.cancel-button {
  background-color: #6c757d;
  color: white;
}

/* MENSAJE DE MANTENIMIENTO */
.maintenance-message {
  background-color: #f8f9fa;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  padding: 15px;
  margin-bottom: 20px;
  text-align: center;
}

.maintenance-message p {
  margin: 0;
  color: #6c757d;
  font-style: italic;
}

.tag-button-wrapper {
  background: none;
  border: none;
  padding: 0;
  margin: 0;
  cursor: pointer;
  display: inline-flex;
  border-radius: 8px;
}

.tag-button-wrapper:focus-visible {
  outline: 2px solid #4f46e5;
  outline-offset: 2px;
}

.tag-button-wrapper * {
  pointer-events: none;
}

/* --------- TABLET / DESKTOP --------- */
@media (min-width: 768px) {
  .site-detail-container {
    max-width: 900px;
    padding: 24px;
  }

  .site-header {
    flex-direction: row;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 24px;
  }

  .site-title-group h1 {
    font-size: 2.2em;
  }

  .site-actions {
    flex-direction: column;
    align-items: flex-end;
    gap: 10px;
  }

  .image-carousel img {
    flex: 0 0 45%;
    max-width: 45%;
    height: 260px;
  }

  .map-component {
    height: 400px;
  }

  .reviews-header {
    margin-top: 30px;
  }

  .review-item {
    display: grid;
    grid-template-areas:
      'alias date'
      'rating rating'
      'text text';
    grid-template-columns: 1fr auto;
    gap: 4px 10px;
    padding: 15px;
  }

  .reviewer-alias {
    grid-area: alias;
  }

  .review-date {
    grid-area: date;
  }

  .review-rating-display {
    grid-area: rating;
  }

  .review-text {
    grid-area: text;
  }
}
</style>
