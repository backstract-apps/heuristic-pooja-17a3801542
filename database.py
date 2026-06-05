

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-ab73b2760a814b5987f1610b4e587024-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA2ODE2MDcsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU5OGU0LWZmMDEtN2E0Ny1iYmQyLWMxYjJkNGZhY2U1ZiJdfSwicnciOnsibnMiOlsiMDE5ZTk4ZTQtZmYwMS03YTQ3LWJiZDItYzFiMmQ0ZmFjZTVmIl19fSwicmlkIjoiYWRmOWFjZTctYzYyMy00OTFmLTg2OWUtZmEyYWU0OTcwZDA4In0.iqSzZ4PUMFQhCs4OC5XVzqf8u78H5eIvUv8469krb8WM5f6INHb7WqkQRQwLqVs419aenwyWiJYLpBgoDmbrCw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

