<template>
  <section class="favorite-sites">
    <h1>Listado de sitios históricos favoritos</h1>
    <div class="sort">
      <button class="sort-btn" @click="toggleOrder()">
        <p>Orden por fecha</p>
        <span class="arrow" :class="{ 'rotated': !isAscending }">▲</span>
      </button>
    </div>
    <div class="sitios-grid">
      <SiteCard
        v-for="site in sites"
        :key="site.id"
        :id="site.id"
        :imagen-url="site.image"
        :imagen-alt="site.image_alt"
        :nombre="site.name"
        :ciudad="site.city"
        :provincia="site.province"
        :estado-conservacion="site.state_of_conservation"
        :tags="site.tags"
        :mostrar-estado="true"
        :mostrar-tags="true"
        :mostrar-calificacion="true"
        :averageRating="site.average_rating"
        @show-login-modal="$emit('show-login-modal')"
      />
    </div>
    <div ref="trigger" class="scroll-trigger">
      <span v-if="loading">Cargando...</span>
      <span v-if="!hayMas">No hay más sitios para mostrar.</span>
    </div>
  </section>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import SiteCard from '@/components/SiteCard.vue';
import imagenSitio from "@/assets/images.jpeg"
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'https://admin-grupo17.proyecto2025.linti.unlp.edu.ar';
const sites = ref([])
const loading = ref(false)
const error = ref(null)
const trigger = ref(null) // Elemento para el IntersectionObserver
const isAscending = ref(true);
let observer = null

// --- Estado de Paginación ---
const currentPage = ref(1)
const hayMas = ref(true)

function processSitesData(sitesArray) {
  if (!sitesArray || sitesArray.length === 0) {
    return [];
  }
  return sitesArray.map(site => {
    const coverImage = site.images
      ? site.images.find(img => img.is_cover)
      : null;
    let imageUrl = imagenSitio;
    let imageAlt = site.name;
    if (coverImage) {
      imageUrl = coverImage.url;
      imageAlt = coverImage.title_alt || site.name;
    }
    else if (site.images && site.images.length > 0) {
      imageUrl = site.images[0].url;
      imageAlt = site.images[0].title_alt || site.name;
    }
    const newSite = {
      ...site,
      image: imageUrl,
      image_alt: imageAlt,
    };
    delete newSite.images;
    return newSite;
  });
}

function toggleOrder() {
  sites.value.reverse();
  isAscending.value = !isAscending.value;
}

async function loadMoreSites() {
  if (!hayMas.value || loading.value) {
    return
  }
  loading.value = true
  error.value = null
  const base = API_BASE_URL.replace(/\/$/, '');
  const url = `${base}/api/me/favorites`;
  try {
    const response = await axios.get (url);
    const processedSites = processSitesData(response.data.data);
    sites.value.push(...processedSites);
    const { total } = response.data.meta
    if (sites.value.length >= total) {
      hayMas.value = false
    }
    currentPage.value++
  } catch(err) {
    error.value = err.message
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  loadMoreSites()
  observer = new IntersectionObserver(
    ([entry]) => {
      if (entry && entry.isIntersecting && !loading.value) {
        loadMoreSites()
      }
    },
    {
      root: null,
      threshold: 0.5,
    },
  )
  if (trigger.value) {
    observer.observe(trigger.value)
  }
})

onUnmounted(() => {
  if (observer) {
    observer.disconnect()
  }
})
</script>
<style scoped>
.favorite-sites {
  padding: 2rem;
  text-align: center;
  max-width: 1200px;
  margin: 0 auto;
}
h1 {
  font-size: 2rem;
}

.sitios-grid {
  display: grid;
  place-items: center;
  gap: 20px;
  padding: 20px 0;
  grid-template-columns: 1fr;
}
.scroll-trigger {
  height: 100px;
  text-align: center;
  font-style: italic;
  color: #888;
}
.sort {
  display: block;
  gap: 0.5rem;
  margin: 0 auto;
}
.sort-btn {
  display: flex;
  min-width: auto;
  white-space: nowrap;
  align-items: center;
  justify-content: center;
  gap: 0.3rem;
  padding: 0.6rem 0.8rem;
  background-color: transparent;
  border-radius: 1rem;
  border: none;
  cursor: pointer;
  font-size: 0.9rem;
  font-weight: 500;
  margin: 0 auto;
  min-width: 120px; /* Ancho mínimo para que no se aplasten demasiado */
  border: 2px solid transparent;
  transition: all 0.3s ease;
}
.arrow {
  display: inline-block;
  font-size: 0.8rem;
  transition: transform 0.3s ease;
}

.rotated {
  transform: rotate(180deg);
}
@media (min-width: 768px) {
  .sitios-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (min-width: 1024px) {
  .sitios-grid {
    grid-template-columns: repeat(4, 1fr);
  }
}
</style>
