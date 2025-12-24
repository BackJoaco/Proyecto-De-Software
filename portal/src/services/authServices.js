import axios from 'axios';

// La clave para almacenar el token en el navegador
const TOKEN_KEY = 'token';
// Definir la URL base de tu backend Flask (Ajustar si usas variables de entorno)
const API_BASE_URL = import.meta.env.DEV
  ? 'http://localhost:5000'
  : 'https://admin-grupo17.proyecto2025.linti.unlp.edu.ar';

/**
 * Servicio para gestionar el Token Web JSON (JWT) de la sesión.
 * Asume que el token se almacena en localStorage.
 */
export const authService = {
    /**
     * Guarda el token en el almacenamiento local.
     * @param {string} token - El token JWT recibido del backend.
     */
    saveToken(token) {
        localStorage.setItem(TOKEN_KEY, token);
    },

    /**
     * Obtiene el token del almacenamiento local.
     * @returns {string | null} El token o null si existe.
     */
    getToken() {
        return localStorage.getItem(TOKEN_KEY);
    },

    /**
     * Verifica si el usuario está autenticado (tiene un token).
     * @returns {boolean}
     */
    isLoggedIn() {
        return !!this.getToken();
    },

    /**
     * Cierra la sesión, eliminando el token. Llama al backend para limpiar la sesión si es necesario.
     */
    async logout() {
        // Opcional: Llamar al backend para invalidar el token si fuera necesario.
        try {
             await axios.post(`${API_BASE_URL}/auth/logout`);
        } catch (error) {
            console.error("Error al notificar cierre de sesión al backend:", error);
            // Continuar con el logout local incluso si falla la llamada al servidor
        }
        localStorage.removeItem(TOKEN_KEY);
    }
};

/**
 * Configura los interceptores de Axios para adjuntar el token
 * a todas las peticiones salientes a la API y manejar errores 401.
 */
export const setupAxiosInterceptors = (router) => {
    // 1. Interceptor de peticiones: Adjuntar el JWT
    axios.interceptors.request.use(
        (config) => {
            const token = authService.getToken();
            if (token) {
                // Formato estándar para tokens JWT
                config.headers.Authorization = `Bearer ${token}`;
            }
            return config;
        },
        (error) => {
            return Promise.reject(error);
        }
    );

    // 2. Interceptor de respuestas: Manejo de tokens inválidos o expirados (401)
    axios.interceptors.response.use(
        (response) => {
            return response;
        },
        (error) => {
            if (error.response && error.response.status === 401) {
                // Si el servidor dice "No Autorizado" (token expirado/inválido)
                authService.logout();
                // Redirigir al usuario a la página de inicio o login
                if (router) {
                    // Evitar bucles de redirección si ya estamos en la página de inicio
                    const currentPath = router.currentRoute.value.path;
                    if (currentPath !== '/') {
                        router.push({ path: '/' }); 
                    }
                }
            }
            return Promise.reject(error);
        }
    );
};

// Exportamos el servicio por defecto para fácil uso en componentes
export default authService;
