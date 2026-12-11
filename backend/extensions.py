import os
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_caching import Cache
from celery import Celery


db = SQLAlchemy()
jwt = JWTManager()
cache = Cache(config={'CACHE_TYPE': 'SimpleCache'})

_broker_url = os.environ.get('CELERY_BROKER_URL') or os.environ.get('REDIS_URL')

celery = Celery(
    "hms_tasks",
    broker=_broker_url or "redis://localhost:6379/0",
    backend=_broker_url or "redis://localhost:6379/0"
)

# On Vercel without an external Redis broker, run .delay() tasks inline so requests don't fail
if os.environ.get('VERCEL') and not _broker_url:
    celery.conf.task_always_eager = True
    celery.conf.task_eager_propagates = False