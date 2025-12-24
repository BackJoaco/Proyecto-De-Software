import { ref } from 'vue'

// (Importa la imagen genérica si la sigues usando para simulación o fallback)
import imagenSitio from "@/assets/images.jpeg"

// --- ESTADO GLOBAL (SINGLETON) ---
// Se definen fuera de la función para que sean compartidos
// entre el Sidebar y la página de Sitios.

// El estado de los filtros
const filtros = ref({
  city: '',
  province: '',
  tags: [], // Para el multiselect
  favorites: false, // Checkbox (Nota: la API no parece tener este filtro)
  order_by: 'latest',
  page: 1,
  per_page: 5
});

const sitios = ref([]);
const loading = ref(false);
const hayMas = ref(true); 

// Usar backend directo para obtener sitios
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'https://grupo17.proyecto2025.linti.unlp.edu.ar';

// Llama a la API  y adapta los campos a los requeridos por SiteCard
const fetchSitiosDesdeAPI = async (params) => {
  const query = new URLSearchParams();
  // Solo incluir filtros con valor
  if (params.name) query.set('name', params.name);
  if (params.description) query.set('description', params.description);
  if (params.city) query.set('city', params.city);
  if (params.province) query.set('province', params.province);
  if (params.tags) query.set('tags', params.tags);
  if (params.order_by) query.set('order_by', params.order_by);
  query.set('page', String(params.page || 1));
  query.set('per_page', String(params.per_page || 5));

  const base = API_BASE_URL.replace(/\/$/, '');
  const url = `${base}/api/sites/?${query.toString()}`;
  const resp = await fetch(url);
  if (!resp.ok) {
    throw new Error(`Error al obtener sitios: ${resp.status}`);
  }
  const json = await resp.json();
  const items = Array.isArray(json?.data) ? json.data : [];

  // Adaptación de campos de la API -> props esperadas por SiteCard
  const adaptados = items.map((item) => ({
    id: item.id,
    nombre: item.name,
    ciudad: item.city || '',
    provincia: item.province || '',
    conservacion: item.state_of_conservation || 'Desconocido',
    imagen: imagenSitio, // Placeholder hasta que haya imagen en API
    tags: Array.isArray(item.tags) ? item.tags : [],
  }));

  const meta = json?.meta || {};
  return { items: adaptados, meta };
};

export function useSitios() {

  const cargarMasSitios = async () => {
    if (loading.value || !hayMas.value) return;

    loading.value = true;
    try {
      const { items: nuevosSitios, meta } = await fetchSitiosDesdeAPI(filtros.value);
      if (nuevosSitios.length > 0) {
        sitios.value.push(...nuevosSitios);
        filtros.value.page++;
        // Determinar si hay más páginas según meta o cantidad recibida
        const total = Number(meta?.total ?? NaN);
        const page = filtros.value.page - 1; // ya incrementamos
        const perPage = filtros.value.per_page;
        if (!Number.isNaN(total)) {
          if (page * perPage >= total) {
            hayMas.value = false;
          }
        } else if (nuevosSitios.length < perPage) {
          hayMas.value = false;
        }
      } else {
        hayMas.value = false;
      }
    } catch (e) {
      console.error(e);
      // En caso de error, evitar loops de carga
      hayMas.value = false;
    }
    loading.value = false;
  };

  const aplicarFiltros = () => {
    sitios.value = [] // Vacía la lista actual
    filtros.value.page = 1 // Resetea a la página 1
    hayMas.value = true // Asume que hay nuevos resultados
    cargarMasSitios() // Llama a la carga
  }

  // Expone todo lo que los componentes (Sidebar y Sitios) necesitan
  return {
    sitios,
    loading,
    hayMas,
    filtros,
    cargarMasSitios,
    aplicarFiltros
  };
}
