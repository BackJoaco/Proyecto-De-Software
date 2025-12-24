<template>
  <div class="filters-container">
    <!-- Búsqueda -->
    <div class="search-box">
      <input
        type="text"
        v-model="searchQuery"
        placeholder="Buscar por nombre o descripción..."
        @keyup.enter="applyFilters"
        class="search-input"
      />
      <button class="search-btn" @click="applyFilters">
        <i class='bx  bx-search'></i>
      </button>
    </div>
    <!-- Acordeón CSS -->
    <div class="accordion">
      <input type="checkbox" id="accordion-toggle" class="accordion-toggle" />
      <label for="accordion-toggle" class="accordion-header">
        <span>Filtros Avanzados</span>
        <span class="accordion-icon">▲</span>
      </label>

      <div class="accordion-content">
        <div class="filters-grid">
          <div class="filter-row-top">
            <input
              id="city"
              type="text"
              v-model="filtros.city"
              placeholder="Ciudad"
              class="filter-input"
            />

            <select id="province" v-model="filtros.province" class="filter-select">
              <option value="" disabled selected>Provincia</option>
              <option v-for="prov in provincias" :key="prov" :value="prov">
                {{ prov }}
              </option>
            </select>

            <button
              type="button"
              class="map-toggle-btn"
              :class="{ 'active': isMapVisible }"
              @click="isMapVisible = !isMapVisible">
              <i class='bx  bx-map'></i>
            </button>
          </div>

          <MapView
            v-if="isMapVisible"
            ref="mapViewRef"
            :initial-lat="filtros.lat"
            :initial-lon="filtros.long"
            :initial-radius="filtros.radius"
            @coordinates-updated="handleMapUpdate"
            class="filter-map-view"
          />
          
          <div class="filter-tags">
            <h4>Etiquetas</h4>
            <div class="tags-list">
              <div v-for="tag in allTags" :key="tag.id" class="tag-item">
                <input
                  type="checkbox"
                  class="tag-checkbox"
                  :id="`tag-${tag.id}`"
                  :value="tag.name"
                  v-model="filtros.tags"
                />
                <label :for="`tag-${tag.id}`" class="tag-label">
                  <TagPill :text="tag.name" />
                  <span class="tick-icon">✔</span>
                </label>
              </div>
            </div>
          </div>


          <div v-if="userIsLogged" class="filter-fav">
            <input id="fav" type="checkbox" v-model="filtros.favorites" />
            <label for="fav">Mostrar solo favoritos ⭐</label>
          </div>
        </div>
      </div>
    </div>
    <!-- Botones -->
    <div class="buttons-row">
      <button class="apply-btn" @click="applyFilters">Aplicar Filtros</button>
      <button
        v-if="hayFiltrosAplicados"
        class="clear-btn"
        @click="limpiarFiltros"
      >
        Limpiar
      </button>
    </div>
   <div class="sort-buttons">
  <button
    v-for="field in sortFields"
    :key="field.key"
    class="sort-btn"
    :class="{
      'active': sortKey === field.key,
      'desc': sortKey === field.key && !sortDirection
    }"
    @click="toggleOrden(field.key)"
  >
    <p>{{ field.label }}</p>
    <span class="arrow">▲</span>
  </button>
</div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRoute } from "vue-router";
import TagPill from './TagPill.vue';
import MapView from './MapView.vue';
import axios from 'axios';

const provincias = [
  "Buenos Aires", "Buenos Aires-GBA", "Capital Federal", "Catamarca", "Chaco",
  "Chubut", "Córdoba", "Corrientes", "Entre Ríos", "Formosa", "Jujuy",
  "La Pampa", "La Rioja", "Mendoza", "Misiones", "Neuquén", "Río Negro",
  "Salta", "San Juan", "San Luis", "Santa Cruz", "Santa Fe",
  "Santiago del Estero", "Tierra del Fuego", "Tucumán"
];

const emit = defineEmits(['apply-filters', 'clear-filters']);
const route = useRoute();

const API_BASE_URL = 'https://admin-grupo17.proyecto2025.linti.unlp.edu.ar';

