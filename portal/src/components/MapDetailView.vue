<template>
  <div class="map-container">
    <LMap 
      :zoom="currentZoom" 
      :center="mapCenter" 
      :options="{ zoomControl: false }" 
    >
      <LTileLayer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution="&copy; OpenStreetMap"
      />

      <LMarker :lat-lng="[lat, lon]">
        <LPopup>
          <div class="site-popup">
            <strong>{{ markerLabel }}</strong>
            <p>{{ markerDescription }}</p>
          </div>
        </LPopup>
      </LMarker>
    </LMap>
  </div>
</template>

<script setup>
import 'leaflet/dist/leaflet.css';
import { LMap, LTileLayer, LMarker, LPopup } from "@vue-leaflet/vue-leaflet";
import { ref, computed } from 'vue';

const props = defineProps({
  lat: { type: Number, required: true },
  lon: { type: Number, required: true },
  initialZoom: { type: Number, default: 12 },
  markerLabel: { type: String, default: 'Ubicación' },
  markerDescription: { type: String, default: '' },
});

// 1. Establece el centro del mapa en las coordenadas de las props
const mapCenter = computed(() => [props.lat, props.lon]);

// 2. Usa el zoom inicial de las props
const currentZoom = ref(props.initialZoom);

// NOTA: No necesitamos un onMounted especial ni setTimeout aquí, 
// ya que el contenedor siempre estará presente en el DOM cuando Vue lo monte.
</script>

<style scoped>
.map-container {
  height: 400px; /* Define una altura visible para el mapa */
  width: 100%;
  border-radius: 1rem;
  overflow: hidden;
}
/* Estilos opcionales para el popup si es necesario */
.site-popup {
  max-width: 200px;
}
</style>