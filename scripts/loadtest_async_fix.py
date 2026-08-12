"""
Re-runs Experiment A (GET /api/current, cache cold vs warm, concurrency
1-100) against BOTH the original synchronous data-access path (/api/current)
and the new async data-access path (/api/v2/current), so the two can be
compared directly under identical load-generation code. This tests the
diagnosis in the paper's Discussion section: that concurrency-dependent
latency was dominated by contention around synchronous DB access (FastAPI's
thread-pool executor + SQLite writer serialization from the per-request
audit-log insert), not by query cost.
"""
import asyncio
import time
import statistics
import csv
import httpx

BASE = "http://127.0.0.1:8000"
CONCURRENCY_LEVELS = [1, 5, 10, 25, 50, 100]
REQUESTS_PER_CLIENT = 10


async def hit(client, path, sensor_id):
    t0 = time.perf_counter()
    r = await client.get(f"{BASE}{path}", params={"sensor_id": sensor_id})
    dt = (time.perf_counter() - t0) * 1000
    return dt, r.status_code


async def run_concurrency_experiment(name, path, n_concurrent):
    async with httpx.AsyncClient(timeout=30) as client:
        async def worker():
            latencies = []
            for _ in range(REQUESTS_PER_CLIENT):
                dt, status = await hit(client, path, 1)
                latencies.append(dt)
            return latencies

        t_start = time.perf_counter()
        results = await asyncio.gather(*[worker() for _ in range(n_concurrent)])
        wall_time = time.perf_counter() - t_start

    all_latencies = [x for sub in results for x in sub]
    total_requests = len(all_latencies)
    throughput = total_requests / wall_time

    return {
        "variant": name,
        "concurrency": n_concurrent,
        "total_requests": total_requests,
        "wall_time_s": round(wall_time, 3),
        "throughput_rps": round(throughput, 2),
        "latency_mean_ms": round(statistics.mean(all_latencies), 2),
        "latency_p50_ms": round(statistics.median(all_latencies), 2),
        "latency_p95_ms": round(sorted(all_latencies)[int(len(all_latencies) * 0.95) - 1], 2),
        "latency_max_ms": round(max(all_latencies), 2),
    }


async def main():
    rows = []
    print("=== Sync path (/api/current) ===")
    for n in CONCURRENCY_LEVELS:
        res = await run_concurrency_experiment("sync_v1", "/api/current", n)
        print(res)
        rows.append(res)

    print("=== Async path (/api/v2/current) ===")
    for n in CONCURRENCY_LEVELS:
        res = await run_concurrency_experiment("async_v2", "/api/v2/current", n)
        print(res)
        rows.append(res)

    with open("/home/claude/iotocean-web/results/loadtest_async_fix.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print("\nSaved results/loadtest_async_fix.csv")


if __name__ == "__main__":
    asyncio.run(main())
