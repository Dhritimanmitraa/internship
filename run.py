"""
Main application entry point for Flask Blog

This module serves as the entry point for running the Flask application locally.
It handles application initialization, database setup, and server configuration.

Usage:
    python run.py
    
The application will start on http://127.0.0.1:5000 by default.
Network access is also available for other devices on the same network.
"""

import os
import socket
from app import create_app, db

def get_local_ip():
    """
    Get the local IP address of the machine
    
    This function connects to a remote server (Google DNS at 8.8.8.8) to determine
    the local IP address that other devices on the network can use to access this server.
    
    Returns:
        str: The local IP address (e.g., '192.168.1.100') or '127.0.0.1' if unable to determine
    """
    try:
        # Create a UDP socket and connect to a remote address
        # This doesn't actually send data, but allows us to determine the local IP
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except Exception:
        # If anything fails, return localhost
        return "127.0.0.1"

# Create Flask application instance using the application factory pattern
app = create_app()

# Initialize database tables if they don't exist
# This creates all tables defined in models.py
try:
    with app.app_context():
        db.create_all()
except Exception:
    # If database creation fails, continue anyway (useful for production where DB already exists)
    pass

if __name__ == '__main__':
    # Configuration from environment variables with defaults
    debug_mode = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '0.0.0.0')  # 0.0.0.0 allows network access
    
    # Get local IP for network access
    local_ip = get_local_ip()
    
    # Display server information
    print("Flask Application Starting...")
    print("Server will be accessible at:")
    print(f"   - Local: http://127.0.0.1:{port}")
    print(f"   - Network: http://{local_ip}:{port}")
    print(f"   - Admin Login: admin / admin123")
    print("Share the Network URL with others to let them access your app!")
    print("\nIf network access doesn't work:")
    print("   1. Check Windows Firewall settings")
    print("   2. Make sure you're on the same WiFi network")
    print("   3. Try running as administrator")
    
    # Start the Flask development server
    app.run(
        host=host,          # Listen on all interfaces
        port=port,         # Use configured port
        debug=debug_mode,  # Enable/disable debug mode
        threaded=True      # Enable threading for concurrent requests
    ) 