import os
from dotenv import load_dotenv

# 1. Load environment variables BEFORE any other imports
load_dotenv()

from waitress import serve
from run import app, init_db

if __name__ == '__main__':
    # 2. Initialize database (create tables if they don't exist)
    init_db()
    
    # 3. Production settings
    port = int(os.environ.get('PORT', 8000))
    host = '0.0.0.0'
    
    print("\n" + "="*50)
    print("Library Management System - Production Server (Waitress)")
    print(f"URL: http://localhost:{port}")
    print(f"Mode: {os.environ.get('FLASK_ENV', 'production').upper()}")
    print("="*50 + "\n")
    
    # Run production server
    # Increased threads for better concurrency
    serve(app, host=host, port=port, threads=10)
