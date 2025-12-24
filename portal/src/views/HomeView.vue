<template>
  <div class="content">
    <!-- Hero Section -->
    <section class="hero">
      <div class="hero-content">
        <h1 class="hero-title">Descubre la Historia de Nuestra Región</h1>
        <p class="hero-subtitle">
          Explora sitios históricos únicos y conecta con nuestro patrimonio cultural
        </p>
        <div class="search-bar">
          <input
            type="text"
            v-model="searchQuery"
            placeholder="Buscar sitios históricos..."
            @keyup.enter="searchSites"
          />
          <button @click="searchSites" class="search-button">Buscar</button>
        </div>
      </div>
    </section>

    <!-- Featured Sections -->
    <section class="featured-section">
      <h2>Mejor Calificados</h2>
      <div class="sites-grid">
        <SiteCard
          v-for="site in bestRatedSites"
          :key="site.id"
          :id="site.id"
          :imagen-url="site.image"
          :imagen-alt="site.image_alt"
          :nombre="site.name"
        :ciudad="site.city"
        :provincia="site.province"
          :mostrar-calificacion="true"
          :average-rating="site.averageRating || 0"
          @show-login-modal="$emit('show-login-modal')"
        />
      </div>
      <router-link to="/sites" class="view-more">Ver más →</router-link>
    </section>

    <section class="featured-section">
      <h2>Favoritos de la Comunidad</h2>
      <div class="sites-grid">
        <SiteCard
          v-for="site in favoriteSites"
          :key="site.id"
          :id="site.id"
          :imagen-url="site.image"
          :imagen-alt="site.image_alt"
          :nombre="site.name"
        :ciudad="site.city"
        :provincia="site.province"
          @show-login-modal="$emit('show-login-modal')"
        />
      </div>
      <router-link to="/sites" class="view-more">Ver más →</router-link>
    </section>

    <section class="featured-section">
      <h2>Agregados Recientemente</h2>
      <div class="sites-grid">
        <SiteCard
          v-for="site in recentSites"
          :key="site.id"
          :id="site.id"
          :imagen-url="site.image"
          :imagen-alt="site.image_alt"
          :nombre="site.name"
        :ciudad="site.city"
        :provincia="site.province"
          @show-login-modal="$emit('show-login-modal')"
        />
      </div>
      <router-link to="/sites" class="view-more">Ver más →</router-link>
    </section>

    <section class="featured-section">
      <h2>Más Vistos</h2>
      <div class="sites-grid">
        <SiteCard
          v-for="site in mostViewedSites"
          :key="site.id"
          :id="site.id"
          :imagen-url="site.image"
          :imagen-alt="site.image_alt"
          :nombre="site.name"
        :ciudad="site.city"
        :provincia="site.province"
          @show-login-modal="$emit('show-login-modal')"
        />
      </div>
      <router-link to="/sites" class="view-more">Ver más →</router-link>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import SiteCard from '../components/SiteCard.vue'
import imagenSitio from '@/assets/images.jpeg'

const router = useRouter()
const searchQuery = ref('')

// Featured sites data
const bestRatedSites = ref([])
const favoriteSites = ref([])
const recentSites = ref([])
const mostViewedSites = ref([])

const processSitesData = (sitesArray) => {
  if (!sitesArray || sitesArray.length === 0) {
    return [];
  }

  return sitesArray.map(site => {
    const coverImage = site.images
      ? site.images.find(img => img.is_cover)
      : null;
    let imageUrl = imagenSitio; // Fallback estático importado
    let imageAlt = site.name;  // Fallback por defecto: el nombre del sitio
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
      image: imageUrl,     // Nueva propiedad 'image'
      image_alt: imageAlt, // Nueva propiedad 'image_alt'
      averageRating: site.average_rating || 0, // Agregar el promedio de rating
    };
    delete newSite.images;
    return newSite;
  });
}

