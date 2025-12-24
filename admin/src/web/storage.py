from minio import Minio

class Storage:
    def __init__(self, app=None):
        self.client = None
        
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        self.client = Minio(
            app.config["MINIO_SERVER"],  # Dirección del servidor
            access_key=app.config["MINIO_ACCESS_KEY"],
            secret_key=app.config["MINIO_SECRET_KEY"],
            secure=app.config.get("MINIO_SECURE", False)
        )

        app.storage = self.client
        return app

storage = Storage()
