# src/core/repositories/site_image_repository.py

import os
from contextlib import suppress
from werkzeug.datastructures import FileStorage
from src.core.database import db
from src.core.models.site_image import SiteImage
from src.core.utils.site_image import (
    ALLOWED, MAX_BYTES, ensure_bucket, get_content_type, generate_object_key, build_public_url
)
from src.web.storage import storage
from flask import current_app # Necesario para acceder a la configuración del servidor

def upload_images(site_id: int, files: list[FileStorage], titles: list[str], descs: list[str], **kwargs):
    """
    Sube imágenes a un sitio histórico, validando formato y tamaño.

    - Se permiten hasta 10 imágenes por sitio.
    - Solo se aceptan formatos válidos definidos en `ALLOWED` (por ejemplo: JPG, PNG, WEBP).
    - Cada imagen debe pesar como máximo 5 MB.
    - Las imágenes que no cumplan con los requisitos se omiten y se reportan en la lista `skipped`.

    Args:
        site_id (int): ID del sitio histórico al que se asocian las imágenes.
        files (list[FileStorage]): Archivos de imagen enviados desde el formulario.
        titles (list[str]): Títulos o textos alternativos asociados a cada imagen.
        descs (list[str]): Descripciones opcionales de cada imagen.
        **kwargs: Parámetros adicionales opcionales (actualmente no usados).

    Returns:
        tuple[list[SiteImage], list[str]]:
            - Una lista con las imágenes subidas exitosamente (`SiteImage`).
            - Una lista con mensajes de las imágenes omitidas (por formato o tamaño).

    Raises:
        ValueError: Si se supera el límite de 10 imágenes o si ocurre un error en la subida.
    """
    bucket = ensure_bucket()
    real_files = [f for f in files if f and getattr(f, "filename", "")]
    count = db.session.query(SiteImage).filter_by(site_id=site_id).count()
    if count + len(real_files) > 10:
        raise ValueError("Límite de 10 imágenes por sitio.")

    uploaded_keys = []
    new_images = []
    skipped = []  # imágenes rechazadas
    try:
        for i, fs in enumerate(real_files):
            ct = get_content_type(fs)
            name = fs.filename or "(sin nombre)"
            # Validar tipo
            if ct not in ALLOWED:
                skipped.append(f"{name}: formato no permitido")
                continue
            # Validar tamaño
            fs.stream.seek(0, os.SEEK_END)
            size = fs.stream.tell()
            fs.stream.seek(0)

            if size > MAX_BYTES:
                mb = size / (1024 * 1024)
                skipped.append(f"{name}: {mb:.2f} MB (supera 5 MB)")
                continue
            # Generar key y subir
            key = generate_object_key(site_id, fs.filename, ct)
            storage.client.put_object(bucket, key, fs.stream, size, content_type=ct)
            uploaded_keys.append(key)
            # Guardar en la BD
            img = SiteImage(
                site_id=site_id,
                object_key=key,
                title_alt=(titles[i] if i < len(titles) else "").strip() or "Imagen",
                description=(descs[i] if i < len(descs) else "").strip() or None,
                sort_order=count + i,
            )
            db.session.add(img)
            new_images.append(img)
        db.session.commit()
        return new_images, skipped

    except Exception as e:
        db.session.rollback()
        for key in uploaded_keys:
            with suppress(Exception):
                storage.client.remove_object(bucket, key)
        raise ValueError(f"Fallo en la subida: {e}")

def populate_image_urls(site):
    """
    Completa las URLs públicas de las imágenes de un sitio histórico.

    Usa la configuración de MinIO definida en la aplicación (`URL a minIO de la catedra`, `MINIO_BUCKET`, `MINIO_SECURE`)
    para construir y asignar una URL pública (`public_url`) a cada imagen asociada al sitio.

    Args:
        site: Objeto del sitio histórico (con relación `images` cargada).

    Returns:
        site: El mismo objeto `site`, pero con el atributo `public_url` agregado en cada imagen.

    Ejemplo:
        >>> site = populate_image_urls(site)
        >>> site.images[0].public_url
        'https://minio-server/bucket/path/to/image.jpg'
    """
    cfg = current_app.config
    server = cfg["MINIO_SERVER"]
    bucket = cfg["MINIO_BUCKET"]
    secure = cfg.get("MINIO_SECURE", False)
    for img in site.images:
        img.public_url = build_public_url(server, bucket, img.object_key, secure)
    return site

def set_cover(site_id: int, image_id: int):
    """
    Marca una imagen como portada (is_cover=True) para un sitio histórico.

    Desmarca cualquier otra imagen que estuviera como portada antes.

    Args:
        site_id (int): ID del sitio histórico.
        image_id (int): ID de la imagen que se desea establecer como portada.

    Raises:
        ValueError: Si la imagen no pertenece al sitio o no existe.
    """
    # Quitar la portada anterior, si existe
    db.session.query(SiteImage).filter_by(site_id=site_id, is_cover=True).update({"is_cover": False})
    
    # Buscar la nueva imagen a marcar
    img = db.session.query(SiteImage).filter_by(id=image_id, site_id=site_id).first()
    if not img:
        raise ValueError("Imagen no encontrada.")
    img.is_cover = True
    db.session.commit()

def reorder(site_id: int, ordered_ids: list[int]):
    imgs = db.session.query(SiteImage).filter_by(site_id=site_id).all()
    pos = {img_id: i for i, img_id in enumerate(ordered_ids)}
    for img in imgs:
        if img.id in pos:
            img.sort_order = pos[img.id]
    db.session.commit()

def delete_image(site_id: int, image_id: int):
    """
    Elimina una imagen asociada a un sitio histórico.

    - Verifica que la imagen pertenezca al sitio indicado.
    - No permite eliminar la imagen marcada como portada.
    - Elimina el objeto del bucket (MinIO) y su registro en la base de datos.

    Args:
        site_id (int): ID del sitio histórico.
        image_id (int): ID de la imagen a eliminar.

    Returns:
        bool: True si la imagen fue eliminada correctamente, False si no existe.

    Raises:
        ValueError: Si se intenta eliminar una imagen de portada.
    """
    
    # Valido que la imagen exista
    img = db.session.query(SiteImage).filter_by(id=image_id, site_id=site_id).first()
    if not img:
        return False
    if img.is_cover:
        raise ValueError("No se puede eliminar la portada. Cambiá la portada primero.")
    
    bucket = ensure_bucket()
    with suppress(Exception):
        storage.client.remove_object(bucket, img.object_key)
        
    db.session.delete(img)
    db.session.commit()
    return True