const searchSites = () => {
  if (searchQuery.value.trim()) {
    // Guardar el filtro en localStorage
    localStorage.setItem('siteFilters', JSON.stringify({
      name: searchQuery.value,
      city: "",
      province: "",
      favorites_only: false,
      tags: null,
      lat: null,
      lon: null,
      rad: null,
      order_by: null
    }));
    
    // Redirigir a la página de sitios
    router.push({ name: 'sites' });
  }
}

const fetchFeaturedSites = async () => {
  try {
    const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'https://admin-grupo17.proyecto2025.linti.unlp.edu.ar';

    console.log('🔍 Fetching from:', API_BASE_URL)
    console.log('🔍 URLs completas:', {
      bestRated: `${API_BASE_URL}/api/sites/?order_by=raing-5&per_page=3`, // Using name ordering as temporary fallback for best rated
      recent: `${API_BASE_URL}/api/sites/?order_by=latest&per_page=3`,
      mostViewed: `${API_BASE_URL}/api/sites/?order_by=most-viewed&per_page=3`,
      favorites: `${API_BASE_URL}/api/sites/?order_by=most-favorited&per_page=3`
    })

    // Fetch all sections in parallel using axios
    const [bestRatedResp, recentResp, mostViewedResp, favoritesResp] = await Promise.all([
      axios.get(`${API_BASE_URL}/api/sites/?order_by=rating-5-1&per_page=4`),
      axios.get(`${API_BASE_URL}/api/sites/?order_by=latest&per_page=4`),
      axios.get(`${API_BASE_URL}/api/sites/?order_by=most-viewed&per_page=4`),
      axios.get(`${API_BASE_URL}/api/sites/?order_by=most-favorited&per_page=4`)
    ])

    console.log('📡 Responses status:', {
      bestRated: `${bestRatedResp.status} ${bestRatedResp.statusText}`,
      recent: `${recentResp.status} ${recentResp.statusText}`,
      mostViewed: `${mostViewedResp.status} ${mostViewedResp.statusText}`,
      favorites: `${favoritesResp.status} ${favoritesResp.statusText}`
    })

    // Parse JSON responses con mejor manejo de errores
    const parseResponse = (resp, name) => {
      if (resp.status !== 200) {
        console.error(`❌ Error en ${name}:`, {
          status: resp.status,
          statusText: resp.statusText,
          content: resp.data?.substring(0, 500) || resp.data
        })
        return null
      }
      try {
        return resp.data
      } catch (e) {
        console.error(`❌ JSON parse error en ${name}:`, e)
        return null
      }
    }

    const bestRatedJson = parseResponse(bestRatedResp, 'best-rated')
    const recentJson = parseResponse(recentResp, 'recent')
    const mostViewedJson = parseResponse(mostViewedResp, 'most-viewed')
    const favoritesJson = parseResponse(favoritesResp, 'favorites')

    console.log('📦 JSON Data:', {
      bestRated: bestRatedJson,
      recent: recentJson,
      mostViewed: mostViewedJson,
      favorites: favoritesJson
    })

    // Adapt data to match SiteCard props
    // Tu API devuelve: { data: [...], meta: {...} }
    if (bestRatedJson?.data) {
      bestRatedSites.value = processSitesData(bestRatedJson.data)
    }

    if (recentJson?.data) {
      recentSites.value = processSitesData(recentJson.data)
    }

    if (mostViewedJson?.data) {
      mostViewedSites.value = processSitesData(mostViewedJson.data)
    }

    if (favoritesJson?.data) {
      favoriteSites.value = processSitesData(favoritesJson.data)
    }

    console.log('✅ Sites loaded:', {
      bestRated: bestRatedSites.value.length,
      recent: recentSites.value.length,
      mostViewed: mostViewedSites.value.length,
      favorites: favoriteSites.value.length
    }) // Debug

  } catch (error) {
    console.error('❌ Error fetching featured sites:', error)
    // Dejar arrays vacíos en caso de error
    bestRatedSites.value = []
    recentSites.value = []
    mostViewedSites.value = []
    favoriteSites.value = []
  }
}

onMounted(() => {
  fetchFeaturedSites()
})
</script>

<style src="../template/home/styles.css" scoped></style>
