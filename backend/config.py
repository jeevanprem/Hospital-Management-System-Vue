import os


def _get_database_uri():
    uri = os.environ.get('DATABASE_URL') or os.environ.get('POSTGRES_URL')
    if uri:
        if uri.startswith('postgres://'):
            uri = uri.replace('postgres://', 'postgresql://', 1)
        return uri
    # Vercel's deployment filesystem is read-only; /tmp is writable (ephemeral)
    if os.environ.get('VERCEL'):
        return 'sqlite:////tmp/hms.db'
    return 'sqlite:///hms.db'


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-123'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_DATABASE_URI = _get_database_uri()

    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-456'

    _redis_url = os.environ.get('REDIS_URL') or os.environ.get('CACHE_REDIS_URL')
    CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL') or _redis_url or 'redis://localhost:6379/0'
    CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND') or _redis_url or 'redis://localhost:6379/0'

    if _redis_url:
        CACHE_TYPE = "RedisCache"
        CACHE_REDIS_URL = _redis_url
    else:
        CACHE_TYPE = "SimpleCache"
