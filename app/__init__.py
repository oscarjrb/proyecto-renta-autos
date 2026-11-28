"""Archivo principal del app aqui se crea la instancia Flask que utilizaremos"""

from flask import Flask
from app.core.config import settings
from app.core.database import fetch_one
from app.core.docs import spec
from flask_cors import CORS

from app.features.modulo1.router import auth_bp
from app.features.modulo2.router import fleet_bp
from app.features.modulo3.router import cust_bp
from app.features.modulo4.router import rent_bp
from app.features.modulo5.router import insp_bp
from app.features.modulo6.router import bill_bp
from app.features.modulo7.router import rpt_bp


def create_app():
    """Endpoint base del sistema"""
    app = Flask(__name__)
    CORS(app)
    app.config["DEBUG"] = settings.DEBUG
    app.secret_key = getattr(settings, "SECRET_KEY", "aethelit-dev-secret-key-2026")

    @app.get("/")
    @spec.validate(tags=["Sistema"])
    def root():
        return {"message": f"Bienvenido a {settings.APP_NAME}"}

    @app.get("/health")
    @spec.validate(tags=["Sistema"])
    def health():
        return {"status": "ok"}

    @app.get("/health/db")
    @spec.validate(tags=["Sistema"])
    def health_db():
        row = fetch_one("SELECT 1 AS ok")
        return {"db": row}

    app.register_blueprint(auth_bp)
    app.register_blueprint(fleet_bp)
    app.register_blueprint(cust_bp)
    app.register_blueprint(rent_bp)
    app.register_blueprint(insp_bp)
    app.register_blueprint(bill_bp)
    app.register_blueprint(rpt_bp)

    spec.register(app)

    return app