from flask import Flask
from flask_jwt_extended import JWTManager
from database import init_db
from auth import auth_bp
from admin import admin_bp
from member import member_bp

def create_app():
    app = Flask(__name__)

    # Core Config
    app.config["SECRET_KEY"] = "super-secret-key"
    app.config["JWT_SECRET_KEY"] = "jwt-super-secret-key"

    # JWT in cookies
    app.config["JWT_TOKEN_LOCATION"] = ["cookies"]
    app.config["JWT_COOKIE_HTTPONLY"] = True
    app.config["JWT_COOKIE_SECURE"] = False  # HTTP for local dev
    app.config["JWT_COOKIE_CSRF_PROTECT"] = False
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 3600  # 1 hour

    JWTManager(app)  # Initialize JWT

    # Init DB
    init_db()

    # Register Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(member_bp)

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
