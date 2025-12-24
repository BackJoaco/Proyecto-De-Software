from datetime import datetime
from src.core.repositories import role_repository, user_repository, feature_flag_repository, permission_repository, change_type_repository
from src.core.repositories import sites_repository, review_repository
from src.core.models import Role, Permission, User
from werkzeug.security import generate_password_hash, check_password_hash
from src.core.models.public_user import UsuarioPublico

def run():
    rolAdmin = Role(
        id= 3,
        name='admin',
    )
    rolEditor = Role(
        id= 2,
        name='editor',
    )
    rolPublicUser = Role(
        id= 1,
        name='public_user',
    )
    rolModerator = Role(
        id= 4,
        name='moderator',
    )
    role_repository.create_role(rolAdmin)
    role_repository.create_role(rolEditor)
    role_repository.create_role(rolPublicUser)
    role_repository.create_role(rolModerator)
    hashed_password = generate_password_hash(
        'admin', 
        method='pbkdf2:sha256', 
        salt_length=16)
    userSystemAdmin = User(
        email= "valentin.teves@outlok.com",
        alias= "valentin.teves",
        password= hashed_password,
        role_id= rolAdmin.id,
        enabled= True,
        system_admin= True,
    )
    
    user_repository.create_user_admin(userSystemAdmin)

    # Create feature flags
    feature_flag_repository.create_feature_flag(
        name='admin_maintenance_mode',
        description='Deshabilita temporalmente el sitio de administración.',
        enabled=False,
        last_modified_user='system_admin',
        message='El sitio de administración está en mantenimiento. Por favor, inténtelo más tarde.'
    )
    feature_flag_repository.create_feature_flag(
        name='portal_maintenance_mode',
        description='Deshabilita temporalmente el portal público.',
        enabled=False,
        last_modified_user='system_admin'
    )
    feature_flag_repository.create_feature_flag(
        name='reviews_enabled',
        description='Habilita/deshabilita creación y/o visualización de reseñas.',
        enabled=True,
        last_modified_user='system_admin'
    )


    permission_repository.create_permission("user_view")
    permission_repository.create_permission("user_edit")
    permission_repository.create_permission("user_delete")
    permission_repository.create_permission("user_create")
    permission_repository.create_permission("site_view")
    permission_repository.create_permission("site_create")
    permission_repository.create_permission("site_edit")
    permission_repository.create_permission("site_delete")
    permission_repository.create_permission("site_export")
    permission_repository.create_permission("tag_view")
    permission_repository.create_permission("tag_create")
    permission_repository.create_permission("tag_edit")
    permission_repository.create_permission("tag_delete")
    permission_repository.create_permission("history_view")
    permission_repository.create_permission("review_view") #new_etapa2
    permission_repository.create_permission("review_moderate") #new_etapa2
    permission_repository.add_permission_to_role("user_view", "admin")
    permission_repository.add_permission_to_role("user_edit", "admin")
    permission_repository.add_permission_to_role("user_delete", "admin")
    permission_repository.add_permission_to_role("user_create", "admin")
    permission_repository.add_permission_to_role("site_view", "admin")
    permission_repository.add_permission_to_role("site_create", "admin")
    permission_repository.add_permission_to_role("site_edit", "admin")
    permission_repository.add_permission_to_role("site_delete", "admin")
    permission_repository.add_permission_to_role("site_export", "admin")
    permission_repository.add_permission_to_role("site_view", "editor")
    permission_repository.add_permission_to_role("site_create", "editor")
    permission_repository.add_permission_to_role("site_edit", "editor")
    permission_repository.add_permission_to_role("tag_view", "admin")
    permission_repository.add_permission_to_role("tag_create", "admin")
    permission_repository.add_permission_to_role("tag_edit", "admin")
    permission_repository.add_permission_to_role("tag_delete", "admin")
    permission_repository.add_permission_to_role("tag_view", "editor")
    permission_repository.add_permission_to_role("tag_create", "editor")
    permission_repository.add_permission_to_role("tag_edit", "editor")
    permission_repository.add_permission_to_role("tag_delete", "editor")
    permission_repository.add_permission_to_role("history_view", "admin")
    permission_repository.add_permission_to_role("history_view", "editor")
    permission_repository.add_permission_to_role("review_view", "admin") #new_etapa2
    permission_repository.add_permission_to_role("review_view", "editor") #new_etapa2
    permission_repository.add_permission_to_role("review_moderate", "admin") #new_etapa2
    permission_repository.add_permission_to_role("review_moderate", "editor") #new_etapa2
    permission_repository.add_permission_to_role("review_moderate", "moderator") #new_etapa2

    change_type_repository.create_change_type("create")
    change_type_repository.create_change_type("update")
    change_type_repository.create_change_type("delete")
    change_type_repository.create_change_type("status_change")
    change_type_repository.create_change_type("tag_change")
    change_type_repository.create_change_type("category_change")

    # USUARIO PÚBLICO DE EJEMPLO PARA GOOGLE OAUTH
    # Crea un usuario público de ejemplo para testing de OAuth
    example_public_user = UsuarioPublico(
        email="example@google.com",
        name="Usuario de Ejemplo",
        picture="https://example.com/picture.jpg"
    )
    try:
        from src.core.database import db
        db.session.add(example_public_user)
        db.session.commit()
        print("Usuario público de ejemplo creado exitosamente")
    except Exception as e:
        print(f"Error creando usuario público de ejemplo: {e}")
        db.session.rollback()

    # RESEÑAS DE EJEMPLO
    # Crea un usuario público si no existe par asociar reseñas de ejemplo
    public_email = "publico@example.com"
    public_user = user_repository.get_public_user_by_email(public_email)
    if not public_user:
        public_user = user_repository.create_public_user(
            public_email,
            "Usuario Publico",
            picture=None,
        )

    # Crea reseñas de ejemplo
    sites, _ = sites_repository.list_sites()
    if sites:
        site = sites[0]
        existing = review_repository.list_reviews(page=1, per_page=1)
        # Solo crea reseñas si no existen
        if existing[1] == 0:
            review_repository.create_review(site_id=site.id, public_user_id=public_user.id, rating=5, content="Excelente lugar para visitar.")
            review_repository.create_review(site_id=site.id, public_user_id=public_user.id, rating=3, content="Interesante pero podría mejorar.")
            review_repository.create_review(site_id=site.id, public_user_id=public_user.id, rating=1, content="No me gustó la experiencia.", status="rejected", rejection_reason="Contenido no apropiado")
