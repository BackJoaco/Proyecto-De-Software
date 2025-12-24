<template>
  <section class="sitios">
    <h1>Listado de sitios históricos</h1>
    <SiteFilters @apply-filters="handleFiltersUpdate"/>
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
import SiteFilters from '@/components/SiteFilters.vue'
import SiteCard from '@/components/SiteCard.vue'
import { ref, onMounted, onUnmounted } from 'vue'
import axios from 'axios'
import imagenSitio from "@/assets/images.jpeg"

// --- Constantes y Configuración ---
const perPage = 5
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'https://admin-grupo17.proyecto2025.linti.unlp.edu.ar';

// --- Estado del Componente ---
const sites = ref([])
const loading = ref(false)
const error = ref(null)
const trigger = ref(null) // Elemento para el IntersectionObserver
let observer = null

// --- Estado de Paginación ---
const currentPage = ref(1)
const hayMas = ref(true)

// --- Estado de Filtros y Orden ---
const currentFilters = ref({}) // Almacena los filtros para la API
const sortDirectionAsc = ref(true) // Almacena el orden LOCAL

// ----------------------------------------------------------------
// --- Funciones de Utilidad ---
// ----------------------------------------------------------------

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

// ----------------------------------------------------------------
// --- Lógica Principal (API y Filtros) ---
// ----------------------------------------------------------------
async function loadMoreSites() {
  if (!hayMas.value || loading.value) {
    return
  }
  loading.value = true
  error.value = null
  try {
    const base = API_BASE_URL.replace(/\/$/, '');
    const url = `${base}/api/sites/?page=${currentPage.value}&per_page=${perPage}`;
    const response = await axios.get(url, { params: currentFilters.value });

    const processedSites = processSitesData(response.data.data);
    sites.value.push(...processedSites);
    const { total } = response.data.meta
    if (sites.value.length >= total) {
      hayMas.value = false
    }
    currentPage.value++
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

function handleFiltersUpdate(newFilters) {
  // 1. Guardamos la dirección de orden local
  sortDirectionAsc.value = newFilters.sortAsc
  // 2. Creo los parámetros limpios para la API
  const apiParams = { ...newFilters }
  delete apiParams.sortAsc
  currentFilters.value = apiParams
  sites.value = []
  currentPage.value = 1
  hayMas.value = true
  error.value = null
  loadMoreSites()
}

// ----------------------------------------------------------------
// --- Hooks de Ciclo de Vida ---
// ----------------------------------------------------------------

onMounted(() => {
  // Recuperar filtros de localStorage
  const savedFilters = localStorage.getItem('siteFilters');
  if (savedFilters) {
    currentFilters.value = JSON.parse(savedFilters);
  }
  loadMoreSites();
  observer = new IntersectionObserver(
    ([entry]) => {
      if (entry && entry.isIntersecting && !loading.value) {
        loadMoreSites();
      }
    },
    {
      root: null,
      threshold: 0.5,
    },
  );
  if (trigger.value) {
    observer.observe(trigger.value);
  }
})

onUnmounted(() => {
  if (observer) {
    observer.disconnect()
  }
})
</script>

<style scoped>
.sitios {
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

@media (min-width: 768px) {
  .sitios-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (min-width: 1024px) {
  .sitios-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

.scroll-trigger {
  height: 100px;
  text-align: center;
  font-style: italic;
  color: #888;
}
</style>
