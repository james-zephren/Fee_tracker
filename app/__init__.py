from flask import Flask
from app.config import Config
from app.extensions import db, login_manager, migrate
from app.models import School    # <-- ADD THIS LINE

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Load .env variables
    from dotenv import load_dotenv
    load_dotenv()
    app.config.from_prefixed_env()

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    # Register blueprints
    from app.auth import auth_bp
    from app.main import main_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(main_bp)

    # Create default school on first run
    with app.app_context():
        db.create_all()
        if not School.query.first():
            default = School(name='Demo School')
            db.session.add(default)
            db.session.commit()

    return app