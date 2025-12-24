<template>
  <div class="card" @click="handleCardClick">
    <img :src="imagenUrl" :alt="imagenAlt" class="card-image" />

    <div class="card-content">
      <h3 class="card-title">{{ nombre }}</h3>

      <p class="card-location">{{ ciudad }}, {{ provincia }}</p>

      <p v-if="mostrarEstado" class="card-conservation">
        Conservación: <strong>{{ estadoConservacion }}</strong>
      </p>

      <div v-if="mostrarCalificacion" class="stars-container">
        <span v-for="n in 5" :key="n" :class="['star', { filled: n <= Math.round(averageRating) }]">★
        </span>

        <span class="rating-value">
          {{ Math.round(averageRating) }}/5
        </span>
      </div>

      <div v-if="mostrarTags" class="card-tags">
        <TagPill v-for="tag in tags.slice(0, 5)" :key="tag" :text="tag" />
      </div>

      <!-- <div class="card-actions">
        <button @click.stop="handleFavorite" class="action-btn favorite-btn">
          ❤️ Favorito
        </button>
        <button @click.stop="handleReview" class="action-btn review-btn">
          ⭐ Reseñar
        </button>
      </div> -->
    </div>
  </div>
</template>

<script setup>
import { defineProps } from 'vue'
import { useRouter } from 'vue-router'
import TagPill from './TagPill.vue';

const router = useRouter()

const props = defineProps({
  id: {
    type: Number,
    required: true,
  },
  imagenUrl: {
    type: String,
    required: true,
  },
  imagenAlt: {
    type: String,
    required: true,
  },
  nombre: {
    type: String,
    required: true,
  },
  ciudad: {
    type: String,
    required: true,
  },
  provincia: {
    type: String,
    required: true,
  },
  estadoConservacion: {
    type: String,
    default: 'Desconocido',
  },
  tags: {
    type: Array,
    default: () => [],
  },
  mostrarEstado: {
    type: Boolean,
    default: false,
  },
  mostrarCalificacion: {
    type: Boolean,
    default: false,
  },
  mostrarTags: {
    type: Boolean,
    default: false,
  },
  averageRating: {
    type: Number,
    default: 0,
  },
})
const handleCardClick = () => {
  router.push(`/sites/${props.id}`)
}

// const handleFavorite = () => {
//   if (!isLoggedIn()) {
//     emit('show-login-modal')
//   } else {
//     // Lógica para agregar a favoritos
//     console.log('Agregar a favoritos:', props.nombre)
//   }
// }

// const handleReview = () => {
//   if (!isLoggedIn()) {
//     emit('show-login-modal')
//   } else {
//     // Lógica para reseñar
//     console.log('Reseñar:', props.nombre)
//   }
// }

// const isLoggedIn = () => {
//   return !!localStorage.getItem('token')
// }
</script>

<style scoped>
.card {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
  width: 100%;
  max-width: 300px;
  margin: 0 auto;
  margin-bottom: 16px;
}

.card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.card-image {
  width: 100%;
  height: 200px;
  object-fit: cover;
}

.card-content {
  padding: 15px;
}

.card-title {
  margin-top: 0;
  margin-bottom: 5px;
  font-size: 1.25em;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-location {
  font-size: 0.9em;
  color: #666;
  margin-bottom: 10px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-conservation {
  font-size: 0.85em;
  color: #555;
  margin-bottom: 8px;
}

.stars-container {
  display: flex;
  align-items: center;
  gap: 5px;
  margin-bottom: 10px;
  font-size: 1.1em;
  color: #ccc;
}

.star {
  cursor: default;
}

.star.filled {
  color: #ffc107;
}

.rating-value {
  font-size: 0.9em;
  color: #666;
  margin-left: 5px;
}

.card-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}

/* Responsive adjustments for SiteCard */
@media (max-width: 767px) {
  .card {
    max-width: 100%;
    margin-bottom: 12px;
  }

  .card-image {
    height: 180px;
  }

  .card-content {
    padding: 12px;
  }

  .card-title {
    font-size: 1.1em;
  }

  .card-location {
    font-size: 0.85em;
  }

  .stars-container {
    font-size: 1em;
  }

  .rating-value {
    font-size: 0.8em;
  }
}

@media (max-width: 480px) {
  .card-image {
    height: 160px;
  }

  .card-content {
    padding: 10px;
  }

  .card-title {
    font-size: 1em;
  }

  .card-location {
    font-size: 0.8em;
  }

  .card-conservation {
    font-size: 0.8em;
  }

  .stars-container {
    font-size: 0.9em;
  }
}
</style>
