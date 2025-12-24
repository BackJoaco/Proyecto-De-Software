<template>
  <div style="height: 300px; width: 100%; border-radius: 1rem; overflow: hidden;">
    <LMap
      ref="map"
      :zoom="zoom"
      :center="center"
      @click="onMapClick"
    >
      <LTileLayer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution="&copy; OpenStreetMap"
      />

      <LMarker v-if="marker" :lat-lng="marker" />

      <LCircle
        v-if="marker"
        :lat-lng="marker"
        :radius="radiusInMeters"
        color="#3B82F6"
        fill-color="#3B82F6"
        :fill-opacity="0.2"
      />

      <LControl position="topright" v-if="marker">
        <div class="radius-control-container">
          <input
            type="range"
            min="5"
            max="100"
            step="5"
            v-model.number="radiusInKm"
            class="radius-slider"
          />
          <span>{{ radiusInKm }} km</span>
        </div>
      </LControl>
    </LMap>
  </div>
</template>

<script setup>
// 1. Importa LCircle y LControl
import "leaflet/dist/leaflet.css";
import { LMap, LTileLayer, LMarker, LCircle, LControl } from "@vue-leaflet/vue-leaflet";
import { ref, computed, watchEffect, defineExpose, onMounted } from 'vue';

const emit = defineEmits(['coordinates-updated']);

const props = defineProps({
  initialLat: { type: Number, default: null },
  initialLon: { type: Number, default: null },
  initialRadius: { type: Number, default: null }
});

const zoom = ref(10);
const center = ref([-34.921, -57.954]); // La Plata
const marker = ref(null);
const radiusInKm = ref(50); // Valor inicial del slider

const radiusInMeters = computed(() => radiusInKm.value * 1000);

// 3. Cuando se hace clic en el mapa, solo ponemos el marcador
function onMapClick(e) {
  marker.value = [e.latlng.lat, e.latlng.lng];
}

// 4. Usamos watchEffect para reaccionar a CUALQUIER cambio
watchEffect(() => {
  // Solo emitir si ya hay un marcador puesto
  if (marker.value) {
    emit('coordinates-updated', {
      lat: marker.value[0],
      long: marker.value[1],
      radius: radiusInKm.value // Emitimos el valor en KM
    });
  }
});

// Resetear marcador
function reset() {
  marker.value = null;
  radiusInKm.value = 50;
}

// Establecer coordenadas guardadas
const setCoordinates = (coords) => {
  if (coords.lat && coords.long) {
    marker.value = [coords.lat, coords.long];
    if (coords.radius) {
      radiusInKm.value = coords.radius;
    }
  }
};

// Exponer ambos métodos en un único defineExpose
defineExpose({ reset, setCoordinates });

onMounted(() => {
  // Inicializar con props si existen
  if (props.initialLat && props.initialLon) {
    marker.value = [props.initialLat, props.initialLon];
    if (props.initialRadius) {
      radiusInKm.value = props.initialRadius;
    }
  }
});
</script>

<style>
/* Usamos <style> (global) porque LControl
  crea el div FUERA del <style scoped>
*/
.radius-control-container {
  background: white;
  padding: 1rem;
  border-radius: 8px;
  box-shadow: 0 1px 5px rgba(0, 0, 0, 0.3);
  display: flex;
  flex-direction: column; /* Apila el slider y el texto */
  align-items: center;
  gap: 0.5rem;
  width: 150px;
}
.radius-slider {
  width: 100%;
  accent-color: #3B82F6;
}
.radius-control-container span {
  font-size: 0.9rem;
  font-weight: 600;
  color: #333;
}
</style>

