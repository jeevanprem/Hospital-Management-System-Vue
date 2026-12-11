from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_caching import Cache
from celery import Celery


db = SQLAlchemy()
jwt = JWTManager()
cache = Cache(config={'CACHE_TYPE': 'SimpleCache'}) 

celery = Celery(
    "hms_tasks",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0"
)