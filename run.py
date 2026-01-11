import os
from dotenv import load_dotenv

# Load environment variables from .env BEFORE other imports
load_dotenv()

from app import create_app, db

# Select configuration based on environment
env_config = os.environ.get('FLASK_ENV', 'development')
app = create_app(env_config)

def init_db():
    with app.app_context():
        # Optimization: In production, migrations (Flask-Migrate) are preferred
        # but for this setup we ensure tables are initialized
        db.create_all()
        print(f"Database initialized in {env_config} mode.")

if __name__ == '__main__':
    # Initialize database tables
    init_db()
    
    # Flask development server
    # Note: For production, use: gunicorn -c gunicorn_config.py run:app
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', '1') == '1' and env_config == 'development'
    
    print("\n" + "="*50)
    print("Library Management System - Production Ready")
    print(f"Mode: {env_config.upper()}")
    print(f"Debug: {'Enabled' if debug else 'Disabled'}")
    print("="*50 + "\n")
    
    app.run(host='0.0.0.0', port=port, debug=debug)
