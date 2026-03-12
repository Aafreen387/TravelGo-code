from flask import Flask
from config import Config
from flask_session import Session

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    Session(app)

    # Register blueprints
    from app.routes.auth_routes import auth_bp
    from app.routes.search_routes import search_bp
    from app.routes.booking_routes import booking_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(booking_bp)

    return app
