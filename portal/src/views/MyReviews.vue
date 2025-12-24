<template>
  <section class="my-reviews">
    <header class="page-header">
      <h1>Mis Reseñas</h1>
      <p>Gestioná las reseñas que dejaste en los sitios históricos.</p>
    </header>

    <div v-if="error" class="alert error">{{ error }}</div>
    <div v-if="feedback.text" :class="['alert', feedback.type]">
      {{ feedback.text }}
    </div>

    <div class="list-controls" v-if="!loading">
      <label class="control-label" for="order">Ordenar por fecha:</label>
      <select id="order" v-model="orderDirection" @change="changeOrder">
        <option value="desc">Más recientes</option>
        <option value="asc">Más antiguas</option>
      </select>
    </div>

    <div v-if="loading" class="loading">Cargando reseñas...</div>

    <div v-else>
      <p v-if="!reviews.length" class="empty-state">
        Todavía no dejaste reseñas. Visitá un sitio para compartir tu opinión.
      </p>

      <div class="reviews-grid">
        <article v-for="review in reviews" :key="review.id" class="review-card">
          <header class="card-header">
            <div>
              <h3>{{ review.site?.name || 'Sitio desconocido' }}</h3>
              <small class="site-meta">
                {{ [review.site?.city, review.site?.province].filter(Boolean).join(', ') }}
              </small>
            </div>
            <span :class="['status-pill', review.status]">{{ statusLabel(review.status) }}</span>
          </header>

          <div class="card-meta-row">
            <div class="meta-dates">
              <span>Creada: {{ formatDate(review.inserted_at) }}</span>
              <span>Actualizada: {{ formatDate(review.updated_at) }}</span>
            </div>
            <div class="rating-block">
              <div class="stars">
                <span
                  v-for="n in 5"
                  :key="n"
                  :class="['star', { filled: n <= review.rating }]"
                >
                  ★
                </span>
              </div>
              <small class="rating-text">{{ review.rating }}/5</small>
            </div>
          </div>

          <p class="comment">
            {{ displayComment(review) }}
            <button
              v-if="isTruncated(review)"
              class="read-more"
              type="button"
              @click="toggleExpand(review.id)"
            >
              {{ isExpanded(review.id) ? 'Ver menos' : '... Ver más' }}
            </button>
          </p>
          <p v-if="review.status === 'rejected' && review.rejection_reason" class="rejection">
            Motivo del rechazo: <strong>{{ review.rejection_reason }}</strong>
          </p>

          <div v-if="editingReviewId === review.id" class="edit-form">
            <label for="rating">Puntuación</label>
            <select id="rating" v-model.number="form.rating">
              <option v-for="value in [5, 4, 3, 2, 1]" :key="value" :value="value">
                {{ value }} ⭐️
              </option>
            </select>
            <p v-if="formErrors.rating" class="field-error">{{ formErrors.rating }}</p>

            <label for="comment">Reseña</label>
            <textarea
              id="comment"
              v-model="form.comment"
              rows="4"
              maxlength="1000"
              placeholder="Contanos tu experiencia (20 a 1000 caracteres)"
            ></textarea>
            <p v-if="formErrors.comment" class="field-error">{{ formErrors.comment }}</p>

            <div class="form-actions">
              <button class="action-btn primary" :disabled="formSubmitting" @click="submitEdit(review.id)">
                {{ formSubmitting ? 'Guardando...' : 'Guardar cambios' }}
              </button>
              <button class="action-btn secondary" :disabled="formSubmitting" @click="cancelEdit">
                Cancelar
              </button>
            </div>
          </div>
          <div v-else class="card-actions">
            <button class="action-btn secondary" @click="startEdit(review)">Editar</button>
            <button class="action-btn danger" @click="deleteReview(review.id)">Eliminar</button>
          </div>
        </article>
      </div>

      <div v-if="totalPages > 1" class="pagination">
        <button :disabled="currentPage === 1" @click="changePage(currentPage - 1)">Anterior</button>
        <span>Página {{ currentPage }} de {{ totalPages }}</span>
        <button :disabled="currentPage === totalPages" @click="changePage(currentPage + 1)">Siguiente</button>
      </div>
    </div>
  </section>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'https://admin-grupo17.proyecto2025.linti.unlp.edu.ar';
const token = ref(localStorage.getItem('token'))

const reviews = ref([])
const loading = ref(false)
const error = ref('')
const feedback = ref({ type: '', text: '' })

const currentPage = ref(1)
const perPage = ref(25)
const totalItems = ref(0)
const totalPages = computed(() => Math.max(1, Math.ceil(totalItems.value / perPage.value)))
const orderDirection = ref('desc')

const editingReviewId = ref(null)
const form = reactive({
  rating: 5,
  comment: ''
})
const formErrors = reactive({})
const formSubmitting = ref(false)
const expandedIds = ref(new Set())
const MAX_COMMENT_PREVIEW = 220

