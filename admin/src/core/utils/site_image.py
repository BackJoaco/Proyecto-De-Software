import os, uuid, mimetypes, time
from werkzeug.datastructures import FileStorage
from flask import current_app
from src.web.storage import storage

ALLOWED = {"image/jpeg", "image/png", "image/webp"} #formatos permitidos
MAX_BYTES = 5 * 1024 * 1024 #Tamanio maximo de imagen

_EXT_BY_MIME = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}

def ensure_bucket():
    """Asegura que el bucket de MinIO exista."""
    bucket = current_app.config["MINIO_BUCKET"]
    if not storage.client.bucket_exists(bucket):
        storage.client.make_bucket(bucket)
    return bucket

def get_content_type(fs: FileStorage) -> str:
    """Intenta determinar el Content-Type del archivo."""
    return fs.mimetype or mimetypes.guess_type(fs.filename)[0] or "application/octet-stream"

def generate_object_key(site_id: int, filename: str, mimetype_: str) -> str:
    """Genera la clave única del objeto dentro del prefijo público."""
    ext = os.path.splitext(filename)[1].lower()
    if not ext:
        ext = _EXT_BY_MIME.get(mimetype_, ".bin")
    uid = uuid.uuid4().hex[:8]
    ts = int(time.time())
    
    return f"public/sites/{site_id}/{ts}_{uid}{ext}"

def build_public_url(minio_server: str, bucket: str, object_key: str, secure: bool) -> str:
    """
    Genera la URL directa a un objeto público dado sus componentes,
    utilizando HTTPS si secure es True.
    """
    if not object_key:
        return None
        
    protocol = "https" if secure else "http"
    
    # Reconstruye la URL: [protocol]://[host:port]/[bucket]/[key]
    return f"{protocol}://minio.proyecto2025.linti.unlp.edu.ar/{bucket}/{object_key}"