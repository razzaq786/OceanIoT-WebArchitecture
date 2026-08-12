"""
SQLAlchemy models for the IoUTWeb evaluation testbed.

These mirror data/schema_mssql.sql (the target MS SQL Server production
schema) column-for-column, but run on SQLite for local, reproducible
load testing inside a sandboxed CI/evaluation environment. Swapping the
SQLALCHEMY_DATABASE_URL to an mssql+pyodbc:// connection string is a
drop-in change; no model code changes are required.
"""
from sqlalchemy import (
    Column, Integer, BigInteger, String, Float, DateTime, ForeignKey, Boolean, create_engine
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
import datetime

Base = declarative_base()


class Location(Base):
    __tablename__ = "location"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)


class Sensor(Base):
    __tablename__ = "sensor"
    id = Column(Integer, primary_key=True)
    sensor_code = Column(String(20), unique=True, nullable=False)
    display_name = Column(String(100), nullable=False)
    unit = Column(String(50), nullable=False)
    location_id = Column(Integer, ForeignKey("location.id"), nullable=False)
    location = relationship("Location")


class SiimNode(Base):
    __tablename__ = "siim_node"
    id = Column(String(30), primary_key=True)
    location_id = Column(Integer, ForeignKey("location.id"), nullable=False)


class SensorReading(Base):
    __tablename__ = "sensor_reading"
    id = Column(Integer, primary_key=True, autoincrement=True)
    sensor_id = Column(Integer, ForeignKey("sensor.id"), nullable=False, index=True)
    siim_id = Column(String(30), ForeignKey("siim_node.id"), nullable=False)
    recorded_at = Column(DateTime, nullable=False, index=True)
    value = Column(Float, nullable=False)


class CorrelationResult(Base):
    __tablename__ = "correlation_result"
    id = Column(Integer, primary_key=True, autoincrement=True)
    primary_sensor_id = Column(Integer, ForeignKey("sensor.id"), nullable=False)
    corr_sensor_id = Column(Integer, ForeignKey("sensor.id"), nullable=False)
    location_id = Column(Integer, ForeignKey("location.id"), nullable=False)
    date_range_start = Column(DateTime, nullable=False)
    date_range_end = Column(DateTime, nullable=False)
    pearson_r = Column(Float, nullable=False)
    computed_at = Column(DateTime, default=datetime.datetime.utcnow)


class ApiRequestLog(Base):
    __tablename__ = "api_request_log"
    id = Column(Integer, primary_key=True, autoincrement=True)
    endpoint = Column(String(200), nullable=False)
    request_type = Column(String(20), nullable=False)
    cache_hit = Column(Boolean, default=False)
    latency_ms = Column(Float, nullable=False)
    requested_at = Column(DateTime, default=datetime.datetime.utcnow)


import os
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DATA_DIR = os.path.join(_BASE_DIR, "data")
os.makedirs(_DATA_DIR, exist_ok=True)
DATABASE_URL = f"sqlite:///{os.path.join(_DATA_DIR, 'ioutweb.db')}"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# --- Async engine/session (aiosqlite-backed) -------------------------------
# Added to test the Section 7.1 diagnosis: synchronous SQLAlchemy calls made
# from inside async route handlers block FastAPI's single event loop, which
# we hypothesized was the dominant cost under concurrency rather than query
# cost itself. This async path lets us re-run Experiment A and check that
# hypothesis directly rather than leaving it as an untested claim.
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker as _sessionmaker

ASYNC_DATABASE_URL = f"sqlite+aiosqlite:///{os.path.join(_DATA_DIR, 'ioutweb.db')}"
async_engine = create_async_engine(ASYNC_DATABASE_URL, echo=False)
AsyncSessionLocal = _sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False)


def init_db():
    Base.metadata.create_all(bind=engine)
