"""Archivo principal del app aqui se crea la instancia Flask que utilizaremos"""

from flask import Flask
from app.core.config import settings
from app.core.database import fetch_one
from app.core.docs import spec

# from app.features.users.router import bp as users_bp (DEJO ESTO POR AQUI PARA ACORDARME LUEGO)



def create_app():
    app = Flask(__name__)
    app.config["DEBUG"] = settings.DEBUG

    @app.get("/")
    def root():
        return {"message": f"Bienvenido a {settings.APP_NAME}"}

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/health/db")
    def health_db():
        row = fetch_one("SELECT 1 AS ok")
        return {"db": row}

    # app.register_blueprint(users_bp)

    spec.register(app)

    return app
