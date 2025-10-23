"""
Flask Application Factory

This module implements the application factory pattern for Flask, creating
and configuring the Flask application instance with all necessary extensions
and blueprints.

Key Components:
    - SQLAlchemy for database ORM
    - Flask-Login for user authentication
    - CSRF protection for form security
    - Flask-Moment for date/time formatting
    - Blueprint organization for routes

The application supports both development (SQLite) and production (PostgreSQL) databases.
"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_moment import Moment
import os

# Global extension instances (initialized without app, registered later)
db = SQLAlchemy()                    # Database ORM
login_manager = LoginManager()        # User authentication
csrf = CSRFProtect()                 # CSRF protection for forms
moment = Moment()                     # Date/time formatting

def create_app():
    """
    Application factory function that creates and configures the Flask app.
    
    This function follows the factory pattern to allow:
    - Multiple app instances for testing
    - Lazy extension initialization
    - Better configuration management
    
    Returns:
        Flask: Configured Flask application instance
    """
    # Get instance path for serverless environments (Vercel, etc.)
    instance_path = os.environ.get('FLASK_INSTANCE_PATH')
    
    # Create Flask application instance
    app = Flask(__name__, 
                template_folder='../templates',    # Custom template location
                static_folder='../static',         # Custom static files location
                instance_path=instance_path,      # Writable path for serverless
                instance_relative_config=False)   # Use absolute paths
    
    # Security configuration
    # SECRET_KEY is used for session management and CSRF tokens
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database configuration
    # Support both PostgreSQL (production) and SQLite (development)
    database_url = os.environ.get('DATABASE_URL')
    if database_url and database_url.startswith('postgres://'):
        # Older PostgreSQL URLs need to be updated to postgresql://
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url or 'sqlite:///app.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # Disable deprecated feature
    app.config['WTF_CSRF_TIME_LIMIT'] = None  # No time limit on CSRF tokens
    
    # File upload configuration
    app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size
    app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'static', 'uploads')
    app.config['UPLOAD_FOLDER_IMAGES'] = os.path.join(app.config['UPLOAD_FOLDER'], 'images')
    app.config['UPLOAD_FOLDER_VIDEOS'] = os.path.join(app.config['UPLOAD_FOLDER'], 'videos')
    
    # Database connection pooling options for production
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'pool_pre_ping': True,      # Verify connection before using
        'pool_recycle': 300,         # Recycle connections after 5 minutes
    }
    
    # Create upload directories if they don't exist
    # Skip in serverless read-only environments
    try:
        upload_folders = [
            app.config['UPLOAD_FOLDER'],
            app.config['UPLOAD_FOLDER_IMAGES'],
            app.config['UPLOAD_FOLDER_VIDEOS']
        ]
        for folder in upload_folders:
            # Only create directories if not in a read-only serverless environment
            # /var/task is AWS Lambda's read-only filesystem
            # /tmp is writable in serverless environments
            if not '/var/task' in str(folder) and not '/tmp' in str(folder):
                os.makedirs(folder, exist_ok=True)
    except Exception as e:
        print(f"Note: Could not create upload directories (serverless mode): {e}")
    
    # Initialize extensions with the app
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    moment.init_app(app)
    
    # Configure Flask-Login
    login_manager.login_view = 'auth.login'  # Redirect to login page if not authenticated
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        """
        Callback function for Flask-Login to load user from database.
        
        This function is called automatically by Flask-Login to reload the user
        object from the user ID stored in the session.
        
        Args:
            user_id: The user ID from the session
            
        Returns:
            User: User object or None if not found
        """
        from app.models import User
        return User.query.get(int(user_id))
    
    # Import and register blueprints
    # Blueprints organize routes into logical groups
    from app.routes import main_bp, auth_bp, api_bp, admin_bp
    
    app.register_blueprint(main_bp)                           # Main routes (/)
    app.register_blueprint(auth_bp, url_prefix='/auth')        # Authentication routes (/auth/*)
    app.register_blueprint(api_bp, url_prefix='/api')         # API endpoints (/api/*)
    app.register_blueprint(admin_bp, url_prefix='/admin')     # Admin routes (/admin/*)
    
    return app 