from flask import Flask
from .routes.optimize import optimize_bp


def create_app(config_name="development"):
    app = Flask(__name__)

    config_map = {
        "development": "config.DevelopmentConfig",
        "production": "config.ProductionConfig",
        "testing": "config.TestingConfig",
    }
    app.config.from_object(config_map.get(config_name, "config.DevelopmentConfig"))

    app.register_blueprint(optimize_bp)

    return app