const sortFields = [
  { key: 'nombre', label: 'Nombre' },
  { key: 'latest', label: 'Fecha de registro' },
  { key: 'ranking', label: 'Ranking' }
];

const mapViewRef = ref(null);
const isMapVisible = ref(false);

const getDefaultFiltros = () => ({
  city: "",
  province: "",
  tags: [],
  favorites: false,
  lat: null,
  long: null,
  radius: null
});

const searchQuery = ref("");
const filtros = ref(getDefaultFiltros());
const sortKey = ref(null);
const sortDirection = ref(true);
const allTags = ref([]);

const ORDER_MAP = {
  nombre: {
    true: "name-asc",
    false: "name-desc",
  },
  latest: {
    true: "latest",   // nuevas primero
    false: "oldest",  // viejas primero
  },
  ranking: {
    true: "rating-1-5", // mayor a menor
    false: "rating-5-1" // menor a mayor
  }
};

const hayFiltrosAplicados = computed(() => {
  return (
    searchQuery.value.trim() !== "" ||
    filtros.value.city.trim() !== "" ||
    filtros.value.province !== "" ||
    filtros.value.tags.length > 0 ||
    filtros.value.favorites ||
    filtros.value.lat !== null ||
    filtros.value.long !== null ||
    filtros.value.radius !== null ||
    sortKey.value !== null
  );
});

const userIsLogged = ref(false);

function applyFilters() {
  let order_by = null;

  if (sortKey.value) {
    order_by = ORDER_MAP[sortKey.value][sortDirection.value];
  }

  const tagsString = filtros.value.tags.length > 0
    ? filtros.value.tags.join(',')
    : null;

  // Guardar filtros en localStorage
  localStorage.setItem('siteFilters', JSON.stringify({
    name: searchQuery.value,
    city: filtros.value.city,
    province: filtros.value.province,
    favorites_only: filtros.value.favorites,
    tags: tagsString,
    lat: filtros.value.lat,
    lon: filtros.value.long,
    rad: filtros.value.radius,
    order_by,
  }));

  emit("apply-filters", {
    name: searchQuery.value,
    city: filtros.value.city,
    province: filtros.value.province,
    favorites_only: filtros.value.favorites,
    tags: tagsString,
    lat: filtros.value.lat,
    lon: filtros.value.long,
    rad: filtros.value.radius,
    order_by,
  });
}

function limpiarFiltros() {
  searchQuery.value = "";
  filtros.value = getDefaultFiltros();
  sortKey.value = null;
  sortDirection.value = true;
  if (mapViewRef.value) {
    mapViewRef.value.reset();
  }
  emit("clear-filters");
  applyFilters();
}

function toggleOrden(key) {
  if (sortKey.value === key) {
    sortDirection.value = !sortDirection.value;
  } else {
    sortKey.value = key;
    sortDirection.value = true;
  }
  applyFilters();
}

function handleMapUpdate(coordinates) {
  filtros.value.lat = coordinates.lat;
  filtros.value.long = coordinates.long;
  filtros.value.radius = coordinates.radius;
}

async function fetchTags() {
  try {
    const response = await axios.get(`${API_BASE_URL}/api/tags/`);
    allTags.value = response.data.data;
  } catch (err) {
    console.error(err.message);
  }
}

