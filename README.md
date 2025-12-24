# Grupo17

# Portal Privado y Portal Público - Sitios Históricos

Este proyecto está desarrollado en **Python + Flask** (portal privado) y **Vue** (portal público), siguiendo el modelo **MVC**, utilizando **Jinja2** para las vistas, **Poetry** como gestor de dependencias, **SQLAlchemy** como ORM y **PostgreSQL** como base de datos.
---

## 🛠️ Portal Privado (Administración)

Este portal permite administrar:

- Sitios históricos  
- Tags  
- Reseñas  
- Usuarios  
- Roles  
- Feature flags  

---

## 📦 Requisitos previos

Antes de comenzar, asegurate de tener instalado:

- [Python 3.12.3](https://www.python.org/downloads/)
- [PostgreSQL 16](https://www.postgresql.org/download/)
- [Node](https://nodejs.org/es/download)
---

## 🚀 Instalación del Portal Privado

1. **Clonar el repositorio**

    ```bash
    git clone https://gitlab.catedras.linti.unlp.edu.ar/proyecto-2025/proyectos/grupo17/code.git
    cd admin
    ```

2. **Instalar dependencias**

    ```bash
    poetry install
    ```

3. **Activar entorno virtual**

    ```bash
    poetry shell
    ```

4. **Ejecutar aplicación**

    ```bash
    poetry run python app.py
    ```

5. **Credenciales iniciales**

    - SYSTEM_ADMIN → EMAIL: `admin@hotmail.com` | PASSWORD: `admin`  
    - EDITOR → EMAIL: `ejemplo@hotmail.com` | PASSWORD: `ejemplo`  
    - ADMIN → EMAIL: `ejemplo_admin@hotmail.com` | PASSWORD: `admin1`
    - MODERADOR → `moderador@hotmail.com` | PASSWORD: `moderador`
---

## 🌐 Portal Público

Desarrollado en **Vue**, permite la visualización y exploración de los sitios históricos.

Cuenta con las siguientes secciones principales:

- **Home**: muestra sitios más visitados, más populares (según favoritos), mejor calificados, y agregados recientemente.  
- **Listado de sitios**: permite ver todos los sitios y filtrarlos por distintos criterios.  
- **Detalle de sitio**: incluye imágenes, descripción, tags y demás información específica.

El portal público incorpora **autenticación con Google**, requerida únicamente para dejar reseñas o marcar favoritos.

---

## 🚀 Instalación del Portal Público

1. **Clonar el repositorio**

    ```bash
    git clone https://gitlab.catedras.linti.unlp.edu.ar/proyecto-2025/proyectos/grupo17/code.git
    cd public
    ```

2. **Instalar dependencias**

    ```bash
    npm install
    ```

3. **Ejecutar aplicación**

    ```bash
    npm run serve
    ```

4. **Autenticación**

    La autenticación con **Google** es requerida únicamente para dejar reseñas o marcar favoritos.

---