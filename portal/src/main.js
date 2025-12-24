import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import './assets/styles.css'
import { setupAxiosInterceptors } from './services/authServices'
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';

import iconUrl from 'leaflet/dist/images/marker-icon.png';
import iconRetinaUrl from 'leaflet/dist/images/marker-icon-2x.png';
import shadowUrl from 'leaflet/dist/images/marker-shadow.png';

delete L.Icon.Default.prototype._getIconUrl;

L.Icon.Default.mergeOptions({
  iconUrl: iconUrl,
  iconRetinaUrl: iconRetinaUrl,
  shadowUrl: shadowUrl,
});

const app = createApp(App)

app.use(router)

// Configurar interceptores de Axios
setupAxiosInterceptors(router)

app.mount('#app')
