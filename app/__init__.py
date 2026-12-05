# Archivo principal: crea la app de Flask y registra los módulos
from flask import Flask, redirect, url_for
from app.core.config import settings
from app.core.docs import spec

from app.features.modulo1.router import auth_bp
from app.features.modulo2.router import fleet_bp
from app.features.modulo3.router import cust_bp
from app.features.modulo4.router import rent_bp
from app.features.modulo5.router import insp_bp
from app.features.modulo6.router import bill_bp
from app.features.modulo7.router import rpt_bp


def create_app():
    app = Flask(__name__)
    app.config["DEBUG"] = settings.DEBUG
    app.secret_key = settings.SECRET_KEY

    @app.get("/")
    def inicio():
        return redirect(url_for("fleet.vista_catalogo"))

    app.register_blueprint(auth_bp)
    app.register_blueprint(fleet_bp)
    app.register_blueprint(cust_bp)
    app.register_blueprint(rent_bp)
    app.register_blueprint(insp_bp)
    app.register_blueprint(bill_bp)
    app.register_blueprint(rpt_bp)

    spec.register(app)  # documentación de la API en /apidoc/swagger
    return app