const statusLabel = (status) => {
  const map = {
    pending: 'Pendiente',
    approved: 'Aprobada',
    rejected: 'Rechazada'
  }
  return map[status] || status
}

const formatDate = (isoString) => {
  if (!isoString) return '-'
  const date = new Date(isoString)
  if (Number.isNaN(date.getTime())) return isoString
  return date.toLocaleString('es-AR', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const ensureLoggedIn = () => {
  if (!token.value) {
    router.push('/')
    throw new Error('Necesitas iniciar sesión')
  }
}

const authHeaders = () => ({
  Authorization: `Bearer ${token.value}`
})

const fetchReviews = async () => {
  try {
    ensureLoggedIn()
  } catch {
    return
  }
  loading.value = true
  error.value = ''
  try {
    const { data } = await axios.get(`${API_BASE_URL}/api/me/reviews`, {
      params: {
        page: currentPage.value,
        per_page: perPage.value,
        order_by: 'updated_at',
        direction: orderDirection.value
      },
      headers: authHeaders()
    })
    reviews.value = data?.data || []
    totalItems.value = data?.meta?.total ?? 0
    currentPage.value = data?.meta?.page ?? currentPage.value
    perPage.value = data?.meta?.per_page ?? perPage.value
  } catch (err) {
    if (err.response?.status === 401) {
      localStorage.removeItem('token')
      token.value = null
      router.push('/')
    } else {
      error.value = err.response?.data?.error?.message || 'No pudimos obtener tus reseñas.'
    }
  } finally {
    loading.value = false
  }
}

const changePage = (page) => {
  currentPage.value = page
  fetchReviews()
}

const changeOrder = () => {
  currentPage.value = 1
  fetchReviews()
}

const startEdit = (review) => {
  editingReviewId.value = review.id
  form.rating = review.rating
  form.comment = review.comment
  Object.keys(formErrors).forEach((key) => delete formErrors[key])
  feedback.value = { type: '', text: '' }
}

const cancelEdit = () => {
  editingReviewId.value = null
  Object.keys(formErrors).forEach((key) => delete formErrors[key])
}

const validateForm = () => {
  Object.keys(formErrors).forEach((key) => delete formErrors[key])
  if (!Number.isInteger(form.rating) || form.rating < 1 || form.rating > 5) {
    formErrors.rating = 'La puntuación debe estar entre 1 y 5.'
  }
  const trimmed = form.comment.trim()
  if (!trimmed) {
    formErrors.comment = 'La reseña es obligatoria.'
  } else if (trimmed.length < 20 || trimmed.length > 1000) {
    formErrors.comment = 'La reseña debe tener entre 20 y 1000 caracteres.'
  }
  return Object.keys(formErrors).length === 0
}

const submitEdit = async (reviewId) => {
  if (!validateForm()) return
  formSubmitting.value = true
  try {
    await axios.put(
      `${API_BASE_URL}/api/me/reviews/${reviewId}`,
      { rating: form.rating, comment: form.comment.trim() },
      { headers: authHeaders() }
    )
    feedback.value = {
      type: 'success',
      text: 'La reseña fue editada y se revisará nuevamente.'
    }
    editingReviewId.value = null
    fetchReviews()
  } catch (err) {
    const details = err.response?.data?.error?.details
    if (details) {
      Object.entries(details).forEach(([key, value]) => {
        formErrors[key] = Array.isArray(value) ? value[0] : value
      })
    } else {
      feedback.value = {
        type: 'error',
        text: err.response?.data?.error?.message || 'No pudimos actualizar la reseña.'
      }
    }
  } finally {
    formSubmitting.value = false
  }
}

const deleteReview = async (reviewId) => {
  const confirmed = window.confirm('¿Seguro que querés eliminar esta reseña?')
  if (!confirmed) return
  try {
    await axios.delete(`${API_BASE_URL}/api/me/reviews/${reviewId}`, { headers: authHeaders() })
    feedback.value = { type: 'success', text: 'Reseña eliminada.' }
    if (reviews.value.length === 1 && currentPage.value > 1) {
      currentPage.value -= 1
    }
    fetchReviews()
  } catch (err) {
    feedback.value = {
      type: 'error',
      text: err.response?.data?.error?.message || 'No pudimos eliminar la reseña.'
    }
  }
}

const isTruncated = (review) => (review?.comment?.length || 0) > MAX_COMMENT_PREVIEW

const isExpanded = (reviewId) => expandedIds.value.has(reviewId)

const toggleExpand = (reviewId) => {
  const next = new Set(expandedIds.value)
  if (next.has(reviewId)) {
    next.delete(reviewId)
  } else {
    next.add(reviewId)
  }
  expandedIds.value = next
}

const displayComment = (review) => {
  const text = review.comment || ''
  if (!isTruncated(review) || isExpanded(review.id)) return text
  return text.slice(0, MAX_COMMENT_PREVIEW).trimEnd()
}

onMounted(() => {
  if (!token.value) {
    router.push('/')
    return
  }
  fetchReviews()
})
</script>

<style scoped>
.my-reviews {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.page-header h1 {
  margin: 0;
  color: #2c3e50;
}

.page-header p {
  color: #7f8c8d;
  margin-top: 4px;
}

.alert {
  padding: 12px 16px;
  border-radius: 8px;
  margin-bottom: 16px;
}

.alert.error {
  background: #fdecea;
  color: #c0392b;
}

.alert.success {
  background: #eafaf1;
  color: #1e8449;
}

.list-controls {
  margin: 12px 0 8px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.control-label {
  font-weight: 600;
  color: #2c3e50;
}

.list-controls select {
  padding: 6px 10px;
  border-radius: 6px;
  border: 1px solid #dcdfe3;
}

.loading {
  padding: 20px;
  text-align: center;
  color: #7f8c8d;
}

.empty-state {
  color: #7f8c8d;
  text-align: center;
  margin-top: 40px;
}

.reviews-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 20px;
}

.review-card {
  border: 1px solid #ecf0f1;
  border-radius: 12px;
  padding: 16px;
  background: #fff;
  height: 100%;
  position: relative;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-right: 90px;
}

.card-header h3 {
  margin: 0;
  color: #34495e;
}

.site-meta {
  color: #95a5a6;
}

.status-pill {
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 0.85rem;
  font-weight: 600;
  text-transform: capitalize;
  position: absolute;
  top: 14px;
  right: 16px;
}

.status-pill.pending {
  background: #fff3cd;
  color: #b7950b;
}

.status-pill.approved {
  background: #eafaf1;
  color: #1e8449;
}

.status-pill.rejected {
  background: #fdecea;
  color: #c0392b;
}

.meta-dates {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  margin: 8px 0;
  color: #7f8c8d;
  font-size: 0.9rem;
}

.card-meta-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 6px;
  flex-wrap: wrap;
}

.rating-block {
  display: inline-flex;
  align-items: center;
  justify-content: flex-end;
  gap: 6px;
  min-width: 160px;
}

.stars {
  display: inline-flex;
  gap: 3px;
}

.star {
  color: #dcdfe3;
  font-size: 1.1rem;
}

.star.filled {
  color: #f39c12;
}

.rating-text {
  display: inline-block;
  color: #7f8c8d;
  font-weight: 600;
}

.comment {
  margin: 0 0 8px;
  color: #2c3e50;
  word-break: break-word;
}

.read-more {
  background: none;
  border: none;
  color: #2c3e50;
  font-weight: 700;
  cursor: pointer;
  padding: 0;
  margin-left: 6px;
}

.read-more:focus {
  outline: none;
  text-decoration: underline;
}

.rejection {
  color: #c0392b;
  margin-bottom: 8px;
  word-break: break-word;
  overflow-wrap: anywhere;
}

.card-actions,
.form-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.action-btn {
  border: none;
  border-radius: 6px;
  padding: 8px 14px;
  cursor: pointer;
  font-weight: 600;
}

.action-btn.primary {
  background: #2c3e50;
  color: #fff;
}

.action-btn.secondary {
  background: #ecf0f1;
  color: #2c3e50;
}

.action-btn.danger {
  background: #fdecea;
  color: #c0392b;
}

.edit-form {
  margin-top: 12px;
}

.edit-form label {
  display: block;
  font-weight: 600;
  margin-top: 10px;
  margin-bottom: 4px;
}

.edit-form select,
.edit-form textarea {
  width: 100%;
  padding: 8px;
  border: 1px solid #dcdfe3;
  border-radius: 6px;
  font-family: inherit;
}

.field-error {
  color: #c0392b;
  font-size: 0.85rem;
  margin-top: 4px;
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  margin-top: 24px;
}

.pagination button {
  border: none;
  padding: 8px 14px;
  border-radius: 6px;
  cursor: pointer;
  background: #ecf0f1;
}

.pagination button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

@media (max-width: 767px) {
  .my-reviews {
    padding: 16px;
  }

  .review-card {
    padding: 14px;
  }

  .card-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
    padding-right: 0;
  }

  .card-meta-row {
    flex-direction: column;
    align-items: flex-start;
    gap: 2px;
  }

  .rating-block {
    min-width: unset;
  }

  .meta-dates {
    gap: 6px;
    margin: 2px 0;
  }

  .comment {
    line-height: 1.35;
  }

  .stars {
    gap: 2px;
  }

  .card-actions,
  .form-actions {
    flex-direction: column;
    align-items: stretch;
  }
}

@media (min-width: 768px) and (max-width: 1024px) {
  .my-reviews {
    padding: 24px 32px;
  }

  .reviews-grid {
    grid-template-columns: 1fr;
  }
}

@media (min-width: 1025px) {
  /* Se fuerza una sola columna en desktop también */
  .reviews-grid {
    grid-template-columns: 1fr;
  }
}
</style>
