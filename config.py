import os
from datetime import timedelta

class Config:
    """Base configuration"""
    # Security
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-change-it-now'
    
    # Path setup
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # Database
    # Use absolute path for SQLite to avoid issues on Windows production
    _instance_path = os.path.join(BASE_DIR, 'instance')
    if not os.path.exists(_instance_path):
        os.makedirs(_instance_path)
    
    _db_path = os.path.join(_instance_path, 'library.db')
    # On Windows, absolute path for SQLite needs 3 slashes if including drive letter
    # sqlite:///C:\path\to\db
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or f'sqlite:///{_db_path}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Session & Cookie Security
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = False
    
    # CSRF Protection
    WTF_CSRF_ENABLED = True
    
    # Rate Limiting
    RATELIMIT_STORAGE_URI = "memory://"

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SQLALCHEMY_ECHO = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    
    # Force production to have a real secret key
    SECRET_KEY = os.environ.get('SECRET_KEY')
    if not SECRET_KEY:
        raise ValueError("No SECRET_KEY set for production configuration")
        
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_SAMESITE = 'Strict'
    
    @classmethod
    def init_app(cls, app):
        """Production-specific initialization"""
        # SQLite performance optimization for high load
        if cls.SQLALCHEMY_DATABASE_URI.startswith('sqlite'):
            from sqlalchemy import event
            from sqlalchemy.engine import Engine
            
            @event.listens_for(Engine, "connect")
            def set_sqlite_pragma(dbapi_connection, connection_record):
                # Ensure we only apply to sqlite3 connections
                if type(dbapi_connection).__module__ in ('sqlite3', 'pysqlite2.dbapi2'):
                    cursor = dbapi_connection.cursor()
                    try:
                        cursor.execute("PRAGMA journal_mode=WAL")
                        cursor.execute("PRAGMA synchronous=NORMAL")
                    except Exception:
                        pass
                    finally:
                        cursor.close()

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
