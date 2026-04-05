from flask import Flask
from flask_cors import CORS
from .extensions import db, bcrypt, cors
from .routes.auth import auth_bp
from .routes.study import study_bp

def create_app():
    app = Flask(__name__)
    CORS(app) # <--- THIS LINE IS VITAL
    
    # Config
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:@localhost/smart_study_planner'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Initialize extensions
    db.init_app(app)
    bcrypt.init_app(app)
    cors.init_app(app)

    # Register Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(study_bp)

    @app.route('/')
    def status():
        return {"status": "Senior Backend is running!"}

    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True)