onMounted(() => {
  // Recuperar filtros de localStorage
  const savedFilters = localStorage.getItem('siteFilters');
  if (savedFilters) {
    const filters = JSON.parse(savedFilters);
    searchQuery.value = filters.name || "";
    filtros.value.city = filters.city || "";
    filtros.value.province = filters.province || "";
    filtros.value.favorites = filters.favorites_only || false;
    filtros.value.tags = filters.tags ? filters.tags.split(',') : [];
    filtros.value.lat = filters.lat || null;
    filtros.value.long = filters.lon || null;
    filtros.value.radius = filters.rad || null;

    // Normalizar order_by guardado a los keys que usa el UI (nombre, latest, ranking)
    const ob = (filters.order_by || '').toString();
    if (ob) {
      if (ob.startsWith('name')) {
        sortKey.value = 'nombre';
        sortDirection.value = ob.endsWith('-asc');
      } else if (ob === 'latest' || ob === 'oldest') {
        sortKey.value = 'latest';
        sortDirection.value = (ob === 'latest');
      } else if (ob.startsWith('rating')) {
        sortKey.value = 'ranking';
        // 'rating-1-5' -> true (ORDER_MAP[ranking][true] === 'rating-1-5')
        sortDirection.value = (ob === 'rating-1-5');
      } else {
        // Fallback: intentar parseo genérico (e.g. 'name-desc' etc.)
        const parts = ob.split('-');
        if (parts.length >= 2) {
          const base = parts[0];
          const dir = parts[parts.length - 1];
          if (base === 'name') sortKey.value = 'nombre';
          else if (base === 'rating') sortKey.value = 'ranking';
          else if (base === 'latest') sortKey.value = 'latest';
          sortDirection.value = dir === 'asc';
        }
      }
    }

    // Si hay coordenadas guardadas, mostrar el mapa y hacer que se inicialice con ellas
    if (filtros.value.lat && filtros.value.long) {
      isMapVisible.value = true;
      // Forzar re-render del mapa con los datos guardados
      setTimeout(() => {
        if (mapViewRef.value && mapViewRef.value.setCoordinates) {
          mapViewRef.value.setCoordinates({
            lat: filtros.value.lat,
            long: filtros.value.long,
            radius: filtros.value.radius
          });
        }
      }, 100);
    }
  }
  fetchTags();
  userIsLogged.value = !!localStorage.getItem('token');
  if (route.query.tags) {
    filtros.value.tags = route.query.tags.split(",");
    applyFilters();
  }
});
</script>

<style scoped>
/* Mobile-first */
.filters-container {
  background: #ffffff;
  padding: 1rem;
  border-radius: 1rem;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
  max-width: 1000px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

/* 🔍 Búsqueda */
.search-box {
  display: flex;
  width: 100%;
}
.search-input {
  transition: box-shadow 0.5s ease;
  flex: 1;
  padding: 0.5rem 1rem;
  font-size: 1rem;
  border: 1px solid #ccc;
  border-right: none;
  outline: none;
  border-radius: 0.5rem 0 0 0.5rem;
}
.search-input:focus {
  box-shadow: 0 0 10px #2c3e50;
}
.search-btn {
  transition: 0.5s ease;
  background: #4f46e5;
  color: white;
  border: 1px solid #ccc;
  padding: 0 1rem;
  border-radius: 0 0.5rem 0.5rem 0;
  cursor: pointer;
  font-size: 1.1rem;
  display: flex;
  align-items: center;
  justify-content: center;
}
.search-btn:hover {
  background-color: #4338ca;
}
.search-btn i {
  top: 100%;
}

/* 📂 Acordeón */
.accordion {
  border-radius: 10px;
  overflow: hidden;
}
.accordion-toggle {
  display: none;
}
.accordion-header {
  display: flex;
  justify-content: space-between;
  background-color: #f3f4f6;
  padding: 0.8rem 1rem;
  cursor: pointer;
  font-weight: 600;
  transition: background-color 0.3s;
}
.accordion-header:hover {
  background-color: #e5e7eb;
}
.accordion-icon {
  transition: transform 0.3s ease;
}

/* contenido colapsable */
.accordion-content {
  max-height: 0;
  overflow: hidden;
  transition:all 0.35s ease;
  background: #fafafa;
}
/* cuando está abierto */
.accordion-toggle:checked ~ .accordion-header .accordion-icon {
  transform: rotate(180deg);
}
.accordion-toggle:checked ~ .accordion-content {
  max-height: 1500px;
  padding: 1rem;
}

/* filtros internos */
/* Filtro de busqueda por ciudad y selector de provincia */
.filters-grid {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  width: 100%;
}
.filter-row-top {
  display: flex;
  flex-direction: column; /* Input, Select y Botón se apilan */
  gap: 0.5rem;
}
.map-toggle-btn {
  width: 100%;
  height: 44px;
  padding: 0;
  border: 1px solid #ccc;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  background-color: #fff;
  transition: all 0.2s ease;
}
.map-toggle-btn:hover {
  background-color: #f0f0f0;
}
.map-toggle-btn.active {
  background-color: #3B82F6;
  color: white;
  border-color: #3B82F6;
}
.filter-input,
.filter-select {
  padding: 0.5rem 0.8rem;
  border: 1px solid #ccc;
  border-radius: 10px;
  outline: none;
}
.filter-input:focus,
.filter-select:focus {
  border-color: #4f46e5;
}
/* Filtro de tags */
.filter-tags h4 {
  font-weight: 600;
  margin-bottom: 0.4rem;
}
.tags-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  max-height: 400px;
  overflow-y: auto;
}
.tag-item {
  display: inline-block;
  margin: 4px;
}
.tag-checkbox {
  display: none;
}
.tag-label {
  position: relative;
  cursor: pointer;
  display: block;
}
.tick-icon {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);

  font-size: 1.2rem;
  color: #00c43e;
  text-shadow: 2px 0 #fff, -2px 0 #fff, 0 2px #fff, 0 -2px #fff,
               1px 1px #fff, -1px -1px #fff, 1px -1px #fff, -1px 1px #fff;
  font-weight: bold;

  opacity: 0;
  transition: opacity 0.2s ease;
}
.tag-checkbox:checked + .tag-label .tick-icon {
  opacity: 1;
}
/* Filtro de favoritos */
.filter-fav {
  display: flex;
  align-items: center;
  margin: 0 auto;
  gap: 0.4rem;
}

