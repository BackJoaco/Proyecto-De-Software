from src.core.database import db
from src.core.models.user import User
from src.core.models.site import Site
from src.core.models.public_user import UsuarioPublico
from src.core.repositories.site_image_repository import populate_image_urls
from datetime import datetime

def list_users():
    """Devuelve todos los usuarios sin filtros."""
    return db.session.query(User).all()

def create_user(email, alias, password, role_id=None, enabled=True, system_admin=False):
    """Crea un usuario estándar con los datos recibidos y lo persiste."""
    new_user = User(
        email=email,
        alias=alias,
        password=password,
        role_id=role_id,
        enabled=enabled,
        system_admin=system_admin
    )
    db.session.add(new_user)
    db.session.commit()
    return new_user

def create_user_admin(user):
    """Persiste un usuario ya construido (usado en seeds/admin)."""
    db.session.add(user)
    db.session.commit()
    return user

def delete_user(user_id):
    """Elimina el usuario indicado y devuelve True si existía."""
    user = db.session.get(User, user_id)
    if user:
        db.session.delete(user)
        db.session.commit()
        return True
    return False


def update_user(user_id, email=None, alias=None, role_id=None):
    """Actualiza email, alias y/o rol del usuario retornando la instancia."""
    user = db.session.get(User, user_id)
    if not user:
        return None
    if email is not None:
        user.email = email
    if alias is not None:
        user.alias = alias
    if role_id is not None:
        user.role_id = role_id
    db.session.commit()
    return user

def get_user_by_alias(alias):
    """Busca un usuario por alias exacto."""
    return db.session.query(User).filter_by(alias=alias).first()

def get_user_by_email(email):
    """Obtiene un usuario por su email."""
    return db.session.query(User).filter_by(email=email).first()

def get_active_users():
    """Lista usuarios con estado habilitado."""
    return db.session.query(User).filter_by(enabled=True).all()

def get_user_by_role(role_id):
    """Retorna los usuarios que pertenecen al rol dado."""
    return db.session.query(User).filter_by(role_id=role_id).all()

def get_user_by_id(user_id):
    """Devuelve la entidad del usuario por ID."""
    return db.session.query(User).filter_by(id=user_id).first()

def toggle_user_enabled(user_id):
    """Invierte el flag enabled de un usuario y devuelve el nuevo estado."""
    user = get_user_by_id(user_id)
    user.enabled = not user.enabled
    db.session.commit()
    return user.enabled


def search_users(email=None, is_active=None, role_id=None, direction="desc", page=1, per_page=25):
    """Busca y lista usuarios aplicando filtros, ordenamiento y paginación """
    direction = (direction or "desc").lower()
    direction = direction if direction in {"asc", "desc"} else "desc"

    try:
        page = int(page)
    except (TypeError, ValueError):
        page = 1
    page = max(page, 1)

    try:
        per_page = int(per_page)
    except (TypeError, ValueError):
        per_page = 25
    per_page = max(per_page, 1)

    query = db.session.query(User)

    if email:
        like_pattern = f"%{email.strip()}%"
        query = query.filter(User.email.ilike(like_pattern))

    if is_active is not None:
        query = query.filter(User.enabled == is_active)

    if role_id is not None:
        query = query.filter(User.role_id == role_id)

    total_items = query.count()

    order_column = User.inserted_at
    if direction == "asc":
        query = query.order_by(order_column.asc())
    else:
        query = query.order_by(order_column.desc())

    items = query.offset((page - 1) * per_page).limit(per_page).all()
    return items, total_items

def add_favorite_site(public_user_id, site_id):
    """Agrega un sitio a los favoritos del usuario si ambos existen."""
    public_user = db.session.get(UsuarioPublico, public_user_id)
    site = db.session.get(Site, site_id)

    if not public_user or not site:
        return None
    
    if site in public_user.favorite_sites:
        return public_user
    
    public_user.favorite_sites.append(site)
    db.session.commit()

    return public_user

def delete_favorite_site(user_id,site_id):
    """Quita un sitio de los favoritos del usuario cuando corresponde."""
    public_user= db.session.get(UsuarioPublico, user_id)
    site= db.session.get(Site, site_id)

    if not public_user or not site: 
        return None
    
    if site not in public_user.favorite_sites:
        return public_user
    
    public_user.favorite_sites.remove(site)
    db.session.commit()

    return public_user

def get_user_favorites(public_user_id, page=1, per_page=10):
    """Obtiene los sitios favoritos del usuario paginados."""
    public_user= db.session.get(UsuarioPublico, public_user_id)
    if not public_user:
        return None
    
    try:
        page= int(page)
    except (TypeError, ValueError):
        page=1
    page=max(page,1)

    try:
        per_page= int(per_page)
    except (TypeError, ValueError):
        per_page=10
    per_page=max(per_page,1)

    total = db.session.query(Site).join(UsuarioPublico.favorite_sites).filter(UsuarioPublico.id == public_user_id).count()

    items=db.session.query(Site).join(UsuarioPublico.favorite_sites).filter(UsuarioPublico.id==public_user_id).order_by(Site.id.asc()).offset((page-1)*per_page).limit(per_page).all()

    sites = [populate_image_urls(i) for i in items]

    return sites, total



def get_or_create_social_user(email: str, name: str, picture: str):
    """
    Busca al usuario público por email (proveniente de Google).
    - Si existe: lo actualiza y retorna el objeto.
    - Si NO existe: crea un nuevo usuario público y retorna el objeto.
    """
    try:
        print(f"DEBUG: get_or_create_social_user called with email={email}, name={name}, picture={picture}")

        # 1. Buscar usuario público existente por email
        try:
            user = get_public_user_by_email(email)
            print(f"DEBUG: Existing user found: {user}")
        except Exception as e:
            print(f"ERROR getting user by email: {type(e).__name__}: {e}")
            raise

        if user:
            # 2. El usuario público existe: Actualizar perfil básico
            try:
                user.name = name
                user.picture = picture if picture else user.picture
                user.updated_at = datetime.utcnow()

                db.session.commit()
                print(f"DEBUG: User updated successfully: {user}")

                return user
            except Exception as e:
                print(f"ERROR updating user: {type(e).__name__}: {e}")
                raise
        else:
            # 3. El usuario público NO existe: Crear un nuevo registro público
            try:
                new_user = UsuarioPublico(
                    email=email,
                    name=name,
                    picture=picture if picture else None
                )

                db.session.add(new_user)
                db.session.commit()
                print(f"DEBUG: New user created successfully: {new_user}")

                return new_user
            except Exception as e:
                print(f"ERROR creating user: {type(e).__name__}: {e}")
                raise

    except Exception as e:
        db.session.rollback()
        print(f"ERROR en get_or_create_social_user: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return None


def get_public_user_by_email(email):
    """Busca un usuario público por email."""
    return db.session.query(UsuarioPublico).filter_by(email=email).first()


def create_public_user(email, name, picture=None):
    """Crea un usuario público con nombre, email y foto opcional."""
    new_user = UsuarioPublico(
        email=email,
        name=name,
        picture=picture
    )
    db.session.add(new_user)
    db.session.commit()
    return new_user


def update_public_user(user_id, name=None, picture=None):
    """Actualiza los datos básicos de un usuario público."""
    user = db.session.get(UsuarioPublico, user_id)
    if not user:
        return None
    if name is not None:
        user.name = name
    if picture is not None:
        user.picture = picture
    db.session.commit()
    return user
