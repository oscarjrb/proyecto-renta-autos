"""Archivo principal del app aqui se crea la instancia Flask que utilizaremos"""

from flask import Flask, session
from app.core.config import settings
from app.core.database import fetch_one
from app.core.docs import spec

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
    app.config["DEBUG"] = settings.DEBUG
    app.secret_key = getattr(settings, "SECRET_KEY", "rentacar-dev-secret-key-2026")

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

    # -- BORRAR DESPUES DE PRUEBA --#
    @app.get("/dev-login/<int:user_id>")
    def acceso_prueba(user_id):
        session.clear()
        session["id_usuario"] = user_id
        session["rol"] = "Administrador"
        return {
            "mensaje": "Sesion iniciada para pruebas",
            "id_usuario": user_id,
            "rol": "Administrador",
        }


    app.register_blueprint(auth_bp)
    app.register_blueprint(fleet_bp)
    app.register_blueprint(cust_bp)
    app.register_blueprint(rent_bp)
    app.register_blueprint(insp_bp)
    app.register_blueprint(bill_bp)
    app.register_blueprint(rpt_bp)

    spec.register(app)

    return app