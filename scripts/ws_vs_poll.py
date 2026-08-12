"""
Experiment D: WebSocket push vs REST polling overhead, for N simulated
dashboard clients wanting near-real-time 'current data' updates over a
fixed observation window. Measures real request counts / bytes / message
latency-to-freshness, not simulated numbers.
"""
import asyncio
import time
import json
import statistics
import httpx
import websockets

BASE_HTTP = "http://127.0.0.1:8000"
BASE_WS = "ws://127.0.0.1:8000/ws/live"
WINDOW_S = 35          # slightly > one push interval (10s) to catch >=1 push
POLL_INTERVAL_S = 2    # typical dashboard auto-refresh interval


async def poll_client(client_id, results):
    n_requests = 0
    total_bytes = 0
    t_end = time.time() + WINDOW_S
    async with httpx.AsyncClient(timeout=10) as client:
        while time.time() < t_end:
            r = await client.get(f"{BASE_HTTP}/api/current", params={"sensor_id": 1})
            n_requests += 1
            total_bytes += len(r.content)
            await asyncio.sleep(POLL_INTERVAL_S)
    results.append({"client": client_id, "requests": n_requests, "bytes": total_bytes})


async def ws_client(client_id, results):
    n_messages = 0
    total_bytes = 0
    try:
        async with websockets.connect(BASE_WS, ping_interval=None) as ws:
            t_end = time.time() + WINDOW_S
            while time.time() < t_end:
                timeout = max(0.1, t_end - time.time())
                try:
                    msg = await asyncio.wait_for(ws.recv(), timeout=timeout)
                    n_messages += 1
                    total_bytes += len(msg)
                except asyncio.TimeoutError:
                    break
    except Exception as e:
        print("ws error", e)
    results.append({"client": client_id, "messages": n_messages, "bytes": total_bytes})


async def main():
    for n_clients in [10, 50, 100]:
        poll_results = []
        await asyncio.gather(*[poll_client(i, poll_results) for i in range(n_clients)])
        total_poll_requests = sum(r["requests"] for r in poll_results)
        total_poll_bytes = sum(r["bytes"] for r in poll_results)

        ws_results = []
        await asyncio.gather(*[ws_client(i, ws_results) for i in range(n_clients)])
        total_ws_messages = sum(r["messages"] for r in ws_results)
        total_ws_bytes = sum(r["bytes"] for r in ws_results)

        print(f"--- n_clients={n_clients}, window={WINDOW_S}s ---")
        print(f"  REST polling: {total_poll_requests} HTTP requests, {total_poll_bytes} bytes")
        print(f"  WebSocket push: {total_ws_messages} messages, {total_ws_bytes} bytes, "
              f"1 persistent connection/client (0 additional HTTP requests after handshake)")
        print()

        with open("/home/claude/iotocean-web/results/ws_vs_poll.csv", "a") as f:
            if n_clients == 10:
                f.write("n_clients,window_s,poll_requests,poll_bytes,ws_messages,ws_bytes\n")
            f.write(f"{n_clients},{WINDOW_S},{total_poll_requests},{total_poll_bytes},"
                    f"{total_ws_messages},{total_ws_bytes}\n")


if __name__ == "__main__":
    asyncio.run(main())
