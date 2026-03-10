import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-string'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=int(os.environ.get('JWT_ACCESS_TOKEN_EXPIRES', 3600)))

    # Supabase/PostgreSQL configuration
    SUPABASE_URL = os.environ.get('SUPABASE_URL')
    SUPABASE_PUBLISHABLE_KEY = os.environ.get('SUPABASE_PUBLISHABLE_KEY')
    SUPABASE_SERVICE_KEY = os.environ.get('SUPABASE_SERVICE_KEY')  # For admin operations

    # Use PostgreSQL with Supabase, fallback to SQLite
    db_uri = os.environ.get('DATABASE_URL')
    if db_uri and db_uri.startswith('postgresql'):
        SQLALCHEMY_DATABASE_URI = db_uri
    elif os.environ.get('SUPABASE_URL'):
        # Use Supabase PostgreSQL connection
        # Format: postgresql://postgres:[password]@db.[ref].supabase.co:5432/postgres
        supabase_ref = os.environ.get('SUPABASE_URL', '').replace('https://', '')
        supabase_password = os.environ.get('SUPABASE_DB_PASSWORD', '')
        if supabase_ref and supabase_password:
            SQLALCHEMY_DATABASE_URI = f"postgresql://postgres:{supabase_password}@db.{supabase_ref}:5432/postgres"
        else:
            SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///app.db'
    else:
        SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///app.db'

    SQLALCHEMY_TRACK_MODIFICATIONS = False

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
