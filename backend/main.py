"""
IoUTWeb API layer.

Implements three web-tier algorithms that did NOT exist in the original
IoT-side paper (Razzaq et al. 2023), which only specified sensing/
analytics/presentation pseudocode with no client-server web architecture:

  W-Algorithm 1: TTL Query Cache        (cache_layer.py)
  W-Algorithm 2: Batched Correlation    (this file, /api/correlate)
  W-Algorithm 3: WebSocket Push Fan-out (this file, /ws/live)

All three are evaluated under load in scripts/loadtest.py.

Also implements an async data-access variant (/api/v2/*) used in
scripts/loadtest_async.py to test the diagnosis made in the paper's
discussion of Experiment A: that concurrency-dependent latency on
/api/current was dominated by contention around synchronous database
access (FastAPI's thread-pool executor plus SQLite writer serialization
from the per-request audit-log insert) rather than by query cost itself.
The /api/v2/* endpoints are functionally identical to /api/* but use a
fully async data-access path (aiosqlite + SQLAlchemy AsyncSession, and a
non-blocking audit-log write) so Experiment A can be re-run and the
diagnosis checked directly rather than left as an untested claim.
"""
import time
import asyncio
import datetime
import json
from typing import List, Optional

from fastapi import FastAPI, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import func, select
import numpy as np

from models import (SessionLocal, Sensor, Location, SensorReading, ApiRequestLog,
                     AsyncSessionLocal)
from cache_layer import TTLCache

