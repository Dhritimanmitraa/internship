"""
Vercel Serverless Entry Point

This is the main entry point for deploying the Flask application on Vercel's
serverless platform. It handles:

1. Serverless environment configuration
2. Database migrations for new columns
3. Flask app initialization

This file is executed on each serverless function invocation (cold start).
It ensures the database schema is up-to-date with the latest model changes.

Environment Variables Required:
    - DATABASE_URL: PostgreSQL connection string
    - SECRET_KEY: Flask secret key for sessions
"""

import sys
import os

# Add the parent directory to the path so we can import our app
# This is necessary because serverless functions have a different directory structure
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# For serverless environment, set writable instance path
# Vercel's /var/task is read-only, so we use /tmp for writable storage
if os.environ.get('DATABASE_URL'):
    os.environ['FLASK_INSTANCE_PATH'] = '/tmp'
    
    # Monkey patch os.makedirs to handle read-only filesystem
    # This prevents errors when the app tries to create directories in read-only locations
    original_makedirs = os.makedirs
    def safe_makedirs(path, *args, **kwargs):
        """
        Safe directory creation that skips read-only serverless directories.
        
        In serverless environments like Vercel, certain directories are read-only.
        This function prevents errors by silently skipping attempts to create
        directories in read-only locations.
        """
        # Skip directory creation in serverless read-only areas
        if '/var/task' in str(path) or 'instance' in str(path):
            return
        return original_makedirs(path, *args, **kwargs)
    os.makedirs = safe_makedirs

from app import create_app, db
from sqlalchemy import text, inspect

# Create the Flask application instance
app = create_app()

# Run database migration on serverless startup
# This ensures the database schema matches the models even after code updates
with app.app_context():
    try:
        # Check if using PostgreSQL (production database)
        inspector = inspect(db.engine)
        if db.engine.dialect.name == 'postgresql':
            # Get table columns to check what exists
            columns = [col['name'] for col in inspector.get_columns('post')]
            
            # Add image_filename column if it doesn't exist
            # This migration adds support for uploaded images
            if 'image_filename' not in columns:
                try:
                    db.session.execute(text("ALTER TABLE post ADD COLUMN image_filename VARCHAR(255)"))
                    db.session.commit()
                    print("[MIGRATION] Added image_filename column")
                except Exception as e:
                    print(f"[MIGRATION] Error adding image_filename: {e}")
                    db.session.rollback()
            
            # Add video_filename column if it doesn't exist
            # This migration adds support for uploaded videos
            if 'video_filename' not in columns:
                try:
                    db.session.execute(text("ALTER TABLE post ADD COLUMN video_filename VARCHAR(255)"))
                    db.session.commit()
                    print("[MIGRATION] Added video_filename column")
                except Exception as e:
                    print(f"[MIGRATION] Error adding video_filename: {e}")
                    db.session.rollback()
            
            # Add image_url column if it doesn't exist
            # This migration adds support for external image URLs
            if 'image_url' not in columns:
                try:
                    db.session.execute(text("ALTER TABLE post ADD COLUMN image_url VARCHAR(500)"))
                    db.session.commit()
                    print("[MIGRATION] Added image_url column")
                except Exception as e:
                    print(f"[MIGRATION] Error adding image_url: {e}")
                    db.session.rollback()
            
            # Add video_url column if it doesn't exist
            # This migration adds support for external video URLs
            if 'video_url' not in columns:
                try:
                    db.session.execute(text("ALTER TABLE post ADD COLUMN video_url VARCHAR(500)"))
                    db.session.commit()
                    print("[MIGRATION] Added video_url column")
                except Exception as e:
                    print(f"[MIGRATION] Error adding video_url: {e}")
                    db.session.rollback()
    except Exception as e:
        print(f"[MIGRATION] Migration error: {e}")

# For local testing (when running directly, not on Vercel)
if __name__ == '__main__':
    app.run(debug=True)