/* 🧩 Botones */
.buttons-row {
  display: flex;
  gap: 0.5rem;
}
.apply-btn {
  flex: 1;
  background: #22c55e;
  color: white;
  border: none;
  padding: 0.8rem 1rem;
  border-radius: 10px;
  cursor: pointer;
  font-weight: 600;
  transition: background-color 0.2s;
}
.apply-btn:hover {
  background-color: #16a34a;
}
.clear-btn {
  flex: 1;
  background: #ef4444;
  color: white;
  border: none;
  padding: 0.8rem 1rem;
  border-radius: 10px;
  cursor: pointer;
  font-weight: 600;
  transition: background-color 0.2s;
}
.clear-btn:hover {
  background-color: #dc2626;
}

/* Estilos de botones de ordenamiento */
.sort-buttons {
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
.sort-btn.active {
  border-color: #3B82F6;
  background-color: rgba(59, 130, 246, 0.1);
}

/* Flecha */
.sort-btn .arrow {
  display: inline-block;
  font-size: 0.8rem;
  transition: transform 0.3s ease;
}

/* Rotar flecha si es descendente Y está activo */
.sort-btn.desc .arrow {
  transform: rotate(180deg);
}



/* ---------------------------------------------------------------------------------------------------

/* 💻 Desktop */
@media (min-width: 768px) {
  .filters-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 15px; /* Un poco más de espacio */
  }
  .filter-row-top {
    display: flex;
    flex-direction: row; /* Se ponen en línea */
    align-items: center;
    gap: 10px;
  }

  /* Solo sobreescribimos lo que cambia */
  .map-toggle-btn {
    flex-shrink: 0;
    width: 44px; /* Vuelve a ser cuadrado */
  }

  .filter-row-top .filter-input,
  .filter-row-top .filter-select {
    flex: 1; /* Hacemos que crezcan */
  }
  /* abierto por defecto */
  /* .accordion-toggle {
    display: none;
  }
  .accordion-header {
    cursor: default;
  }
  .accordion-header:hover {
    background-color: #f3f4f6;
  }
  .accordion-content {
    max-height: none;
    padding: 1rem;
  }
  .accordion-icon {
    display: none;
  } */
  .sort-buttons {
    flex-direction: column;
  }
  .sort-buttons {
    display: flex;
    flex-direction: row;
    justify-content: center;
    gap: 1rem;
  }
  .sort-btn {
     margin: 0;
  }
}
</style>