app = FastAPI(title="IoUTWeb API", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# W-Algorithm 1: TTL query cache shared across requests (in-process; a
# production deployment would back this with Redis for multi-instance
# consistency -- noted as a deployment concern in the paper).
cache = TTLCache(ttl_seconds=30, max_items=2000)
cache_v2 = TTLCache(ttl_seconds=30, max_items=2000)


def log_request(endpoint: str, request_type: str, cache_hit: bool, latency_ms: float):
    db = SessionLocal()
    db.add(ApiRequestLog(endpoint=endpoint, request_type=request_type,
                          cache_hit=cache_hit, latency_ms=latency_ms))
    db.commit()
    db.close()


@app.get("/api/locations")
def get_locations():
    db = SessionLocal()
    rows = db.query(Location).all()
    out = [{"id": l.id, "name": l.name, "lat": l.latitude, "lon": l.longitude} for l in rows]
    db.close()
    return out


@app.get("/api/sensors")
def get_sensors(location_id: Optional[int] = None):
    db = SessionLocal()
    q = db.query(Sensor)
    if location_id:
        q = q.filter(Sensor.location_id == location_id)
    rows = q.all()
    out = [{"id": s.id, "code": s.sensor_code, "name": s.display_name,
            "unit": s.unit, "location_id": s.location_id} for s in rows]
    db.close()
    return out


@app.get("/api/current")
def get_current(sensor_id: int):
    """Latest reading for a sensor. Cached (short TTL) -- 'current data' path."""
    t0 = time.perf_counter()
    key = f"current:{sensor_id}"
    cached = cache.get(key)
    if cached is not None:
        latency = (time.perf_counter() - t0) * 1000
        log_request("/api/current", "CURRENT", True, latency)
        return {**cached, "cache_hit": True}

    db = SessionLocal()
    row = (db.query(SensorReading)
             .filter(SensorReading.sensor_id == sensor_id)
             .order_by(SensorReading.recorded_at.desc())
             .first())
    db.close()
    result = {"sensor_id": sensor_id, "value": row.value if row else None,
              "recorded_at": str(row.recorded_at) if row else None}
    cache.set(key, result)
    latency = (time.perf_counter() - t0) * 1000
    log_request("/api/current", "CURRENT", False, latency)
    return {**result, "cache_hit": False}


@app.get("/api/historical")
def get_historical(sensor_id: int, start: str, end: str):
    """Historical range query -- cached per (sensor, range) since ranges are
    immutable once past 'today' and repeat heavily across users looking at
    the same case-study window."""
    t0 = time.perf_counter()
    key = f"hist:{sensor_id}:{start}:{end}"
    cached = cache.get(key)
    if cached is not None:
        latency = (time.perf_counter() - t0) * 1000
        log_request("/api/historical", "HISTORICAL", True, latency)
        return {**cached, "cache_hit": True}

    db = SessionLocal()
    rows = (db.query(SensorReading)
              .filter(SensorReading.sensor_id == sensor_id,
                      SensorReading.recorded_at >= start,
                      SensorReading.recorded_at <= end)
              .order_by(SensorReading.recorded_at.asc())
              .all())
    db.close()
    result = {"sensor_id": sensor_id,
              "points": [{"t": str(r.recorded_at), "v": r.value} for r in rows]}
    cache.set(key, result)
    latency = (time.perf_counter() - t0) * 1000
    log_request("/api/historical", "HISTORICAL", False, latency)
    return {**result, "cache_hit": False}


class CorrelateRequest(BaseModel):
    primary_sensor_id: int
    correlate_sensor_ids: List[int]
    start: str
    end: str


@app.post("/api/correlate")
def correlate(req: CorrelateRequest):
    """
    W-Algorithm 2: Batched Correlation.

    The original interface only ever correlated one primary sensor against
    one other sensor at a time (Algorithm 2 in the IoT paper, executed per
    pair). Here the client can request correlation against N sensors in a
    single HTTP call; the server fetches the primary series once and loops
    the comparison in-process rather than requiring N round trips, which
    is the actual web-engineering contribution being measured against the
    'sequential' baseline in scripts/loadtest.py.
    """
    t0 = time.perf_counter()
    key = f"corr:{req.primary_sensor_id}:{','.join(map(str, sorted(req.correlate_sensor_ids)))}:{req.start}:{req.end}"
    cached = cache.get(key)
    if cached is not None:
        latency = (time.perf_counter() - t0) * 1000
        log_request("/api/correlate", "CORRELATION", True, latency)
        return {**cached, "cache_hit": True}

    db = SessionLocal()
    primary_rows = (db.query(SensorReading)
                       .filter(SensorReading.sensor_id == req.primary_sensor_id,
                               SensorReading.recorded_at >= req.start,
                               SensorReading.recorded_at <= req.end)
                       .order_by(SensorReading.recorded_at.asc()).all())
    primary_series = {str(r.recorded_at): r.value for r in primary_rows}

    results = {}
    for sid in req.correlate_sensor_ids:
        other_rows = (db.query(SensorReading)
                        .filter(SensorReading.sensor_id == sid,
                                SensorReading.recorded_at >= req.start,
                                SensorReading.recorded_at <= req.end)
                        .order_by(SensorReading.recorded_at.asc()).all())
        other_series = {str(r.recorded_at): r.value for r in other_rows}
        common_ts = sorted(set(primary_series) & set(other_series))
        if len(common_ts) >= 2:
            a = np.array([primary_series[t] for t in common_ts])
            b = np.array([other_series[t] for t in common_ts])
            r = float(np.corrcoef(a, b)[0, 1])
        else:
            r = None
        results[sid] = r
    db.close()

    result = {"primary_sensor_id": req.primary_sensor_id, "correlations": results}
    cache.set(key, result)
    latency = (time.perf_counter() - t0) * 1000
    log_request("/api/correlate", "CORRELATION", False, latency)
    return {**result, "cache_hit": False}


# ---------------------------------------------------------------------
# Async data-access variant (/api/v2/*) -- see module docstring. Same
# request/response contract as /api/current, /api/historical,
# /api/correlate above; only the data-access path differs.
# ---------------------------------------------------------------------
async def log_request_async(endpoint: str, request_type: str, cache_hit: bool, latency_ms: float):
    async with AsyncSessionLocal() as db:
        db.add(ApiRequestLog(endpoint=endpoint, request_type=request_type,
                              cache_hit=cache_hit, latency_ms=latency_ms))
        await db.commit()


@app.get("/api/v2/current")
async def get_current_v2(sensor_id: int):
    t0 = time.perf_counter()
    key = f"current:{sensor_id}"
    cached = cache_v2.get(key)
    if cached is not None:
        latency = (time.perf_counter() - t0) * 1000
        asyncio.create_task(log_request_async("/api/v2/current", "CURRENT", True, latency))
        return {**cached, "cache_hit": True}

    async with AsyncSessionLocal() as db:
        stmt = (select(SensorReading)
                .where(SensorReading.sensor_id == sensor_id)
                .order_by(SensorReading.recorded_at.desc())
                .limit(1))
        row = (await db.execute(stmt)).scalar_one_or_none()
    result = {"sensor_id": sensor_id, "value": row.value if row else None,
              "recorded_at": str(row.recorded_at) if row else None}
    cache_v2.set(key, result)
    latency = (time.perf_counter() - t0) * 1000
    asyncio.create_task(log_request_async("/api/v2/current", "CURRENT", False, latency))
    return {**result, "cache_hit": False}


@app.get("/api/v2/historical")
async def get_historical_v2(sensor_id: int, start: str, end: str):
    t0 = time.perf_counter()
    key = f"hist:{sensor_id}:{start}:{end}"
    cached = cache_v2.get(key)
    if cached is not None:
        latency = (time.perf_counter() - t0) * 1000
        asyncio.create_task(log_request_async("/api/v2/historical", "HISTORICAL", True, latency))
        return {**cached, "cache_hit": True}

    async with AsyncSessionLocal() as db:
        stmt = (select(SensorReading)
                .where(SensorReading.sensor_id == sensor_id,
                       SensorReading.recorded_at >= start,
                       SensorReading.recorded_at <= end)
                .order_by(SensorReading.recorded_at.asc()))
        rows = (await db.execute(stmt)).scalars().all()
    result = {"sensor_id": sensor_id,
              "points": [{"t": str(r.recorded_at), "v": r.value} for r in rows]}
    cache_v2.set(key, result)
    latency = (time.perf_counter() - t0) * 1000
    asyncio.create_task(log_request_async("/api/v2/historical", "HISTORICAL", False, latency))
    return {**result, "cache_hit": False}


@app.post("/api/v2/correlate")
async def correlate_v2(req: CorrelateRequest):
    t0 = time.perf_counter()
    key = f"corr:{req.primary_sensor_id}:{','.join(map(str, sorted(req.correlate_sensor_ids)))}:{req.start}:{req.end}"
    cached = cache_v2.get(key)
    if cached is not None:
        latency = (time.perf_counter() - t0) * 1000
        asyncio.create_task(log_request_async("/api/v2/correlate", "CORRELATION", True, latency))
        return {**cached, "cache_hit": True}

    async with AsyncSessionLocal() as db:
        stmt = (select(SensorReading)
                .where(SensorReading.sensor_id == req.primary_sensor_id,
                       SensorReading.recorded_at >= req.start,
                       SensorReading.recorded_at <= req.end)
                .order_by(SensorReading.recorded_at.asc()))
        primary_rows = (await db.execute(stmt)).scalars().all()
        primary_series = {str(r.recorded_at): r.value for r in primary_rows}

        results = {}
        for sid in req.correlate_sensor_ids:
            stmt2 = (select(SensorReading)
                     .where(SensorReading.sensor_id == sid,
                            SensorReading.recorded_at >= req.start,
                            SensorReading.recorded_at <= req.end)
                     .order_by(SensorReading.recorded_at.asc()))
            other_rows = (await db.execute(stmt2)).scalars().all()
            other_series = {str(r.recorded_at): r.value for r in other_rows}
            common_ts = sorted(set(primary_series) & set(other_series))
            if len(common_ts) >= 2:
                a = np.array([primary_series[t] for t in common_ts])
                b = np.array([other_series[t] for t in common_ts])
                r = float(np.corrcoef(a, b)[0, 1])
            else:
                r = None
            results[sid] = r

    result = {"primary_sensor_id": req.primary_sensor_id, "correlations": results}
    cache_v2.set(key, result)
    latency = (time.perf_counter() - t0) * 1000
    asyncio.create_task(log_request_async("/api/v2/correlate", "CORRELATION", False, latency))
    return {**result, "cache_hit": False}


# ---------------------------------------------------------------------
# W-Algorithm 3: WebSocket push fan-out (near-real-time 'current data'
# updates) -- evaluated against REST polling in scripts/loadtest.py
# ---------------------------------------------------------------------
_ws_clients: List[WebSocket] = []


@app.websocket("/ws/live")
async def ws_live(websocket: WebSocket):
    await websocket.accept()
    _ws_clients.append(websocket)
    try:
        while True:
            await websocket.receive_text()  # keepalive / client pings
    except WebSocketDisconnect:
        _ws_clients.remove(websocket)


async def push_loop():
    """Broadcasts the latest reading for sensor_id=1 every 10s to all
    connected clients, simulating SIIM push-through-gateway behaviour."""
    while True:
        await asyncio.sleep(10)
        if not _ws_clients:
            continue
        db = SessionLocal()
        row = (db.query(SensorReading)
                 .filter(SensorReading.sensor_id == 1)
                 .order_by(SensorReading.recorded_at.desc()).first())
        db.close()
        if row:
            payload = json.dumps({"sensor_id": 1, "value": row.value,
                                   "recorded_at": str(row.recorded_at)})
            dead = []
            for ws in _ws_clients:
                try:
                    await ws.send_text(payload)
                except Exception:
                    dead.append(ws)
            for d in dead:
                _ws_clients.remove(d)


@app.on_event("startup")
async def startup():
    asyncio.create_task(push_loop())


@app.get("/api/health")
def health():
    return {"status": "ok", "cache_size": cache.size(), "cache_v2_size": cache_v2.size()}
